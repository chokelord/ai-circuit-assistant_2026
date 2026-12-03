# CNN 독립 재현 — 2026-12-03

이 문서는 **실제 첨부 v141 가중치**와 `cnn/scripts/{model,common,predict}.py`를 사용한 CPU 재검증 결과를 기록한다. 이전 문서에는 모델이 없어 과거 실행만 인용했지만 이제 실제 파일이 포함된다.

## 전처리 및 모델

- `TinyCircuitCNN`; 4개 분류: `empty`, `resistor_only`, `led_only`, `resistor_and_led`.
- `RGB` → `(width=160,height=120)` bilinear → `float32 CHW` → `/255`, 추가 정규화 없음.
- 가중치 로딩: `torch.load(..., weights_only=True)`, `load_state_dict`, `eval()`.
- **3개 샘플 실행 성공, 정답 2 / 오분류 1**.

| 시험 이미지 ID | 정답 | 모델 예측 | 결과 |
|---|---|---|---|
| `1_009` | 저항 | 저항 | 정답 |
| `2_010` | LED | 저항 | 오분류 |
| `3_009` | LED+저항 | LED+저항 | 정답 |

전체 독립 평가 결과는 검증 10/14, 시험 11/14이며, 샘플 2/3은 전체 정확도와 별개의 시연 예시다. `cnn/reports/`의 28개 저장 예측값과 새 CPU 추론 결과의 클래스 및 소수점 다섯 자리 점수가 전부 일치했다.

**Streamlit 내부 호출 성공, LLM 실호출, 실제 계측 성공 여부는 이 CNN 재현 결과에서 알 수 없다.**
