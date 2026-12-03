# ACAI | AI 기반 지능형 전자회로 제작 보조 시스템

**ESP32-S3·OV3660 브레드보드 촬영, Wi-Fi 데이터 수집, 실제 PyTorch CNN 4종 구성 분류 모델 및 회로 위험 탐색 시연**

> 사용자가 무엇을 모르는지 몰라도, 시스템이 확인해야 할 조건을 먼저 찾아낸다.

- **프로젝트 성격:** 국립한국해양대학교 AI 활용 아이디어 공모전 팀 프로젝트 (공돌웨선)
- **문서 갱신:** 2026-12-03
- **상태:** 실물 카메라 촬영·전송과 모델 학습/추론 기록 있음; **자동 노드 판정, 전기 계측, 완전 통합 LLM 분석은 아직 실측 검증되지 않음**
- **공개용 구성:** v141 원본 `cnn/`에 **실제 모델 가중치, 66장 촬영 이미지, 메타데이터·수동 좌표 라벨, 학습/추론 코드, 실험 로그** 포함. 별도 ESP32 펌웨어·Windows 수신 GUI·최종 Streamlit 앱 소스는 현재 저장소에 포함되지 않음.

## 핵심 결과 — 실제 모델로 재검증

| 항목 | 현재 확인된 결과 | 검증 범위 |
|---|---|---|
| 이미지 취득 | ESP32-S3 N16R8 + OV3660 → JPEG / Wi-Fi → Windows GUI 저장 | 과거 실물 동작 기록, 펌웨어 미포함 |
| 원본 이미지 | **66장**, 33개 회로 배치 × 2장 | `cnn/dataset/raw/`, `cnn/dataset/annotations/` |
| 클래스 구성 | 빈 보드 6 / 저항만 20 / LED만 20 / 저항+LED 20 | `cnn/dataset/summary.json` |
| CNN 학습 기록 | **35 epoch**, train 38 / val 14 / test 14 | `cnn/reports/training_history.csv` |
| **v141 가중치 검증** | **71.4% (10/14)** | 검증(val), CPU 독립 재실행 |
| **v141 가중치 시험** | **78.6% (11/14)** | 시험(test), CPU 독립 재실행 |
| 대표 3장 | `1_009` 정답 / `2_010` 오분류 / `3_009` 정답 | 같은 모델로 재실행 |
| 위치·위험 검증 | **미구현/미검증** | 4종 구성 분류 결과를 회로 안전 정확도로 해석하지 않음 |

### ⚠️ 기존 발표 수치와의 불일치

2026-12-02까지의 발표·포트폴리오 자료에는 **검증 78.6%(11/14), 시험 71.4%(10/14)** 라고 적혀 있었다. 그러나 이번에 첨부된 **실제 v141 모델/데이터셋/예측 파일**을 다시 실행한 결과는 **검증 71.4%(10/14), 시험 78.6%(11/14)** 였다. 이 저장소는 실행으로 재현한 v141 수치를 대표값으로 쓰고, 이전 기록도 [별도 보존](docs/legacy-presentation-metrics-2026-12-02.json)했다. **불일치 원인은 확인되지 않았으며 서로 다른 실험 버전이었는지도 불명**하다. 자세한 비교는 [검증 보고서](docs/model-reproduction-2026-12-03.md)를 참고.

## 문제 정의

회로 초보자는 배선 오류를 넘어 **부품 정격, LED 극성, 전원 공급 조건처럼 확인해야 할 사항 자체**를 놓칠 수 있다. 이 시스템은 촬영한 실제 회로 정보와 사용자의 의도를 참고해 미확인 조건을 드러내고, 추가 질문·수정 지침으로 제작을 보조하는 것을 목표로 한다.

## 기능별 구현 상태

| 기능 | 상태 | 설명 |
|---|---|---|
| OV3660 카메라 촬영·PC 수신 | **실물 동작 기록** | 펌웨어/수신 GUI 원본 코드는 이 저장소에 없음 |
| CNN 4종 구성 분류 | **실제 실행 가능** | 이 저장소에 가중치·전처리·사진·분할 목록 포함 |
| 브레드보드 단자 자동 좌표 검출 | **미구현** | 수동 좌표 라벨과 일부 픽셀 라벨링 도구만 존재 |
| 카메라 후보 노드·전기적 소신호 검사 | **모의 시연** | 실제 보호회로 기반 계측 아님 |
| 정상/역극성/저항 없는 LED 회로 | **사전 정의 규칙 시연** | 계산·모의 노드 값. 실측 안전성 판정 아님 |
| LLM 추가 질문·안전성 갱신 | **설계/시연** | 실제 API 성공 로그·통합 시스템 정량 검증 미확보 |
| Streamlit 발표 UI | **구동/접속 대화 기록** | 전체 `app.py` 코드와 실제 최종 UI 테스트 로그 미포함 |

## 데이터와 모델 구조

