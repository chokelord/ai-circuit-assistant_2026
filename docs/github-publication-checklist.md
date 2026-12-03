# GitHub 공개 전 체크리스트 (업데이트 2026-12-03)

## 이번 ZIP에 실제로 포함됨

- `cnn/models/composition_cnn.pt`: 원본 PyTorch 체크포인트.
- `cnn/scripts/`: 모델 정의·전처리·추론·훈련·데이터 검증/픽셀 라벨 도구.
- `cnn/dataset/raw/`: 원본 촬영 JPEG 66장과 수신 메타데이터 JSON.
- `cnn/dataset/annotations/`, `cnn/dataset/pixel_labels/`, `cnn/dataset/splits/`: 수동 라벨/부분 픽셀 라벨/분할 목록.
- `cnn/reports/`: 원본 epoch 로그 및 테스트·검증 예측, 모델 평가 수치.
- `docs/`: 프로젝트 경력과 증거 구분, 보안·모델 재현 결과.

## 여전히 확보되지 않은 원본

- ESP32-S3 펌웨어, Windows GUI 수신·저장 코드, 최종 Streamlit `app.py` 등 전체 동작 소스.
- 실제 LLM API 성공 JSON 로그 및 보호 회로 기반 전기 계측 로그.
- 최종 발표·수상 결과를 확인할 증거, 시제품 작동 영상.

## 공개 전 반드시 사람이 확인

- [ ] 팀원, 학교, 공모전 및 사진/모델 원저작자의 공개 허가.
- [ ] 이미지·원본 메타데이터에서 개인 식별 정보 및 장치 고유값을 최종 점검.
- [ ] ngrok 토큰, 비밀번호, Wi-Fi 비밀, API 키, `.env` 비공개 확인.
- [ ] 원본 `.bat`/`.ps1` 설치 스크립트의 외부 다운로드 동작 확인; 필요 없으면 공개에서 제외.
- [ ] 모델이 실험용 4종 구성 분류이지 안전 판정기가 아님을 명시.
- [ ] 훈련 재실행 전 원본 모델 가중치 백업.

### 기존 GitHub Desktop 저장소에 반영하기

1. 최신 ZIP을 별도 폴더에 압축 해제한다.
2. 압축 해제한 `ai-circuit-assistant` 폴더의 **내용물 전체**를 기존 로컬 `ai-circuit-assistant_2026` 저장소 폴더 루트로 복사/덮어쓴다. `.git` 디렉터리는 건드리지 않는다.
3. GitHub Desktop → Current repository에서 `ai-circuit-assistant_2026` 선택 → Changes에 새 `cnn/`과 수정된 README/docs가 뜨는지 확인.
4. `Commit to main` → `Push origin`. 이미 만들어 둔 GitHub 저장소를 다시 생성할 필요는 없다.
