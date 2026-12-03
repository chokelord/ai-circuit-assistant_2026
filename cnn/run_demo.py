"""Added 2026-12-03: reproducible 3-photo sample demonstration (original model)."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "scripts"))
from common import ROOT, get_records
from model import LABELS
from predict import predict

if __name__ == '__main__':
    rows = {r['image_id']:r for r in get_records()}
    for uid in ('1_009', '2_010', '3_009'):
        item = rows[uid]
        r = predict(ROOT / item['image_path'])
        truth = LABELS[int(item['class_id'])]
        print(f"{uid}: actual={truth}, predicted={r['predicted_class']}, correct={truth == r['predicted_class']}")
        print('  uncalibrated softmax:',r['scores_not_calibrated'])
