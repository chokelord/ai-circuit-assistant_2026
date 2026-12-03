"""Training only on the provided case-separated train split; val selects weights, test is held out."""
import argparse, csv, json, random, time
from collections import Counter
from pathlib import Path
import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from common import ROOT, CircuitDataset, load_checkpoint, get_records
from model import TinyCircuitCNN, LABELS

def classify(loader, model, device):
    model.eval(); rows=[]; running=0.; n=0
    with torch.no_grad():
        for x,y,ids in loader:
            x,y=x.to(device),y.to(device)
            z=model(x); pr=z.argmax(1)
            running+=int((pr==y).sum().item()); n+=len(y)
            scores=torch.softmax(z,dim=1).cpu().numpy()
            for imageid,yi,pi,score in zip(ids,y.cpu().tolist(),pr.cpu().tolist(),scores):
                rows.append({'image_id':imageid,'true':LABELS[yi],'predicted':LABELS[pi],
                             'scores_un calibrated': [round(float(s),5) for s in score]})
    return running/max(n,1),rows

def run(epochs, seed, batch_size, device, lr):
    random.seed(seed);np.random.seed(seed);torch.manual_seed(seed)
    torch.set_num_threads(min(4,max(1,torch.get_num_threads())))
    torch.backends.mkldnn.enabled=True
    train=CircuitDataset('train',True);val=CircuitDataset('val');test=CircuitDataset('test')
    assert len(train)==38 and len(val)==14 and len(test)==14,'Dataset count mismatch'
    # Avoid leakage: photographs of the same physical layout must share a split.
    cases={}
    for r in get_records():
        old=cases.setdefault(r['case_id'],r['split'])
        assert old==r['split'], 'LEAKAGE: same layout across splits'
    counter=Counter(r['class_id'] for r in train.records)
    weights=torch.tensor([len(train)/(4*counter[k]) for k in range(4)],dtype=torch.float32,device=device)
    train_loader=DataLoader(train,batch_size=batch_size,shuffle=True,num_workers=0)
    val_loader=DataLoader(val,batch_size=batch_size,num_workers=0)
    test_loader=DataLoader(test,batch_size=batch_size,num_workers=0)
    model=TinyCircuitCNN().to(device)
    opt=torch.optim.AdamW(model.parameters(),lr=lr,weight_decay=.0003)
    criterion=nn.CrossEntropyLoss(weight=weights)
    best_acc=-1.; best_loss=float('inf'); best_epoch=0;history=[]
    model_path=ROOT/'models'/'composition_cnn.pt';model_path.parent.mkdir(parents=True,exist_ok=True)
    start=time.monotonic()
    for epoch in range(1,epochs+1):
        model.train();loss_sum=0.;num=0
        for x,y,_ in train_loader:
            x,y=x.to(device),y.to(device)
            opt.zero_grad();z=model(x);loss=criterion(z,y);loss.backward();opt.step()
            loss_sum+=float(loss.item())*len(y);num+=len(y)
        model.eval();v_loss=0.;v_n=0
        with torch.no_grad():
            for x,y,_ in val_loader:
                x,y=x.to(device),y.to(device)
                v_loss+=criterion(model(x),y).item()*len(y);v_n+=len(y)
        v_acc,_=classify(val_loader,model,device);v_loss/=v_n
        history.append({'epoch':epoch,'train_loss':round(loss_sum/num,6),'val_loss':round(v_loss,6),'val_accuracy':round(v_acc,6)})
        if v_acc>best_acc or (v_acc==best_acc and v_loss<best_loss):
            best_acc,best_loss,best_epoch=v_acc,v_loss,epoch
            torch.save({'state_dict':model.state_dict(),'labels':LABELS,'seed':seed,
                        'best_epoch':epoch,'model_type':'4_class_composition_only_no_node_detection'},model_path)
        if epoch==1 or epoch%5==0 or epoch==epochs:
            print(f'epoch {epoch:3d}/{epochs}  loss={loss_sum/num:.3f}  val_acc={v_acc:.1%}',flush=True)
    model,ckpt=load_checkpoint(model_path,device)
    va, val_rows=classify(val_loader,model,device)
    ta, test_rows=classify(test_loader,model,device)
    reports=ROOT/'reports';reports.mkdir(exist_ok=True)
    with (reports/'training_history.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,history[0].keys());w.writeheader();w.writerows(history)
    for name,rows in [('validation',val_rows),('test',test_rows)]:
        (reports/f'{name}_predictions.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'task':'image composition only: 0 empty / 1 resistor / 2 led / 3 both',
         'labels':LABELS,'train_images':len(train),'val_images':len(val),'test_images':len(test),
         'case_group_split_verified':True,'best_epoch_by_validation':best_epoch,
         'validation_accuracy':round(va,4),'test_accuracy_held_out':round(ta,4),
         'training_seconds':round(time.monotonic()-start,1), 'epochs_requested':epochs,'seed':seed,
         'pixel_endpoints_inferred':False,'electrical_safety_predicted':False,
         'note':'Softmax scores are uncalibrated; 14 test images represent only 7 independent layouts.'}
    (reports/'composition_metrics.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    print('RESULT',json.dumps(summary,ensure_ascii=False),flush=True)
    return summary

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--epochs',type=int,default=35)
    p.add_argument('--batch-size',type=int,default=8);p.add_argument('--seed',type=int,default=21)
    p.add_argument('--lr',type=float,default=.002);p.add_argument('--device',default='auto')
    args=p.parse_args()
    device=('cuda' if torch.cuda.is_available() else 'cpu') if args.device=='auto' else args.device
    run(args.epochs,args.seed,args.batch_size,device,args.lr)
