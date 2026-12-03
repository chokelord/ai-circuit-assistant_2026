import argparse, json
from pathlib import Path
import torch
from common import ROOT, tensor_from_image, load_checkpoint
from model import LABELS

def predict(path,model_file=None):
    model_file=Path(model_file) if model_file else ROOT/'models'/'composition_cnn.pt'
    if not model_file.exists():
        raise FileNotFoundError(f'Model not found: {model_file} (run train.bat)')
    model,ckpt=load_checkpoint(model_file)
    with torch.no_grad():
        z=model(tensor_from_image(path))[0]
        scores=torch.softmax(z,dim=0).tolist()
    index=int(torch.argmax(z))
    return {'image_path':str(Path(path).resolve()),'predicted_class_id':index,
            'predicted_class':LABELS[index],
            'scores_not_calibrated':dict(zip(LABELS,[round(x,5) for x in scores])),
            'terminal_holes':'NOT_IMPLEMENTED_requires_pixel_labels',
            'electrical_state':'NOT_PREDICTED'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('image');p.add_argument('--model')
    a=p.parse_args();print(json.dumps(predict(a.image,a.model),ensure_ascii=False,indent=2))
