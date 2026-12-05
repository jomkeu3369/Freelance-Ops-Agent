# 전체 기술 스택

> 핵심 스택은 [README](../README.md#기술-스택)를 참고하세요.

애플리케이션 코드, 의존성·잠금 파일, 데이터베이스 마이그레이션, 배포·CI 설정을 기준으로 정리했습니다. 서비스 구현, 활성화 조건이 있는 통합, 개발·실험 도구를 구분합니다.

## 서비스 구현

| 영역 | 기술 | 사용하는 곳 |
| --- | --- | --- |
| Web 플랫폼 | **Next.js 16 · React 19 / React DOM · TypeScript 5 · JavaScript · Node.js 22** | App Router 기반 소개 페이지·업무 공간, 서버·클라이언트 렌더링 |
| 스타일·UI | **Tailwind CSS 4 · PostCSS · CSS 3D / SVG · next-themes · Phosphor Icons · Pretendard · Noto Sans KR Variable** | 반응형 화면, 다크 모드, 아이콘·한글 타이포그래피, 직접 그린 AI 동료 |
| 모션·그래픽 | **GSAP 3 · @gsap/react · ScrollTrigger · Three.js · WebGL · GLSL** | 스크롤 타임라인, 포인터 반응, 셰이더 기반 빛·입체 장면. IntersectionObserver·ResizeObserver로 가시성·레이아웃 변화 처리 |
| 대화·브라우저 API | **react-markdown · remark-gfm · Fetch / Streams API · HTML Drag and Drop** | 안전한 Markdown·GFM 표시, 스트리밍 응답, 프로젝트 보드 이동 |
| Business API | **Java 21 · Spring Boot 4 · Spring Web MVC · Jakarta Bean Validation · Jackson 3** | 고객·프로젝트·견적 API, 입력 검증, JSON 직렬화, 결정적 금액 계산 |
| 인증·보안 | **Spring Security · OAuth2 Resource Server · Nimbus JOSE/JWT · PyJWT · BCrypt · AES-256-GCM** | HS256 로그인 JWT, RS256 내부 위임 JWT, 워크스페이스 RBAC, 비밀번호 해시, SHA-256 refresh token 해시, BYOK 키 암호화, CORS·요청 제한 |
| Spring 데이터 접근 | **Spring Data JPA · Hibernate ORM / Vector · Spring JDBC / JdbcTemplate · PostgreSQL JDBC · HikariCP · Flyway** | 업무 데이터·벡터 매핑, 트랜잭션·커넥션 풀, 버전별 스키마 변경 |
| Agent API | **Python 3.12 · FastAPI · Uvicorn · Pydantic 2 · Pydantic Settings · asyncio · HTTPX** | 비동기 실행·검증·설정, Spring 내부 API와 모델 제공사 통신 |
| Agent 실행 | **LangGraph · langgraph-checkpoint-postgres · 자체 Bounded ReAct / StructuredTool** | 실행 상태 그래프, 도구 호출 한도, 사용자 확인(HITL), PostgreSQL 체크포인트·재개 |
| LLM 연결 | **OpenAI Python SDK · Responses API · JSON Schema Structured Outputs** | 구조화된 요구사항·견적 초안. 개인 키(BYOK)는 HTTPX로 예산 승인된 HTTPS 요청 실행 |
| Agent 데이터 접근 | **SQLAlchemy 2 Async ORM · Psycopg 3 · Alembic** | 실행·이벤트·작업 상태 저장과 Agent 전용 스키마 마이그레이션 |
| DB·검색 | **PostgreSQL 17 · pgvector · JSONB · Full-Text Search / tsvector · GIN · HNSW · btree_gist / GiST · RRF** | 업무·근거 저장, 키워드 검색, 기간 중복 제약. 코사인 벡터 검색·결과 결합은 구현 상태이며, 현재 제품 실행(플랫폼·개인 키)의 근거 조회는 키워드 검색 사용 |
| 비동기 작업·이벤트 | **PostgreSQL 기반 durable outbox / inbox · Spring Scheduling · SSE** | HTTP 명령 전달, 재시도·멱등성·lease, 실행 이벤트 저장·브라우저 재연결 |
| 문서·OCR | **pypdf · Pillow · Poppler / pdftoppm · Tesseract OCR (한국어·영어)** | PDF·텍스트·CSV·이미지 읽기, 별도 프로세스에서 제한된 로컬 OCR |
| API 계약·SDK | **REST / JSON · OpenAPI 3.1 · springdoc-openapi · Swagger UI · Python SDK** | Spring–Agent 계약 검증, 개발용 API 문서, Python 표준 라이브러리 기반 클라이언트 |
| 관측 | **Spring Boot Actuator · Micrometer · SLF4J · W3C Trace Context** | 상태·준비도 점검, 호출·지연 지표, 로그와 traceparent 전파 |

## 배포·운영

| 영역 | 기술 | 사용하는 곳 |
| --- | --- | --- |
| 빌드·패키징 | **npm / package-lock · uv / uv.lock · Gradle 9 / Kotlin DSL · Hatchling** | 프론트엔드·Agent 재현 가능한 의존성 설치, Java 빌드, Python SDK·벤치마크 패키징 |
| 컨테이너·CI/CD | **Docker · Docker Compose · Buildx / BuildKit · GitHub Actions · GHCR** | 멀티스테이지 이미지, 서비스별 테스트·이미지 발행, SHA 태그 기반 배포·롤백 |
| 서비스 호스팅 | **Vercel · Vultr · Caddy 2 · Eclipse Temurin 21 JRE · Linux · Bash / SSH / SCP** | Next.js 호스팅, VM의 Spring·Agent 실행, HTTPS·리버스 프록시, 배포 스크립트 |
| 백업·복구 도구 | **pg_dump / pg_restore · rclone / crypt · SHA-256 · OpenSSL** | DB 백업·복구 훈련, 암호화된 외부 백업 경로, 무결성 확인·배포용 키 생성. 외부 백업은 별도 설정 필요 |

## 선택 기능·구현된 통합

| 영역 | 기술 | 현재 사용 범위 |
| --- | --- | --- |
| 계층형 RAG | **RAPTOR · NumPy · spherical K-means · OpenAI Embeddings** | 계층 요약·검색과 임베딩 어댑터 구현. 현재 예산 경계에서는 유료 RAPTOR 생성·질의 임베딩 호출 차단 |
| 웹 조사 | **Tavily · HTTPX 기반 직접 HTTP/PDF 수집** | 도메인 허용 목록·수집 한도를 둔 검색 통합. 기본 비활성화이며, 켜면 플랫폼 실행에서 검색 크레딧과 예산 한도 안에서만 호출. 개인 키 실행에서는 차단 |
| 로컬 라우터 | **LiquidAI LFM2.5-Encoder-350M-Prompt-Router · PyTorch · Hugging Face Transformers · Safetensors · 자체 BM25 / RRF** | local-router 추가 설치와 shadow/진단 실행용. 기본 이미지에 모델 런타임을 설치하지 않으며 shadow 기본값은 OFF |
| 추적·대시보드 | **LangSmith · Prometheus 호환 지표 · Grafana 대시보드** | 추적·지표 endpoint는 기본 OFF. 대시보드 정의 제공; Prometheus·Grafana 서버는 별도 구성 |

OpenAI 연결 구현과 유료 기능의 활성화 상태는 별개입니다. 신규 제품 실행은 OpenAI를 지원하며, 플랫폼 비용·개인 키 실행에는 각각 예산 승인과 호출 한도를 적용합니다. [개인 키 실행 경계](../agent/README.md#개인-키-실행과-예산) · [관측 구성](../infra/observability/README.md)

## 테스트·품질·연구

| 영역 | 기술 | 검증·실험 대상 |
| --- | --- | --- |
| 프론트엔드 | **Node.js Test Runner · Playwright / Chromium · TypeScript tsc · ESLint 9 · typescript-eslint · React / Hooks / Next.js / JSX a11y 플러그인** | 단위·회귀·브라우저 테스트, 타입·접근성 규칙, 스크린샷 검증 |
| 백엔드 | **JUnit Jupiter · Spring Boot Test · MockMvc · Spring Security Test · Mockito · AssertJ · Hamcrest · ArchUnit · Testcontainers** | API·권한·도메인 경계, 실제 PostgreSQL/pgvector 통합 테스트 |
| Agent·계약·운영 | **pytest · pytest-asyncio · Ruff · mypy · Python unittest · openapi-spec-validator · k6** | Agent 회귀·평가 gate, 타입·린트, API 계약, 배포 순서·복구 스크립트, 부하·준비도 smoke test |
| Agent 연구·진단 | **Deep Agents · LangChain 생태계 · StateBackend · LangGraph CLI / Studio** | 제한된 파일 권한의 Research spike, Supervisor·라우팅 그래프 진단. Deep Agents는 검증용이며 제품 실행기에 연결하지 않음 |
| 분류·라우팅·검색 연구 | **Hugging Face Datasets / Hub · Transformers · PyTorch / CUDA · Safetensors · scikit-learn · OpenAI · LangSmith · NumPy · pandas · Matplotlib · python-dotenv** | DistilBERT·MiniLM·LiquidAI 비교, KLUE-MRC·KLUE RoBERTa cross-encoder·BERT QA reader, Dense + BM25 + RRF와 답변 가능성 평가 |
| 실행시간·스케줄러 연구 | **scikit-learn · XGBoost · joblib · NumPy · pandas · Matplotlib · Plotly · Streamlit** | 회귀·분류·온라인 학습, 스케줄링·재시도·공정성 시뮬레이션과 대시보드. 운영 스케줄러의 ML 적용과는 구분 |

<details>
<summary>의존성·과거 호환 코드의 구분과 근거 파일</summary>

- **과거 제공사:** 지원이 종료된 Gemini 생성·RAPTOR 어댑터와 운영 Google GenAI SDK 의존성을 제거했습니다. 기존 데이터의 `GEMINI` 값과 이력 표시, 과거 연결 조회·삭제는 유지합니다.
- **의존성 경계:** 애플리케이션의 ReAct·StructuredTool은 자체 구현입니다. Deep Agents와 `langchain-openai`는 검증 실험용 개발 의존성이며, Deep Agents의 전이 의존성에는 Google GenAI SDK가 포함됩니다. 운영 이미지는 개발 의존성을 설치하지 않습니다. 실제 벡터 저장·검색은 PostgreSQL 확장과 Hibernate Vector를 사용합니다.
- **이전 구성:** MongoDB·Beanie·Kafka·운영 FAISS 제거와 Redis 도입 보류는 [ADR-0003](adr/0003-remove-mongodb-kafka-faiss.md), [ADR-0023](adr/0023-defer-redis-until-measured-v3-need.md)에 기록했습니다.
- **구현 근거:** [프론트엔드 패키지](../frontend/package.json) · [Agent 패키지](../agent/pyproject.toml) · [Backend Gradle](../backend/build.gradle.kts) · [검색 구현](../backend/src/main/java/com/freelanceops/backend/domain/knowledge) · [첨부파일·OCR](../agent/src/attachments) · [공유 API 계약](../contracts) · [배포·운영](../infra) · [CI/CD](../.github/workflows) · [연구·벤치마크](../experiments) · [Python SDK](../sdk/python)

</details>

서비스를 나눈 대신 내부 인증과 API 계약을 별도로 관리합니다. 자세한 판단과 대안은 [서비스 경계](adr/0001-spring-python-service-boundary.md), [저장소 선택](adr/0002-postgresql-pgvector.md), [견적 계산·이력](adr/0019-immutable-grounded-quotation.md)에 정리했습니다.
