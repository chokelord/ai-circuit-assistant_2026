> **2026-12-02 안내:** 이 문서는 기존 아이디어 검토 시점의 선행기술 정리입니다. ACAI는 이후 실제 ESP32 촬영·CNN 4종 분류 실험으로 진전했지만, 독창성/특허성을 새로 판정한 것은 아닙니다.

# 선행연구·유사기술 비교 — 2026-11-19 공개자료 확인

> **검토 범위:** 공개된 일부 논문/시스템/특허 페이지의 설명. 완전한 특허조사(FTO), 국내외 출원항 검토 또는 독창성 증명이 아니다. 공개자료의 출처 링크를 직접 검증하고 논문 전문을 추가 검토할 필요가 있다.

| 사례 | 이미 제시된 기능/시사점 | 제안과 겹치는 점 | 검증해야 할 차별화 질문 |
|---|---|---|---|
| [CircuitSense (2017, 학술 PDF)](https://ntuhci.org/wp-content/uploads/2017/12/circuitsense.pdf) | 브레드보드 실물 배치와 핀 위치를 감지해 디지털 표현 구성 | 실제 조립 현황 이해 | '정보 부족' 위험 설명이 기존 방식과 구별되는가? |
| [SchemaBoard (2020, KAIST)](https://pure.kaist.ac.kr/en/publications/schemaboard-supporting-correct-assembly-of-schematic-circuits-usi/) | 브레드보드 아래 LED를 이용해 올바른 연결 위치를 시각 안내 | 초보자 조립 안내 | 인지·질문·불확실성 관리가 별도 기여인가? |
| [국내 브레드보드 객체 검출 연구](https://www.kci.go.kr/kciportal/ci/sereArticleSearch/ciSereArtiView.kci?sereArticleSearchBean.artiId=ART002881001) | 객체 검출을 이용한 교육용 브레드보드 회로 분석 | 카메라 기반 부품/배선 분석 | 미관측·잠재 위험 논리를 어떤 실험으로 증명? |
| [BlinkBoard (2024)](https://pmc.ncbi.nlm.nih.gov/articles/PMC10844966/) | 수업 중 회로 조립 지원·모니터링 증강 브레드보드 | 조립 단계 도움 및 실시간 피드백 | 초보자 의도 질문의 실제 사용자 효익은? |
| [Circuit-Sensei GitHub](https://github.com/SeunghoCuber/CircuitSensei) | 라이브 카메라, annotate, 빌드·VERIFY 단계, Arduino 전기 검사 경로가 설명된 프로토타입 | 시각 입력·작업 안내·전기 검사 | 신기능을 주장하기 전 구현/실험 결과의 실질 차이 확인 |
| [Evaluating Generative AI as a Real-Time Troubleshooting Assistant (2026)](https://www.mdpi.com/2504-2289/10/9/310) | 전자 실습에서 AI가 문제 해결 보조, 실물 배치의 비전 확인 필요성을 논의 | 생성형 AI 회로 교육 보조 | 오류 탐지 성능·누락 질문의 평가를 어떻게 개선? |
| [US10901834: Interactive troubleshooting assistant](https://patents.google.com/patent/US10901834) | 이미지·센서·문자 등 멀티모달 입력을 이용하는 상호작용식 문제 해결 지원 | 멀티모달 진단·후속 질문 | 청구항 수준의 권리 관계 별도 확인 필요 |

## 중복되는 일반 기술

이미지 인식, 브레드보드 위치 추적, 오류 탐지, 조립 유도, 챗봇 피드백, 센서 측정이라는 **기술 요소 각각은 선행 작업과 상당히 겹친다**. 단순히 '카메라로 회로를 보고 초보자에게 설명'하는 것만으로 새롭다고 주장하기 어렵다.

## 구체화할 연구 가설

**가설(아직 실험 전):** 기존 비전 검사/일반 대화형 지원과 비교해 '검사에 필요한 정보가 부족한 항목을 적극 질문·보류하는 정책'을 넣으면, 근거 없이 안전하다고 답하는 사례를 낮출 수 있다. 시험 집단을 일반 LLM 단독 / 이미지 분석 / 규칙·추가 질문 결합으로 구분하고 동일한 상황을 부여해 비교해야 한다.

## 특허 가능성·권리 검토의 한계

논문·GitHub 자료는 범위 한정 참고일 뿐, 국가별 청구항/등록 유효성/중복 여부를 완전히 탐색하지 않았다. **독창성 보장, 선행기술 부재, 특허 등록 가능, 권리침해 없음** 등 단정 금지. 법적 판단은 전문 검토 필요.