```mermaid
flowchart LR
    A[ESP32-S3 / OV3660<br/>촬영 기록] --> B[Wi-Fi / Windows GUI<br/>JPEG 수집 기록]
    B --> C[원본 66장 / 수동 라벨]
    C --> D[PyTorch CNN<br/>4종 구성 분류]
    D --> E[실제 모델 추론<br/>이 저장소에서 재현]
    P[사전 정의 회로 3종] --> Q[모의 노드 검사 / 규칙 기반 계산]
    E --> R[발표용 UI 계획 / 과거 시연 기록]
    Q --> R
    Q -.-> S[향후 보호 계측 / 실제 LLM 검증]
```

**CNN은 `empty`, `resistor_only`, `led_only`, `resistor_and_led`만 분류한다.** Softmax 점수는 보정된 확률이 아니며 LED의 극성, 삽입 위치, 노드 연결, 안전 여부를 예측하지 않는다.

## 직접 모델 실행하기 (Windows / Python 3.12 권장)

1. Python 3.12 설치 후 GitHub에서 저장소를 내려받거나 클론한다.
2. GitHub 저장소 **루트 폴더**에서 아래 명령을 실행한다.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r cnn/requirements.txt
.\.venv\Scripts\python.exe cnn/run_demo.py
.\.venv\Scripts\python.exe cnn/scripts/validate.py
```

`py` 명령이 없다면 `python -m venv .venv`를 시도한다. 설치에는 인터넷과 PyTorch 다운로드 공간이 필요하다. GPU 없이도 CPU 실행을 지원한다. 원본 Windows 자동 설치용 배치파일은 `cnn/`에 보존했지만 **이 통합본에서 Windows 자동 설치 동작을 검증한 것은 아니다**.

직접 찍은 사진은 아래와 같이 분류할 수 있다.

```powershell
.\.venv\Scripts\python.exe cnn/scripts/predict.py "C:\path\to\your_photo.jpg"
```

재검증:

```powershell
.\.venv\Scripts\python.exe tools/evaluate_v141.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe cnn/tests/test_sanity.py
```

`cnn/train.bat` 또는 `cnn/scripts/train.py`를 실행하면 현재 `composition_cnn.pt`를 **새 훈련 결과로 덮어쓸 수 있으니** 원본 모델은 백업해 둘 것. 모델의 SHA-256 및 코드 재현 기록은 [검증 보고서](docs/model-reproduction-2026-12-03.md)에 보존한다.

## 회로 안전 시연의 한계

- A: 3.3V → 330Ω → LED(순방향) → GND. 가정 `Vf=2.0V`라면 **예상 전류 ≈3.94mA**, 실측값은 아님.
- B: 3.3V → 330Ω → LED(역극성) → GND. 점등 불가·역전압 조건 확인 필요.
- C: 3.3V → LED → GND. 직렬 저항 누락으로 과전류 가능. **실제 전류를 계산/실측한 것처럼 쓰지 않음**.

실제 회로에 계측/보호 인터페이스 없이 ESP32 GPIO를 직접 연결하지 않는다.

## 개발 과정 및 문제 해결

- 전원/카메라 초기화 문제와 전압강하(brownout) 진단; 구동 조건 변경으로 촬영에 성공했으나 장시간 발열 안정성은 미확인.
- 실제 촬영 데이터 66장 수집·수동 라벨 매핑, 배치 단위 분할 검증.
- 소형 CNN 학습 및 오분류(LED만 → 저항만) 분석.
- Streamlit 시연용 포트 설정, `8501` 중복 실행, ngrok 세션 문제 진단. **접속 주소·토큰은 공개하지 않음**.

## 담당 범위와 협업

기록으로 확인되는 본인 역할은 문제 정의, 요구사항·실험 방식 결정, 촬영/라벨 데이터 수집, 모델 결과 검토, 실제 하드웨어 통합 실험, 발표 시연 구성 등이다. 코드 및 문서에는 AI 지원 생성·수정 작업이 포함되어 있다. 팀원과 공동으로 진행한 항목은 공동 작업으로 기재하고, 코드별 개인 기여도는 추가 확인이 필요하다.

## 문서 안내

- [CNN 실험·데이터셋](docs/dataset-and-cnn.md)
- [모델 재현·기록 불일치](docs/model-reproduction-2026-12-03.md)
- [실제 3장 추론](docs/actual-inference.md)
- [개발 일지](docs/development-log.md)
- [시스템 설계](docs/system-design.md)
- [하드웨어](docs/hardware-and-capture.md)
- [Streamlit·LLM 시연 한계](docs/demo-and-llm.md)
- [검증 계획](docs/evaluation-plan.md)
- [근거/상태표](docs/evidence-register.md)
- [공개 전 점검](docs/github-publication-checklist.md)
- [CNN 폴더 실행 안내](cnn/README.md)
- [보안 점검 보고서](docs/security-review-2026-12-03.md)

> 공개 전에는 팀·공모전 자료 재배포 권한과 촬영 이미지에 타인 개인정보가 없는지 사람이 최종 확인해야 한다. 이 저장소는 CNN 구성 분류 예제를 재현하지만, 완성된 회로 안전 검사 장치는 아니다.
