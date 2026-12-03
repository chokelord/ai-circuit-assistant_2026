> **2026-12-03 포트폴리오 통합 안내:** 이 원본 README는 v141 당시 작성된 설명이며, 통합 저장소에서 실제 가중치 CPU 재검증 결과는 **검증 10/14 (71.4%), 시험 11/14 (78.6%)**입니다. 이전 발표 수치와 반대이므로 [별도 보고서](../docs/model-reproduction-2026-12-03.md)를 참고하세요. `cnn/tests/test_sanity.py`의 예전 고정 예상 수치만 수정했습니다.

# AI 회로 검증기 — AI 모델 시작 패키지

이 패키지는 **기존 OV3660 원본 사진 66장**과 사용자 제공 구멍 정답, 회로 배치별 데이터 분할을 보존한 학습용 패키지입니다.

## 무엇을 학습하나?

**1차 모델 `composition_cnn.pt` (소형 PyTorch CNN)**
- 입력: OV3660 사진 1장
- 출력: `empty`, `resistor_only`, `led_only`, `resistor_and_led` 4개 중 하나
- 출력 점수는 정규화된 소프트맥스 점수이며 **실제 정확도로 검증된 확률이 아닙니다**.
- **이 모델은 브레드보드 삽입 구멍을 예측하지 않습니다. 안전/정상/불가 판정도 하지 않습니다.**

이전 데이터셋에 들어 있는 `A1`, `F6` 같은 **구멍 이름은 정답**이지만, JPEG 안의 단자 위치 `(x,y)` 및 객체 사각형은 `null`입니다. 따라서 실제 핀/노드를 찾는 2차 모델은 다음 단계를 거쳐야 합니다.

1. 브레드보드 고정 위치 보정: 구멍 격자 ↔ 카메라 픽셀 좌표 변환 (촬영 각도나 배치가 바뀌면 다시 보정)
2. 저항과 LED 본체 바운딩 박스, 두 다리의 **삽입 지점 좌표**를 직접 검수·라벨링
3. 객체 검출/키포인트 CNN 학습 (YOLO Pose 등). 라이선스/의존성 확인 필요
4. 키포인트와 구멍 격자를 매칭하여 `N04_FJ`, `N06_FJ` 등 노드 후보 산출
5. 안전한 측정 장치를 통한 연결 확인 (현 시제품은 측정값 모의)
6. 재구성된 회로를 LLM에 전달해 정상·불가·위험 분석

## Windows 11 실행 (인터넷은 설치할 때만 필요)

1. ZIP 압축 해제
2. **`install.bat` 한 번 실행** — Python 가상환경을 `%LOCALAPPDATA%\ACAI_vision_v1`에 설치하므로 Windows 경로 길이 문제가 덜 발생합니다. Python 3.12 우선 사용
3. **`train.bat` 실행** — 분할 검증 후 CNN 학습, 최적 체크포인트 저장
4. `predict_example.bat` 실행 — 샘플 사진에 대해 4가지 구성 점수 출력
5. **`predict_new_photo.bat` 실행** — 파일 선택창에서 새로 촬영한 JPG 선택해 결과 보기
6. 결과는 `models/composition_cnn.pt`, `reports/composition_metrics.json`, `reports/test_predictions.json`, `reports/training_history.csv`에서 확인

명령어로 실행한다면, 가상환경 Python에서 `python scripts/train.py --epochs 35`, `python scripts/predict.py "사진경로.jpg"` 사용.

GPU 없어도 CPU에서 동작하도록 코드를 작성했습니다. 실제 학습 속도는 PC 사양에 따라 달라집니다. Windows에서 직접 실행은 검증하지 않았으며, 현재 개발 환경에서 Python 학습/추론 검증 결과가 동봉되어 있습니다.

## 검증 방법과 주의사항

