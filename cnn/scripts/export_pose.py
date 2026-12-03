"""Export reviewed manual image-coordinate labels to YOLO pose format; never fabricate labels."""
import argparse
from pathlib import Path
from shutil import copy2
from common import ROOT,get_records
from pixel_labels import load_label,validate_label,label_file

def export(output,strict=False):
    output=Path(output);counts={'train':0,'val':0,'test':0};missing=[]
    for r in get_records():
        data=load_label(r)
        if r['components']:
            ok,msg=validate_label(r,data)
            if not ok:
                missing.append((r['image_id'],msg));continue
        # Empty board images are legitimate negative detection/pose examples.
        split=r['split'];image_dst=output/'images'/split/(r['image_id']+'.jpg')
        label_dst=output/'labels'/split/(r['image_id']+'.txt')
        image_dst.parent.mkdir(parents=True,exist_ok=True);label_dst.parent.mkdir(parents=True,exist_ok=True)
        copy2(ROOT/r['image_path'],image_dst)
        lines=[];w=r['image_width'];h=r['image_height']
        for c in data['components']:
            bb=c['bbox_xyxy'];x1,y1,x2,y2=bb
            cls=0 if c['type']=='resistor' else 1
            coords=[(x1+x2)/2/w,(y1+y2)/2/h,(x2-x1)/w,(y2-y1)/h]
            for k in ('terminal_1_xy','terminal_2_xy'):
                x,y=c[k];coords.extend([x/w,y/h])
            lines.append(str(cls)+' '+' '.join(f'{v:.6f}' for v in coords))
        label_dst.write_text('\n'.join(lines)+'\n' if lines else '',encoding='ascii')
        counts[split]+=1
    yaml='''# Requires reviewed manual pixel annotations.\ntrain: images/train\nval: images/val\ntest: images/test\nnames:\n  0: resistor\n  1: led\nkpt_shape: [2, 2]\n'''
    (output/'data.yaml').write_text(yaml,encoding='utf-8')
    print('Exported images:',counts, 'Skipped incomplete:',len(missing))
    if missing: print('First incomplete:',missing[:5])
    if strict and missing:raise RuntimeError(f'{len(missing)} files need manually reviewed pixel labels')
    return counts,missing

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--output',default=str(ROOT/'pose_dataset_export'))
    p.add_argument('--strict',action='store_true')
    a=p.parse_args();export(a.output,a.strict)
