from pathlib import Path
from collections import Counter
import json
from common import ROOT,get_records,DATA

def validate():
    records=get_records();assert len(records)==66
    splits={};count=Counter()
    for r in records:
        assert (ROOT/r['image_path']).is_file(),r['image_path']
        assert int(r['class_id']) in (0,1,2,3)
        assert len(r['components'])=={0:0,1:1,2:1,3:2}[r['class_id']]
        assert r['split'] in ('train','val','test')
        old=splits.setdefault(r['case_id'],r['split']);assert old==r['split']
        for c in r['components']:
            assert c['terminal_1']['canonical'] and c['terminal_2']['canonical']
            assert c['terminal_1']['pixel_xy'] is None
        count[(r['class_id'],r['split'])]+=1
    assert len(splits)==33
    print('OK: 66 images / 33 case layouts, all hole labels and split isolation verified')
    print(dict(count))
if __name__=='__main__':validate()
