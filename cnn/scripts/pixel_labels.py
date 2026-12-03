"""Pure functions for optional manual insertion-point annotation; existing hole labels stay untouched."""
import json
from pathlib import Path
from common import DATA

def label_file(record):
    return DATA/'pixel_labels'/f"{record['image_id']}.json"

def template(record):
    return {'image_id':record['image_id'], 'image_path':record['image_path'],
            'source':'manual_camera_pixel_annotation', 'reviewed':False,
            'components':[{'id':c['id'],'type':c['type'],
                'terminal_1_hole':c['terminal_1']['canonical'],
                'terminal_2_hole':c['terminal_2']['canonical'],
                'bbox_xyxy':None,'terminal_1_xy':None,'terminal_2_xy':None}
                for c in record['components']]}

def load_label(record):
    p=label_file(record)
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else template(record)

def save_label(record,data):
    if data['image_id']!=record['image_id']:raise ValueError('image mismatch')
    p=label_file(record);p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    return p

def validate_label(record,data):
    if not data.get('reviewed'):return False,'not reviewed'
    if len(data['components'])!=len(record['components']):return False,'wrong component count'
    w,h=record['image_width'],record['image_height']
    for c in data['components']:
        bb=c.get('bbox_xyxy');a=c.get('terminal_1_xy');b=c.get('terminal_2_xy')
        if not bb or not a or not b:return False,'missing pixel coordinates'
        x1,y1,x2,y2=bb
        if not (0<=x1<x2<=w and 0<=y1<y2<=h):return False,'invalid bbox'
        for xx,yy in (a,b):
            if not (x1<=xx<=x2 and y1<=yy<=y2):return False,'terminal outside bbox'
    return True,'ok'
