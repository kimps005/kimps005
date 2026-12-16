<picture>
  <source media="(prefers-color-scheme: dark)" srcset="profile/assets/header-dark.svg">
  <img src="profile/assets/header-light.svg" width="100%" alt="최민수 (Minsu Choi). 모델을 학습시키고, 작게 줄이고, 서비스로 내보내는 일을 합니다. AI 엔지니어 신입, 협성대학교 컴퓨터공학과 2027년 2월 졸업 예정.">
</picture>

[포트폴리오](https://kimps005.github.io/kimps005/)&emsp;[Hugging Face](https://huggingface.co/kimps005)&emsp;[kimps005@gmail.com](mailto:kimps005@gmail.com)

<br>

### 한 일

| 프로젝트 | 무엇을 만들었나 | 결과 |
|---|---|---|
| [**FinGuard AI**](https://github.com/kimps005/finguard-ai)<br>RAG 에이전트 | 공시를 근거로 인용해 주식 계좌를 진단하는 LangGraph 에이전트. 숫자는 LLM이 아니라 Decimal 계산 엔진이 만들도록 분리했습니다. | 공시 20건 RAGAS 평가에서 수치 오차 0/80, Context Precision 0.975. Faithfulness는 0.76으로 목표 0.90에 못 미쳤습니다. [평가표](https://github.com/kimps005/finguard-ai/blob/main/README.md#71-ragas-공시-20건-module-8) |
| [**CatchSmishing**](https://github.com/kimps005/CatchSmishing)<br>NLP 분류 | 문자 7개 범주를 분류하는 KLUE BERT 모델에 OCR과 URL 위협 정보를 결합한 스미싱 탐지 서비스. [catchsmishing.com](https://catchsmishing.com)에서 운영 중입니다. | INT8 동적 양자화로 FP32 대비 파일 크기 −58%, p50 지연 −47% (합성 SMS 2,800건). [모델](https://huggingface.co/kimps005/sms-category-model)&ensp;[벤치마크](https://github.com/kimps005/CatchSmishing/blob/main/benchmark_quantization.py) |
| [**LET'S HIM COOK!**](https://kimps005.github.io/kimps005/projects/lets-him-cook/)<br>로봇 VLA | Unity 시뮬레이션의 원격조작 시연 데이터로 서빙·수거 로봇의 X-VLA 정책을 파인튜닝했습니다. | 실패 원인을 계측한 뒤 재학습 |
| [**Pictory**](https://github.com/kimps005/Pictory)<br>생성형 AI | 아이가 그린 그림을 주인공으로 이야기, 삽화, 낭독을 생성하는 동화 앱. | 교내 해커톤 대상 |
| [**EGGG**](https://github.com/dainyeyo/miniproject)<br>이미지 생성 | AI와 함께 그리는 실시간 드로잉 퀴즈. SD-Turbo 이미지 생성 서버를 맡았습니다. | 팀 프로젝트, 서버 담당 |
| [**MOAGIL**](https://github.com/kimps005/MOAGIL)<br>모빌리티 | 동승자 하차 순서를 최적화해 차량 내비게이션으로 넘기는 Pleos 앱. 혼자 만들었습니다. | 경로 API 호출 24회 → 5회. [데모](https://moagil-eta.vercel.app/) |

<br>

### 쓰는 도구

**모델**&ensp;PyTorch, Transformers, KLUE BERT, X-VLA, INT8 동적 양자화<br>
**LLM**&ensp;LangGraph, pgvector, Gemini, RAGAS<br>
**서빙**&ensp;FastAPI(SSE), Docker Compose, PostgreSQL, Redis<br>
**앱**&ensp;Next.js, TypeScript, Kotlin, Flutter
