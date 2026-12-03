# v141 패키지 통합 안내

`cnn/`은 사용자가 제공한 `circuit_ai_model_starter_v141_path_fix (2).zip`의 **실제 원본**을 가져온 것이다. 모델·이미지·학습 로그는 새로 학습하거나 합성하지 않았다.

추가/변경 사항: `run_demo.py` 신규 제작; `tests/test_sanity.py`의 고정된 Pose 내보내기 기대치만 현재 제공된 픽셀 라벨 상태에 맞게 수정. 나머지 원본 스크립트·가중치·JPEG·어노테이션·실험 예측은 변경하지 않음.

일부 `dataset/pixel_labels/` 자료는 `reviewed` 필드가 true지만 실제 사용자 검수가 끝났다는 독립 증거로 보기 어렵다. 후속 위치 인식 학습용 정답 품질을 별도로 확인해야 한다.

재현 방법은 [저장소 최상위 README](../README.md) 참고.
