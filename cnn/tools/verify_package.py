"""Verify archive tree without requiring installed third-party libraries."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
files=list((root/'dataset'/'annotations').glob('*.json'))
assert len(files)==66, len(files)
labels=[json.loads(p.read_text(encoding='utf-8')) for p in files]
assert len(set(x['image_id'] for x in labels))==66
assert all((root/x['image_path']).is_file() for x in labels)
assert (root/'models'/'composition_cnn.pt').is_file()
assert (root/'tools'/'bootstrap_uv.ps1').is_file()
print('[OK] 66 images, annotations, model and v1.3 installer found.')
