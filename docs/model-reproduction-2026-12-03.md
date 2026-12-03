# v141 실제 모델 재검증과 평가 기록 차이 (2026-12-03)

## 출처와 방법

- 원본 파일: 사용자 업로드 `circuit_ai_model_starter_v141_path_fix (2).zip` (원본 내부 폴더 `circuit_ai_model_starter/`).
- 체크포인트: `cnn/models/composition_cnn.pt`, **922,931 bytes**, SHA-256 `0f5c363b424483ebc4b94101a20f12fdde353b22bbace4782155d17fd019f4a5`.
- 검사 환경: Linux CPU, PyTorch **2.10.0+cpu**. PyTorch `weights_only=True`로 로드하고 `eval()/inference_mode()`에서 추론했다. **다시 학습하거나 가중치를 바꾸지 않았다.**
- 모델 정의: `cnn/scripts/model.py`의 `TinyCircuitCNN`; 전처리: `cnn/scripts/common.py`의 RGB → 160×120 bilinear → float32 CHW /255.
- 66개 `dataset/annotations`의 `case_id`를 검사하여 **33개 배치가 분할 사이에 걸치지 않음을 확인**했다. 사진 한 배치에 두 장씩 존재한다.

## 실제 재실행 결과

| 분할 | 장수 | 정답 | 정확도 | 저장된 예측과 일치 |
|---|---:|---:|---:|---|
| Train | 38 | 33 | 86.84% | 재검증 출력(학습 데이터; 일반화 근거 아님) |
| Validation | 14 | **10** | **71.43%** | **14/14 클래스와 소수 5자리 점수 일치** |
| Test | 14 | **11** | **78.57%** | **14/14 클래스와 소수 5자리 점수 일치** |

- 체크포인트 메타데이터: `seed=21`, `best_epoch=26`.
- 실제 시험의 오분류 3장: `0_005`, `0_006`, `2_010` (같은 배치 사진 2장 포함).
- 발표 대표 샘플: `1_009` 정답, `2_010` 오분류(LED→저항), `3_009` 정답.
- 원본 분할의 시험 14장 = **실제 독립 배치 7개**이므로 새로운 환경에서 정확도를 보장할 수 없다.
- JSON 재검증 결과 및 혼동행렬: [`reproduced-evaluation-2026-12-03.json`](reproduced-evaluation-2026-12-03.json).

## 발표/포트폴리오에 기재됐던 수치와의 충돌

| 출처 | 검증 | 시험 |
|---|---:|---:|
| 기존 발표 자료·12월 2일 포트폴리오 | **11/14 = 78.6%** | **10/14 = 71.4%** |
| 이번 실제 v141 체크포인트·원본 예측·재실행 | **10/14 = 71.4%** | **11/14 = 78.6%** |

실제 첨부 모델의 `cnn/reports/composition_metrics.json`와 `validation_predictions.json`·`test_predictions.json`도 두 번째 줄과 일치한다. 이번 문서에서는 **첨부한 실제 모델에서 직접 재현한 값을 대표 결과로 사용**한다. 기존 발표본이 다른 모델 버전/분할을 쓴 것인지, 검증/시험 이름을 혼동한 것인지는 추가 증거가 없어 단정할 수 없다. 이전 기록은 [`legacy-presentation-metrics-2026-12-02.json`](legacy-presentation-metrics-2026-12-02.json)에 보존했다.

## 원본 패키지 테스트 문제 및 수정

원본 `cnn/tests/test_sanity.py`는 YOLO Pose 내보내기를 검증하며 **빈 보드 6장만 내보내질 것이라고 하드코딩**했다. 그런데 이번 첨부 파일에는 일부 픽셀 라벨이 `reviewed=True`이고 좌표가 채워져 있어 내보내기 대상이 **12장(빈 보드 6 + 검토 마크된 예시 6)**이다. 따라서 원본 테스트의 `assert 6`, `assert 60 missing`이 실패했다.

통합본에서는 모델/라벨/이미지를 변경하는 대신 테스트가 **그때그때 `validate_label` 조건을 만족하는 자료의 개수**를 계산하도록 수정했다. 수정 후 `cnn/tests/test_sanity.py`는 **3/3 통과**, `cnn/scripts/validate.py`는 통과했다. 픽셀 라벨의 사람이 직접 확인한 정확성까지 검증했다는 의미는 아니다.

## 재현 명령

```bash
python tools/evaluate_v141.py
python cnn/run_demo.py
python cnn/scripts/validate.py
python cnn/tests/test_sanity.py
```

`tools/evaluate_v141.py`는 위 통합본에 추가한 재검증 도구로, 외부 API 호출과 모델 재훈련을 하지 않는다. 다른 Torch 런타임/하드웨어에서 숫자 반올림은 약간 다를 수 있으므로 동일 재현을 요구할 때는 런타임 버전도 기록한다.

## 수행하지 않은 검증

- 외부 촬영 환경 일반화, 자동 구멍 위치 검출, 물리적 회로 검사 안전성, 보호 계측 회로 테스트
- 최종 Streamlit 앱 내부 모델 통합 기능, ngrok 외부 접속 안정성, OpenAI API 실호출 검증
- Windows 자동 설치 배치/Powershell 스크립트 직접 실행
