"""Mouse-based manual labelling of two insertion points and enclosing bbox for YOLO pose training."""
import tkinter as tk
from tkinter import ttk,messagebox
from PIL import Image, ImageTk
from common import ROOT,get_records
from pixel_labels import load_label, save_label,validate_label

STEPS=[('bbox_xyxy','first'),('bbox_xyxy','second'),('terminal_1_xy','single'),('terminal_2_xy','single')]

class LabelApp(tk.Tk):
    def __init__(self):
        super().__init__();self.title('AI 회로 보조 - 삽입 지점 수동 라벨링')
        self.records=[r for r in get_records() if r['components']]
        self.index=0;self.component_index=0;self.step=0
        self.geometry('1140x780');self.photo=None
        self.canvas=tk.Canvas(self,width=800,height=600,bg='#252525');self.canvas.pack(side='left',padx=8,pady=8)
        self.canvas.bind('<Button-1>',self.click)
        side=ttk.Frame(self,padding=12);side.pack(fill='both',expand=True)
        self.details=ttk.Label(side,text='',justify='left',wraplength=270);self.details.pack(anchor='w',pady=8)
        self.hint=ttk.Label(side,text='',justify='left',wraplength=270);self.hint.pack(anchor='w',pady=8)
        ttk.Button(side,text='이 이미지 저장',command=self.save).pack(fill='x',pady=4)
        ttk.Button(side,text='검수 완료 표시',command=self.review).pack(fill='x',pady=4)
        ttk.Button(side,text='이전 사진',command=lambda:self.navigate(-1)).pack(fill='x',pady=4)
        ttk.Button(side,text='다음 사진',command=lambda:self.navigate(1)).pack(fill='x',pady=4)
        ttk.Button(side,text='현재 소자 처음부터',command=self.reset_component).pack(fill='x',pady=4)
        ttk.Label(side,text='클릭 순서: ① bbox 왼쪽 위\n② bbox 오른쪽 아래\n③ 단자1 삽입 위치\n④ 단자2 삽입 위치\n\n실제 삽입 구멍은\n기존 정답에 기록되어 있음.\n\n선명하지 않은 사진은\n임의로 검수 완료하지 마세요.',wraplength=270,justify='left').pack(anchor='w',pady=15)
        self.status=ttk.Label(side,text='');self.status.pack(anchor='w',pady=12)
        self.load_photo()
    @property
    def record(self):return self.records[self.index]
    def load_photo(self):
        r=self.record;self.data=load_label(r);self.component_index=0;self.step=0
        with Image.open(ROOT/r['image_path']) as im:
            self.im=im.convert('RGB').copy()
        self.photo=ImageTk.PhotoImage(self.im)
        self.canvas.config(width=self.im.width,height=self.im.height)
        self.render()
    def render(self):
        self.canvas.delete('all');self.canvas.create_image(0,0,anchor='nw',image=self.photo)
        for n,c in enumerate(self.data['components']):
            bb=c.get('bbox_xyxy');colors=['#15d5ff','#ffcb55']
            color=colors[n%2]
            if bb and len(bb)==4 and bb[2] is not None:
                self.canvas.create_rectangle(*bb,outline=color,width=2)
            for k in ('terminal_1_xy','terminal_2_xy'):
                p=c.get(k)
                if p:
                    x,y=p;self.canvas.create_oval(x-5,y-5,x+5,y+5,outline=color,width=2)
                    self.canvas.create_text(x+7,y-7,text=k.replace('terminal_','T').replace('_xy',''),fill=color,anchor='sw')
        r=self.record;c=self.data['components'][self.component_index]
        self.details.config(text=f"사진 {self.index+1}/{len(self.records)} | {r['image_id']}\n회로: {r['case_id']} | split: {r['split']}\n소자: {c['id']} ({c['type']})\n실제 구멍: {c['terminal_1_hole']} / {c['terminal_2_hole']}\n검수: {self.data.get('reviewed',False)}")
        self.hint.config(text=f"현재 단계: {['① bbox 왼쪽 위','② bbox 오른쪽 아래','③ 단자1 삽입 지점','④ 단자2 삽입 지점'][self.step]}\n[{self.component_index+1}/{len(self.data['components'])}] 소자")
    def click(self,event):
        r=self.record
        if not(0<=event.x<r['image_width'] and 0<=event.y<r['image_height']):return
        c=self.data['components'][self.component_index];x,y=int(event.x),int(event.y)
        if self.step==0:c['bbox_xyxy']=[x,y,None,None]
        if self.step==1:
            if c['bbox_xyxy'] is None:c['bbox_xyxy']=[x,y,None,None]
            x1,y1,*_=c['bbox_xyxy']
            c['bbox_xyxy']=[min(x1,x),min(y1,y),max(x1,x),max(y1,y)]
        if self.step==2:c['terminal_1_xy']=[x,y]
        if self.step==3:c['terminal_2_xy']=[x,y]
        self.data['reviewed']=False
        if self.step<3:self.step+=1
        else:
            self.step=0
            if self.component_index<len(self.data['components'])-1:self.component_index+=1
            else:self.save();self.status.config(text='모든 소자 표시 완료. 위치 확인 후 검수 완료 선택')
        self.render()
    def save(self):
        p=save_label(self.record,self.data);self.status.config(text=f'Saved: {p.name}')
    def review(self):
        self.data['reviewed']=True
        ok,why=validate_label(self.record,self.data)
        if not ok:
            self.data['reviewed']=False;messagebox.showwarning('검수 불가',why);return
        self.save();self.status.config(text='검수 완료! 다음 사진으로 이동할 수 있습니다');self.render()
    def reset_component(self):
        c=self.data['components'][self.component_index]
        for k in ('bbox_xyxy','terminal_1_xy','terminal_2_xy'):c[k]=None
        self.data['reviewed']=False;self.step=0;self.render()
    def navigate(self,delta):
        self.save();self.index=max(0,min(len(self.records)-1,self.index+delta));self.load_photo()

if __name__=='__main__':LabelApp().mainloop()
