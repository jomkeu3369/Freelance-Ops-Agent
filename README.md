<div align="center">

# Freelance Ops Agent

### 고객 문의를 근거 있는 견적으로 바꾸는 AI 업무 도구

**AI는 초안을 만들고, 금액은 코드가 계산하며, 발행은 사람이 결정합니다.**

[서비스 소개](https://www.freelance-ops.site) · [업무 공간 시작](https://www.freelance-ops.site/workspace) · [기술 포트폴리오](docs/portfolio/README.md)

개인 프로젝트 · 2025.11 ~ 현재 · 기획, 프론트엔드, 백엔드, AI, 배포

</div>

[![Freelance Ops 서비스 소개](docs/assets/readme/landing-overview.png)](https://www.freelance-ops.site)

- **금액은 코드가 계산합니다.** Spring이 `BigDecimal`로 계산하고, 사용자가 항목별 근거와 가정을 검토해 발행합니다. [견적 설계](docs/adr/0019-immutable-grounded-quotation.md)
- **기준에 못 미친 자동화에는 결정권을 주지 않았습니다.** 로컬 라우터는 승격 기준에 미달해 선택적 비교(shadow)에만 연결합니다. [라우팅 평가](#1-로컬-라우팅-평가와-정정)
- **틀린 평가는 바로잡았습니다.** 평가 입력의 불일치를 재현해 BM25 + encoder RRF의 macro-F1을 0.488에서 0.614로 정정했습니다. [정정 전후 비교](docs/testing/hybrid-router-standalone-evaluation.md#2026-12-04-정정)

## 문제와 흐름

프리랜서가 받는 고객 문의는 짧고 모호합니다. 범위와 비용을 정하려면 요구사항을 정리하고, 빠진 정보를 다시 묻고, 근거 자료와 단가를 연결해야 합니다. 이 과정이 메신저·메모·엑셀에 흩어지면 **"왜 이 금액이 나왔는가"** 를 나중에 설명할 수 없습니다.

| 단계 | 사용자가 하는 일 | 시스템이 하는 일 |
| --- | --- | --- |
| 1. 문의 등록 | 고객·요구사항·일정·예산 입력, 파일 첨부 | 첨부 문서에서 텍스트를 추출하고 필요한 경우 OCR 실행 |
| 2. AI 분석 | 부족한 정보 질문에 답변 | 요구사항·근거 정리. 불확실하면 실행을 멈추고 질문(HITL) |
| 3. 견적 검토·발행 | 핵심·권장·확장 3안 비교 후 발행 | 금액은 규칙 기반 계산, 발행본은 수정 불가 버전으로 보존 |
| 4. 결과 기록 | 실제 매출·비용·공수 입력 | 견적과 실제 결과 비교 |

## 주요 화면

<table>
<tr>
<td width="50%" valign="top"><a href="docs/assets/readme/chat-analysis.png"><img src="docs/assets/readme/chat-analysis.png" alt="예약 웹사이트 제작 문의를 AI가 분석해 포함할 작업과 확인할 내용을 정리한 대화 화면" /></a><br/><b>대화로 요구사항 검토</b><br/>AI가 포함할 작업과 견적 전에 확인할 내용을 정리합니다.<br/><sub>2026-10-09 소스 · 합성 데이터</sub></td>
<td width="50%" valign="top"><a href="docs/assets/readme/quote-review-2026-12-04.png"><img src="docs/assets/readme/quote-review-2026-12-04.png" alt="예약 사이트 견적의 작업 항목, 가정과 예상 합계를 검토하는 화면" /></a><br/><b>견적 검토</b><br/>항목별 단가·가정을 확인하고, 합계는 코드가 계산합니다.<br/><sub>2026-12-04 로컬 빌드 · 합성 데이터</sub></td>
</tr>
<tr>
<td width="50%" valign="top"><a href="docs/assets/readme/personal-key-cost-notice.png"><img src="docs/assets/readme/personal-key-cost-notice.png" alt="개인 키 실행 전 모델, 예상 비용과 실행 한도를 안내하는 화면" /></a><br/><b>개인 AI 연결</b><br/>실행 전에 모델과 예상 비용·실행 한도를 보여 줍니다.<br/><sub>2026-10-09 소스 · 합성 데이터</sub></td>
<td width="50%" valign="top" align="center"><a href="docs/assets/readme/custom-pets.png"><img src="docs/assets/readme/custom-pets.png" alt="원하는 말투와 판단 성향을 입력해 AI 동료를 미리보는 설정 화면" width="200" /></a><br/><b>나만의 AI 동료</b><br/>말투·판단 성향을 입력하고 무료 미리보기로 확인합니다.<br/><sub>2026-10-06 소스</sub></td>
</tr>
</table>

---

## 핵심 엔지니어링 사례

### 1. 로컬 라우팅 평가와 정정

**가설:** 실행 경로 선택을 로컬 모델에 맡기면 LLM 비용과 지연을 줄일 수 있다고 보았습니다.

**검증:** 사람이 검토한 test 50건(5개 경로별 10건)에서 비교했습니다.

| 지표 | 로컬 encoder | BM25 + encoder RRF | LLM |
| --- | ---: | ---: | ---: |
| macro-F1 | 0.522 | 0.614 | 0.688 |
| `HUMAN_REQUIRED` recall | 0.80 | 0.90 | 0.80 |
| `REACT_AGENT` F1 | 0.19 | 0.00 | 0.00 |
| p50 지연 | 21.7ms (CUDA) | 비교 제외 | 2,040.5ms |
| 50건 API 비용 | $0 | $0 | $0.045 |

<sub>encoder(LiquidAI A1)와 LLM(GPT-5.6 Luna)은 2026-08-11, RRF는 2026-12-04 측정입니다.</sub>

**결론:** 세 구성 모두 로컬 라우터 승격 기준(경로별 F1 0.70, `HUMAN_REQUIRED` recall 0.95)에 미달해 로컬 모델에 결정을 맡기지 않았습니다. 일반 플랫폼 요청 중 규칙으로 경로가 정해지지 않는 것은 LLM이 평가하지만, 이 결과로 LLM의 우위나 안전성이 입증된 것은 아닙니다. [상세 분석](docs/portfolio/ai-routing-and-rag-reliability-case-study.md)

**정정:** 2026-08-13 평가는 encoder에 학습 때와 다른 경로 설명을 입력했습니다. 이를 재현해 고치자 RRF macro-F1이 0.488에서 0.614로 바뀌었고, 당시 설계 근거였던 위험 요청 오분류 사례는 사라졌습니다. 경로 설명은 한 파일로 합치고 회귀 테스트로 고정했습니다. [정정 전후 비교](docs/testing/hybrid-router-standalone-evaluation.md#2026-12-04-정정)

RAG 답변 가능성 평가(KLUE-MRC 파생 650건, test 200건 고정)에서도 Hybrid Top-5의 Recall@5는 0.87이었지만, 로컬 verifier의 수락 정밀도가 0.75여서 최종 허용 판단을 맡기지 않았습니다.

초기 local-first 설계는 [ADR-0015](docs/adr/0015-llm-first-operational-routing.md)로 대체했고, 신뢰된 실행 계약(직접 도구, 프로젝트 분석)은 LLM 평가 전에 규칙으로 확정하도록 [ADR-0028](docs/adr/0028-trusted-contract-routing-fast-path.md)에서 보완했습니다. 아래는 일반 플랫폼 실행에서 LLM 평가가 필요한 경로입니다.

```text
Spring 인증·RBAC → 규칙 기반 Safety/Authority Gate ─(위험·권한 불명확)→ HUMAN_REQUIRED
                                    └─(통과)→ LLM route evaluator ─(실패·거부·조작 탐지)→ HUMAN_REQUIRED
                                                    └→ 실행 graph → 쓰기 Tool 실행 직전 Spring 권한 재검증
```

로컬 라우터는 기본 비활성화된 shadow 비교에만 연결되며, 비교 결과는 LLM 평가 입력에서 제외합니다. 개인 키(BYOK) 실행은 경로 평가 모델을 호출하지 않습니다. 같은 안전 검사와 실행 계약 규칙을 먼저 적용하고, 나머지 요청은 단일 LLM 경로로 고정합니다. [재현 코드](experiments) · [개인 키 실행과 예산](agent/README.md#개인-키-실행과-예산)

### 2. AI 초안과 코드 기반 견적 계산

- **견적 버전 보존:** 발행 시점의 내용을 보존하고 변경 사항은 새 개정본으로 기록합니다. 변경 이력과 항목별 근거를 추적할 수 있습니다. [ADR-0019](docs/adr/0019-immutable-grounded-quotation.md)
- **근거 없는 항목 금지:** 모든 항목은 evidence 또는 assumption 중 정확히 하나에 연결됩니다. 이 규칙은 DB `CHECK` 제약과 Java entity 불변조건 양쪽에서 강제합니다.
- **정해진 규칙에 따른 계산:** Spring 서비스가 할인 상한을 검증하고, `QuotationCalculator`가 수량×단가, 최소 금액, 할인, 위험 버퍼, 세금을 `BigDecimal`과 명시적 반올림으로 계산합니다.
- **서비스 경계:** Spring이 인증·권한·업무 데이터를 맡고, Python Agent는 RS256 위임 토큰으로 권한이 제한된 Spring 내부 API만 호출합니다. ([ADR-0001](docs/adr/0001-spring-python-service-boundary.md))
- **끊겨도 이어지는 실행:** LangGraph 체크포인트를 PostgreSQL에 저장해 사용자 답변 후 분석을 이어갑니다. 서비스 간 명령은 PostgreSQL 기반 outbox/inbox(재시도·멱등성·lease)로 전달하고, 브라우저는 SSE가 끊겨도 다시 연결해 이어 봅니다.

### 3. 비용과 장애 대비

| 위험 | 통제 방법 |
| --- | --- |
| 검증 안 된 모델 사용 | 승인·shadow·signal-only 상태를 기록한 모델 레지스트리와 허용 목록. 검증 안 된 모델로 자동 fallback하지 않음 |
| 동시 호출 폭주 (1 vCPU 서버) | 동시 호출 상한, 대기 timeout, provider·모델별 circuit breaker |
| 승인하지 않은 라우팅 모델의 배포 | CI release gate가 모델 레지스트리의 승인 상태를 확인하고, 저장된 평가 결과의 accuracy, macro-F1, `HUMAN_REQUIRED` recall, p95, 비용을 기준값과 대조. 미달이면 CI가 실패해 Agent 자동 배포 차단. 모델을 다시 실행해 평가하지는 않음 |
| 개인 API 키 과금 | AES-256-GCM으로 키 암호화, 실행 전 예상 비용 안내, 호출·토큰·시간 한도. 재개해도 한도는 초기화되지 않음 |
| Prompt injection·모델의 도구 호출 | 사용자 입력을 비신뢰 필드로 전달하고, 엄격한 JSON 스키마로 응답을 검증하며, 평가 모델에 실행 도구를 제공하지 않음 |

운영 구성을 줄이기 위해 MongoDB·Kafka·FAISS를 걷어냈고, Redis는 필요성이 측정될 때까지 도입을 보류했습니다. ([ADR-0003](docs/adr/0003-remove-mongodb-kafka-faiss.md), [ADR-0023](docs/adr/0023-defer-redis-until-measured-v3-need.md)) → [AI Platform 사례](docs/portfolio/ai-platform-engineering-case-study.md)

### 4. 배포와 운영

- **배포:** Next.js는 Vercel에, Spring·Agent는 Vultr VM(Docker Compose + Caddy)에 공개 배포했습니다. `main`에서 변경 경로에 따라 자동 배포 범위를 정하고, 관련 CI를 통과한 뒤 배포합니다. Agent와 Backend가 모두 대상이면 이 순서대로 배포하며, SHA 태그 이미지로 롤백할 수 있습니다. [자동 배포 워크플로](.github/workflows/production-auto-cd.yml)
- **검증:** Agent pytest, Spring API·권한 및 PostgreSQL/pgvector 통합 테스트, Frontend 단위·Playwright 브라우저 테스트, OpenAPI 계약 및 배포·롤백 검사를 실행합니다. 실행 건수와 범위는 [2026-10-16 CI 및 배포 기록](docs/portfolio/product-evidence.md#최근-확인한-서비스-검증배포--2026-10-16)에서 확인할 수 있습니다. 이 기록은 이후 변경분을 포함하지 않습니다.
- **운영 도구:** `pg_dump`/`pg_restore` 복구 훈련, k6 부하 시나리오, Actuator·Micrometer 지표, W3C traceparent 전파, Grafana 대시보드 정의.

→ [제품 버전과 배포 근거](docs/portfolio/product-evidence.md) · [검증 기록](docs/testing/README.md)

---

## 아키텍처

![시스템 아키텍처와 배포 파이프라인](docs/assets/readme/system-architecture-pipeline.png)

<sub>구성 요소를 요약한 그림입니다. LangSmith 추적과 Tavily 웹 조사는 기본 비활성화이며, 임베딩 호출은 현재 제품 실행에서 차단됩니다. Agent도 PostgreSQL에 직접 연결해 실행 상태와 체크포인트를 저장합니다.</sub>

| 계층 | 역할 |
| --- | --- |
| **Frontend** (Next.js 16, React 19, TypeScript) | 업무 공간, 스트리밍 대화, 견적 검토, 고객용 공유 링크 |
| **Backend** (Spring Boot 4, JPA, Spring Security) | 인증·workspace RBAC, 고객·프로젝트·견적 API, 금액 계산, 사용량·비용 원장 |
| **Agent** (FastAPI, LangGraph, OpenAI Responses API) | Safety Gate, 라우팅, 분석 graph, Bounded ReAct, HITL 재개, OCR |
| **Data** (PostgreSQL 17, pgvector) | 업무 데이터, Agent 전용 스키마, 키워드 검색(tsvector). 벡터 결합 검색(HNSW + RRF)은 구현했지만 현재 제품 실행에서는 비활성 |

![Agent 실행 구조](docs/assets/readme/agent-architecture.png)

## 기술 스택

| 영역 | 핵심 기술 |
| --- | --- |
| AI / Agent | FastAPI · LangGraph · OpenAI Responses API |
| Backend | Java 21 · Spring Boot 4 · Spring Security |
| 데이터·검색 | PostgreSQL 17 · 전문 검색 (pgvector·RRF 결합은 현재 비활성) |
| Frontend | Next.js 16 · React 19 · TypeScript |
| 배포 | Docker Compose · GitHub Actions |

활성화 조건이 있는 통합(RAPTOR, Tavily, LangSmith 등)과 실험 전용 도구는 [전체 기술 스택](docs/TECH_STACK.md)에 구분해 두었습니다.

---

## 한계와 다음 단계

- 라우팅·RAG 수치는 **오프라인 평가**(라우팅 50건, RAG 200건) 결과입니다. 실제 사용자 트래픽으로 다시 검증하지 않았습니다.
- LLM 라우팅 수치는 2026-08-11 비교 평가의 결과입니다. 운영용 비공개 프롬프트의 분류 품질은 이 수치로 검증되지 않았습니다.
- 2026-12-04 RRF 정정 수치는 오류를 확인한 뒤 같은 test 50건을 다시 평가한 결과입니다. 새로운 holdout과 shadow 기간으로는 검증하지 않았습니다.
- 플랫폼 실행은 질의 임베딩의 비용 경계가 없어 호출을 차단하고, 개인 키 실행은 호출하지 않습니다. 두 경우 모두 키워드 검색을 사용합니다.
- AI Gateway 상태는 단일 프로세스 메모리에 있습니다. 7일 이상의 운영 SLO(p95, 거부율, 실제 실행 비용)는 아직 측정하지 않았습니다.
- 외부 백업 경로를 이용한 실제 복구와 RPO/RTO는 별도 설정이 필요하며, 아직 검증하지 않았습니다.
- **다음 단계:** production pilot으로 운영 지표 수집 → 단일 인스턴스 한계가 확인되면 Redis 기반 분산 admission 검토

---

<details>
<summary><b>로컬에서 실행하기</b></summary>

Docker Compose와 Node.js 22가 필요합니다. [.env.example](.env.example)과 [frontend/.env.example](frontend/.env.example)을 각각 `.env`, `frontend/.env.local`로 복사하고 환경 변수를 설정합니다.

루트 `.env`는 Compose의 변수 치환에 사용합니다. 컨테이너에 전달되는 변수는 각 서비스의 `environment`에서 정합니다. Agent·Backend를 직접 실행할 때는 필요한 변수를 해당 프로세스에 설정합니다.

```bash
docker compose -f docker-compose-infra.yaml up -d --wait
docker compose -f docker-compose.yaml up --build -d --wait
```

별도 터미널에서 프론트엔드를 실행한 뒤 `http://localhost:3000`에 접속합니다.

```bash
cd frontend
npm ci
npm run dev
```

서비스를 따로 실행하거나 운영에 배포할 때는 [Backend 안내](backend/README.md), [Agent 안내](agent/README.md), [인프라 안내](infra/README.md)를 따릅니다.

**문제 해결**
- 로컬 API가 연결되지 않을 때: 두 Compose 구성이 정상 실행 중인지, 프론트엔드 API 주소가 `frontend/.env.example`과 맞는지 확인합니다.
- Swagger 인증 오류: 로그인으로 발급한 access token을 `Authorize`에 입력합니다. ([인증·권한 안내](backend/README.md#사용자-인증))
- 분석이 중단됐을 때: 표시된 오류와 실행 한도를 확인합니다. ([실행 한도 설명](agent/README.md#개인-키-실행과-예산))

</details>

## 문서

- **사례 연구:** [AI 라우팅·RAG 신뢰성](docs/portfolio/ai-routing-and-rag-reliability-case-study.md) · [AI Platform Engineering](docs/portfolio/ai-platform-engineering-case-study.md)
- **설계:** [ADR 목록](docs/adr/README.md) · [V2 제품·기술 명세](docs/V2_SPECIFICATION.md) · [전체 기술 스택](docs/TECH_STACK.md)
- **실행·검증:** [Backend](backend/README.md) · [Agent](agent/README.md) · [인프라](infra/README.md) · [검증 기록](docs/testing/README.md)
- **기능:** [AI 동료 개인화](docs/frontend/PET_CUSTOMIZATION.md) · [개인 API 키 연결](docs/frontend/BYOK_CONNECTIONS.md)
