"""Use file picker to classify a new OV3660 image with the trained composition CNN."""
import tkinter as tk
from tkinter import filedialog,messagebox
from predict import predict
from model import LABELS
import json

NAMES={'empty':'빈 브레드보드','resistor_only':'저항만','led_only':'LED만','resistor_and_led':'저항 + LED'}

def main():
    root=tk.Tk();root.withdraw()
    path=filedialog.askopenfilename(title='분류할 사진 선택',filetypes=[('Pictures','*.jpg *.jpeg *.png'),('All files','*.*')])
    if not path:root.destroy();return
    try:
        result=predict(path)
    except Exception as e:
        messagebox.showerror('추론 실패',str(e),parent=root);root.destroy();return
    print(json.dumps(result,ensure_ascii=False,indent=2))
    name=NAMES[result['predicted_class']]
    scores=result['scores_not_calibrated']
    details='\n'.join(f"{NAMES[k]}: {v:.1%}" for k,v in scores.items())
    messagebox.showinfo('AI 분류 결과',f'예측: {name}\n\n분류 점수 (실제 확률로 보정되지 않음):\n{details}\n\n구멍 위치·안전 판정은 이 모델의 기능이 아닙니다.',parent=root)
    root.destroy()

if __name__=='__main__':main()
