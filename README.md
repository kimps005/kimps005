## 최민수 · AI Engineer

모델을 학습하고, 가볍게 만들고, 서비스로 내보냅니다.<br/>
수치는 측정 조건과 함께, 목표에 못 미친 결과도 그대로 기록합니다.

[Portfolio](https://kimps005.github.io/kimps005/) · [Email](mailto:kimps005@gmail.com) · [Hugging Face](https://huggingface.co/kimps005) · 협성대학교 컴퓨터공학과 (2027.02 졸업 예정)

<br/>

### Highlights

- **모델 경량화** — KLUE BERT 분류 모델을 INT8 동적 양자화해 CPU 서빙. 크기 −58%, p50 지연 −47%, 정확도 −0.11%p
- **RAG 평가 설계** — 공시 근거 인용 에이전트를 RAGAS·라벨셋으로 실측. 수치 오차 0/80, Context Precision 0.975, 미달 지표(Faithfulness 0.76)까지 공개
- **실패 진단 → 재학습** — VLA 정책의 실패 원인을 계측으로 좁혀 손실을 재설계. 서빙 성공 0–2/10 → 3/10

<br/>

### Projects

| | 무엇을 | 내가 한 일 | 결과 |
| :-- | :-- | :-- | :-- |
| **[FinGuard AI](https://kimps005.github.io/kimps005/projects/finguard-ai/)** | 공시 근거로 주식 계좌를 진단하는 LangGraph 에이전트 | 개인 프로젝트 · RAG 검색, GPU 서빙, 평가 파이프라인 | TTFT 0.644 s · 검증 Judge 오탐률 5% |
| **[CatchSmishing](https://kimps005.github.io/kimps005/projects/catchsmishing/)** | 문자·이미지·QR 스미싱 탐지 서비스 | 분류 모델 학습·양자화·HF 배포, OCR 전처리 | 모델 크기 −58% · [모델 카드](https://huggingface.co/kimps005/sms-category-model) |
| **[LET'S HIM COOK!](https://kimps005.github.io/kimps005/projects/lets-him-cook/)** | Unity 시뮬레이션 서빙·수거 VLA 에이전트 | 텔레옵 데이터 파이프라인, 실패 진단, X-VLA 재학습 | 459 에피소드 · 프레임 누락 0 |
| **[MOAGIL](https://kimps005.github.io/kimps005/projects/moagil/)** | 동승자 하차 순서 최적화 차량용 앱 | 1인 개발 · 경로 엔진, API, 차량 앱 | 외부 API 호출 24 → 5회 |
| **[Pictory](https://kimps005.github.io/kimps005/projects/pictory/)** | 아이 그림이 주인공이 되는 AI 동화 | TTS 낭독, 주인공 반영 검증, 4bit 로컬 서빙 | 교내 해커톤 대상 |
| **[EGGG](https://kimps005.github.io/kimps005/projects/eggg/)** | AI가 함께 그리는 실시간 드로잉 퀴즈 | SD-Turbo 이미지 생성 서버 | 1 step 실시간 생성 |

<br/>

### Stack

**Model** &nbsp; PyTorch · Transformers · Diffusers · LeRobot (X-VLA) · PaddleOCR<br/>
**LLM / RAG** &nbsp; LangGraph · BGE-M3 · pgvector · RAGAS · Gemini API<br/>
**Serving** &nbsp; FastAPI · Docker (CUDA) · Hugging Face Hub · PostgreSQL · Redis<br/>
**App** &nbsp; Next.js · TypeScript · Kotlin
