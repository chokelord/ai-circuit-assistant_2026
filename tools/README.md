# 포트폴리오 메타데이터 검사 도구 (신규 작성)

이 Python 도구는 **이번 GitHub 포트폴리오 작성 시 새로 만든 보조 도구**다. 기존 ACAI 본체, 원본 CNN, 계측 모듈, Streamlit 내부 코드가 아니다.

로컬에서 Python 3.10+로 실행:

```bash
python tools/verify_recorded_metrics.py
python -m unittest discover -s tests -v
```

검사는 집계의 산술적 일관성(66장, 38/14/14, 11/14, 10/14, 3장 샘플)을 확인할 뿐, **이미지 분류 실행 여부, 정확도의 실제 재측정, 전기적 안전성을 검증하지 않는다.**