- 66장은 33개의 촬영 배치(각 2장)로 구성되어 있습니다.
- `train` 38장 / `val` 14장 / `test` 14장. **동일 배치 두 장이 분할 사이에 걸치지 않도록** 검사합니다.
- 검증셋은 모델 체크포인트 선택에 사용. 시험셋은 선택 후 한 번만 평가. 시험셋 14장은 독립 배치 기준으로 **7개**뿐이므로 결과의 불확실성이 큽니다.
- 원본 데이터셋의 `terminal_1`/`terminal_2` 정보는 LED 애노드/캐소드에 대한 라벨이 아닙니다.
- `connected/disconnected`는 부품 간 공통 노드 유무이며 LED의 전기적 정상 작동을 뜻하지 않습니다.
- JPG에는 실제 전원 연결/전압/저항 정격 정보가 없는 경우가 많으므로 **이미지 분류 AI에서 위험 회로를 판단했다고 주장하면 안 됩니다.**

## 다음 학습 데이터 수집 추천

- 단순히 같은 위치 사진을 여러 장 복제하지 말고 **소자 위치/길이/방향/조명**을 바꾸면서 추가 촬영
- 지금 사진은 흐릿한 편이라 **초점 및 빛 반사 개선**이 정확한 구멍 인식에 중요합니다
- 소자 단자와 삽입 지점이 명확한 사진 추가
- 새로운 회로 배치를 촬영해서 **완전히 독립적인 테스트 데이터** 확보

## 2차 모델을 위한 실제 픽셀 라벨링 도구

`label_pixels.bat`를 실행하면 사진을 보면서 소자별로 **전체 영역 사각형 2클릭 + 단자 삽입 지점 2클릭**을 표시할 수 있습니다. 기존에 제공한 `F4`, `I9` 등의 실제 구멍 정답이 화면에 함께 표시됩니다.

- 사진 속 배치는 카메라 시점 때문에 **브레드보드 번호가 화면 왼쪽에서 오른쪽으로 증가한다고 단정하지 마세요.** 원본 보드 표시와 실제 구멍을 대조하세요.
- 판별할 수 없는 흐린 사진은 `검수 완료`를 누르지 않습니다.
- 새 라벨은 `dataset/pixel_labels/`에만 기록하고 기존 `dataset/annotations/` 원본 정답을 덮어쓰지 않습니다.
- 모든 수작업 검수가 끝난 뒤 `export_pose.bat`를 실행하면 YOLO Pose 형식으로 변환합니다. 미검수 사진은 변환 대상에서 제외합니다.
- 내보내기는 데이터 형식 변환일 뿐, **YOLO Pose 신경망 학습이 완료됐다는 뜻이 아닙니다.** 라벨 검수가 끝나야 학습할 수 있습니다.


## 2026-12-01 설치 오류 수정 (v1.1)

`py` 실행기가 없어도 `python.exe`와 일반적인 Python 설치 경로를 자동으로 검색합니다. `install.bat`를 실행한 뒤 `predict_new_photo.bat` 또는 `train.bat`를 실행하세요. Python 환경은 `%LOCALAPPDATA%\ACAI_vision_v1`에 생성됩니다. Python 자체가 없으면 Python 3.12를 설치해야 합니다.


## Windows 설치 오류 자동 복구 (v1.2, 2026-12-01)

