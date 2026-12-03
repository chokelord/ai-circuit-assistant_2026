from pathlib import Path
import json
import numpy as np
from PIL import Image, ImageEnhance
import torch
from torch.utils.data import Dataset
from model import INPUT_SIZE

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'dataset'

def get_records(split=None):
    records = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((DATA/'annotations').glob('*.json'))]
    if split is not None:
        records = [r for r in records if r['split']==split]
    return records

class CircuitDataset(Dataset):
    def __init__(self, split, augment=False):
        self.records = get_records(split)
        self.augment = augment
    def __len__(self): return len(self.records)
    def __getitem__(self, i):
        r=self.records[i]
        im=Image.open(ROOT/r['image_path']).convert('RGB')
        if self.augment:
            # Mild lighting changes only; labels stay valid. No random horizontal flips.
            import random
            im=ImageEnhance.Brightness(im).enhance(random.uniform(.85,1.15))
            im=ImageEnhance.Contrast(im).enhance(random.uniform(.90,1.10))
        im=im.resize(INPUT_SIZE, Image.Resampling.BILINEAR)
        x=torch.from_numpy(np.asarray(im, dtype=np.float32).transpose(2,0,1).copy())/255.
        return x, int(r['class_id']), r['image_id']

def tensor_from_image(path):
    with Image.open(path) as im:
        rgb=im.convert('RGB').resize(INPUT_SIZE, Image.Resampling.BILINEAR)
        x=torch.from_numpy(np.asarray(rgb, dtype=np.float32).transpose(2,0,1).copy())/255.
    return x.unsqueeze(0)

def load_checkpoint(path,device='cpu'):
    # Only load weights from trusted local files.
    from model import TinyCircuitCNN
    obj=torch.load(path, map_location=device,weights_only=True)
    m=TinyCircuitCNN()
    m.load_state_dict(obj['state_dict'])
    return m.to(device).eval(),obj
