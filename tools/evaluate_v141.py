#!/usr/bin/env python3
"""Re-evaluate the user-supplied v141 checkpoint on the original splits. No retraining."""
import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CNN = ROOT / 'cnn'
sys.path.insert(0, str(CNN / 'scripts'))


def evaluate():
    import torch
    from common import get_records, load_checkpoint, tensor_from_image
    from model import LABELS

    torch.set_num_threads(2)
    weights = CNN / 'models' / 'composition_cnn.pt'
    model, metadata = load_checkpoint(weights, device='cpu')
    all_records = get_records()
    assert len(all_records) == 66
    cases = {}
    for r in all_records:
        existing = cases.setdefault(r['case_id'], r['split'])
        if existing != r['split']:
            raise AssertionError(f"Split overlap in case: {r['case_id']}")
    assert len(cases) == 33
    result = {'scope': 'four-class composition only; not position or safety',
              'model_file': 'cnn/models/composition_cnn.pt',
              'model_sha256': hashlib.sha256(weights.read_bytes()).hexdigest(),
              'checkpoint_best_epoch': metadata['best_epoch'],
              'checkpoint_seed': metadata['seed'],
              'torch_version': torch.__version__,
              'split_case_count': len(cases),
              'split_case_isolation': True,
              'classes': LABELS,
              'splits': {},
              'samples': {}}
    selected = {'1_009','2_010','3_009'}
    with torch.inference_mode():
        for split, name in [('train', None), ('val', 'validation_predictions.json'), ('test', 'test_predictions.json')]:
            rr = [r for r in all_records if r['split'] == split]
            saved = json.loads((CNN/'reports'/name).read_text(encoding='utf-8')) if name else []
            saved = {v['image_id']:v for v in saved}
            correct = 0
            predictions_match = 0
            scores_match = 0
            confusion = [[0]*4 for _ in range(4)]
            mismatches = []
            for r in rr:
                logits = model(tensor_from_image(CNN/r['image_path']))[0]
                pred = int(logits.argmax().item())
                gt = int(r['class_id'])
                scores = [round(float(x),5) for x in torch.softmax(logits, dim=0)]
                correct += int(pred==gt)
                confusion[gt][pred] += 1
                if pred!=gt: mismatches.append(r['image_id'])
                if name:
                    existing = saved.get(r['image_id'])
                    if existing is None: raise AssertionError(f"No stored record for {r['image_id']}")
                    predictions_match += int(LABELS[pred]==existing['predicted'])
                    scores_match += int(scores==existing['scores_un calibrated'])
                if r['image_id'] in selected:
                    result['samples'][r['image_id']] = {
                        'ground_truth': LABELS[gt], 'prediction': LABELS[pred], 'correct':pred==gt,
                        'scores_uncalibrated':dict(zip(LABELS,scores))}
            result['splits'][split] = {
                'count':len(rr), 'correct':correct, 'accuracy': round(correct/len(rr),6),
                'confusion_true_rows_pred_cols':confusion, 'misclassified_ids':mismatches,
                'matches_saved_predictions':predictions_match if name else None,
                'matches_saved_5decimal_softmax':scores_match if name else None}
    for k,n,c in [('train',38,33),('val',14,10),('test',14,11)]:
        if result['splits'][k]['count'] != n or result['splits'][k]['correct'] != c:
            raise AssertionError(f"Unexpected {k} results: {result['splits'][k]}")
    for k in ['val','test']:
        if result['splits'][k]['matches_saved_predictions'] != 14 or result['splits'][k]['matches_saved_5decimal_softmax'] != 14:
            raise AssertionError('Model prediction differs from saved original record')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--write', help='Optional path for JSON report; no overwrite by default')
    a=p.parse_args()
    output=evaluate()
    for split in ('train','val','test'):
        t=output['splits'][split]
        print(f'{split}: {t["correct"]}/{t["count"]} = {100*t["accuracy"]:.2f}%')
    print('Stored validation/test prediction & softmax matches: 28/28 each')
    print('Model SHA256:',output['model_sha256'])
    if a.write:
        dest=Path(a.write)
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print('Wrote:',dest)
