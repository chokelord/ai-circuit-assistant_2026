# ACAI 재현·검증 도구 (포트폴리오 갱신 시 작성)

원본 모델·코드는 `cnn/`에 있으며, 여기의 `verify_recorded_metrics.py`와 `evaluate_v141.py`는 포트폴리오 검사 목적의 **신규 보조 도구**다.

```bash
python tools/verify_recorded_metrics.py
python tools/evaluate_v141.py
python -m unittest discover -s tests -v
python cnn/tests/test_sanity.py
```

- 첫 명령은 문서 숫자 간의 산술적 일관성만 검사.
- 두 번째는 **가중치로 직접 추론**해 검증/시험 정확도 및 저장된 예측을 재확인.
- `cnn/tests/test_sanity.py`는 사용자 원본 패키지의 테스트를 **이미 제공된 일부 픽셀 라벨 상황에 맞게 동적 예상값으로 수정**한 것임. 원래 코드의 과거 6장 고정 가정은 현 데이터에서 실패함.
- 전기적 안전 실측·LLM API·실제 카메라 구동 테스트는 아니다.
