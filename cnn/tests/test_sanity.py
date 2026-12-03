import sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'scripts'))
from common import get_records,ROOT,DATA
from pixel_labels import template,validate_label,save_label,label_file,load_label
from export_pose import export

def test_groups():
    r=get_records();assert len(r)==66
    splits={}
    for x in r:
        assert (ROOT/x['image_path']).exists()
        assert splits.setdefault(x['case_id'],x['split'])==x['split']
    assert len(splits)==33

def test_pixel_labels():
    record=next(x for x in get_records() if x['components'])
    data=template(record)
    data['reviewed']=True
    ok,msg=validate_label(record,data);assert not ok
    c=data['components'][0];c['bbox_xyxy']=[5,10,110,130];c['terminal_1_xy']=[25,30];c['terminal_2_xy']=[75,90]
    ok,msg=validate_label(record,data);assert ok
    c['terminal_2_xy']=[200,250]
    ok,msg=validate_label(record,data);assert not ok

def test_export_only_reviewed():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        counts,missing=export(d)
        records = get_records()
        ready = sum(not r['components'] or validate_label(r,load_label(r))[0] for r in records)
        assert ready >= 6  # all 6 empty images, plus any completed/validated pixel labels
        assert sum(counts.values()) == ready
        assert len(missing) == len(records) - ready
        assert (Path(d)/'data.yaml').exists()
        assert len(list((Path(d)/'images').rglob('*.jpg'))) == ready
if __name__=='__main__':
    test_groups();test_pixel_labels();test_export_only_reviewed();print('Sanity tests: 3 passed')