- `py`/`python` 명령어가 없어도 `install.bat`가 Python 실행 파일을 탐색합니다.
- 호환 가능한 Python이 전혀 없으면 Windows 사용자 계정 내부에 **Python 3.12.10(64-bit)** 설치 파일을 **python.org 공식 서버에서 자동 다운로드하고 설치**합니다. 다운로드한 파일의 **Authenticode 디지털 서명**을 검증합니다. 관리자 권한과 시스템 PATH 변경은 필요하지 않습니다.
- 설치된 Python으로 프로젝트 전용 가상환경을 생성합니다. 기존 원본 이미지와 학습 모델은 변경하지 않습니다.
- 설치할 때는 **인터넷이 연결된 일반 Wi-Fi나 유선 LAN**을 사용하세요. `AI-Circuit-Camera`는 인터넷이 없는 ESP32 자체 Wi-Fi이므로 설치 다운로드에 사용할 수 없습니다.
- 네트워크 차단, 디지털 서명 검증 실패, Windows 보안 정책으로 자동 설치가 안 되면 [Python 3.12.10 공식 다운로드](https://www.python.org/downloads/release/python-31210/)에서 Windows 64-bit installer를 설치하고 `install.bat`를 다시 실행하세요.
- **실제 Windows에서의 자동 설치 성공은 이 개발 환경에서 직접 검증하지 못했습니다.** 설치 스크립트 정적 검사 및 ZIP 파일 무결성 검사를 수행했습니다.


## 2026-12-01 설치 v1.3 (기존 Python 자동 설치 실패 대체)

기존 v1.2에서는 python.org 설치 프로그램이 성공 코드로 종료해도 `python.exe`가 발견되지 않는 사례가 있었습니다. 원인이 PC마다 다를 수 있으므로 이전에 사용하던 무인 Python 설치 방식을 기본 설치에서 제거했습니다.

**새 기본 방식:** Python 없이 실행할 수 있는 Astral `uv` 0.13.10 실행 파일을 공식 릴리스에서 내려받아 SHA-256을 확인하고, `uv`가 관리하는 Python 3.12로 격리된 환경을 만듭니다. 시스템의 `py`/`python` 명령, 환경 변수 PATH, 기존 Python 설치 성공 여부에 의존하지 않습니다.

1. 일반 인터넷에 연결한 상태에서 **`install.bat` 실행**.
2. Python 3.12와 `torch`, `numpy`, `Pillow` 자동 설치가 완료될 때까지 오류 메시지를 확인.
3. 완료 후 **`predict_new_photo.bat`**로 새 사진 분류 시험 또는 **`train.bat`**로 재학습.
4. 문제가 생기면 `diagnose_install.bat` 또는 `%LOCALAPPDATA%\ACAI_Runtime\logs\vision_v13_install.log` 확인.

사용하는 `uv` 버전: **0.13.10**, 공식 다운로드: `https://releases.astral.sh/github/uv/releases/download/0.13.10/uv-x86_64-pc-windows-msvc.zip`, SHA256: `297b3881fe1adfb922becc2c1613202abb41dc83ea5ff43d472aa087ca1f8683`. 코드에 공개된 SHA-256 값으로 다운로드 무결성을 확인합니다. 관리되는 Python은 Astral의 `python-build-standalone` 배포판입니다. 인터넷 또는 보안 정책이 다운로드/실행을 차단할 수 있으며, 이 경우 로그에 오류가 표시됩니다.

이 개발 환경은 Windows가 아니므로 실제 Windows 설치 성공은 **아직 미검증**입니다. 프로젝트 데이터 66장과 이전 학습 모델은 변경하지 않았습니다.


## v1.4 설치 수정: 잘못된 Python 확인 방지

기존 설치기 v1.3에서는 `uv venv` 생성 직후 PowerShell 5.1의 `python -c` 인자 해석 및 오류 출력 억제로 Python이 실제 실행 가능해도 실패라고 오판할 여지가 있었습니다. v1.4에서는 별도 `tools/env_probe.py`를 실행해 64비트 Python 3.12인지 확인하고 실패 시 상세 오류를 남깁니다.

**기존에 설치된 Python이나 uv는 삭제하지 마세요.** `install.bat`는 `%LOCALAPPDATA%\ACAI_vision_v1` 환경이 정상 동작하면 이를 재사용합니다. 설치 문제가 남아 있으면 `diagnose_install.bat`를 실행하세요. `uv`가 설치한 Python 3.12.16은 시스템 PATH에 등록되어 있지 않아도 문제 없습니다.

Windows에서 실재 실행은 아직 미검증이며, 자동 설치가 성공했다는 보장은 없습니다.


## v1.4.1 Windows BAT 경로 수정

- `install.bat`가 PowerShell에 `-ProjectDir "%~dp0"`를 전달할 때 마지막 백슬래시가 닫는 따옴표에 영향을 주어, Windows에서 `경로에 잘못된 문자가 있습니다` 오류가 발생할 수 있었습니다.
- `-ProjectDir "%~dp0."`로 수정하여 닫는 따옴표 앞의 백슬래시를 없앴습니다.
- 에러가 계속 발생하면 PowerShell `ScriptStackTrace`를 표시해 문제가 발생한 정확한 줄을 찾기 쉽게 개선했습니다.
- 이전 uv-managed Python 3.12와 기존 가상환경을 삭제하거나 다시 설치할 필요는 없습니다. `install.bat` 실행 후 `predict_new_photo.bat`을 실행하세요.
- ZIP의 파일과 코드 검증은 수행했지만 실제 Windows 설치는 직접 실행해 검증하지 못했습니다.
