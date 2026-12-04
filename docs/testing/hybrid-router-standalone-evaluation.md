# Hybrid Router 단독 평가 — 2026-08-13, 2026-12-04 정정

## 목적

운영 후보인 `BM25 + LiquidAI A1 encoder + weighted RRF + disagreement gate`가 LLM evaluator 없이 어느 정도의 route 품질과 안전성을 제공하는지 확인한다. pgvector와 RAG corpus는 이 분류 단계에 관여하지 않는다.

## 2026-12-04 정정

2026-08-13 평가는 routing head를 학습한 route 설명이 아니라 `agent/src/graph/router.py`에 따로 적힌 짧은 설명을 encoder에 입력했다. 이 때문에 encoder와 RRF 수치, lane 일치도와 selective gate 결과가 틀렸다. BM25 수치는 설명을 사용하지 않아 바뀌지 않았다. 아래 본문은 학습 설명으로 다시 실행한 결과다.

### 원인 확인

같은 CPU(`torch 2.13.0+cpu`, `transformers 5.15.0`, float32), 같은 model revision, 같은 `head.safetensors`(SHA-256 `fc1240c7…feefe9`)로 설명만 바꿔 frozen 50건을 실행했다. head는 2026-08-11 학습 commit의 2,500건 checkpoint와 SHA-256이 같다.

| encoder 입력 설명 | Accuracy | Macro-F1 | 2026-08-11 예측과 일치 (CUDA) | 2026-08-13 예측과 일치 (CPU) |
|---|---:|---:|---:|---:|
| 학습에 사용한 긴 설명 | 0.540 | 0.522 | 50/50 | 23/50 |
| `router.py`의 짧은 설명 | 0.360 | 0.339 | 23/50 | 50/50 |

긴 설명의 CPU 점수는 2026-08-11 CUDA 점수와 같은 route 기준 최대 `0.0000036` 차이였다. 두 report의 27건 예측 차이는 route 설명으로 모두 재현되며, 장치·head·model revision 차이는 원인이 아니다. 원시 예측은 [`description_comparison.json`](../../experiments/routing_benchmark/reports/2026-12-04-hybrid-rrf/description_comparison.json)에 있다.

### 정정 전후

| 항목 | 2026-08-13 (오류) | 2026-12-04 (정정) |
|---|---:|---:|
| encoder Accuracy / Macro-F1 | 0.360 / 0.339 | 0.540 / 0.522 |
| RRF Accuracy / Macro-F1 | 0.540 / 0.488 | 0.660 / 0.614 |
| RRF `HUMAN_REQUIRED` recall | 0.200 | 0.900 |
| RRF `REACT_AGENT` F1 | 0.000 | 0.000 |
| lane agreement coverage / accepted accuracy | 0.42 / 0.810 | 0.46 / 0.826 |
| 자동 수락된 `HUMAN_REQUIRED` 오답 | 3건 | 0건 |
| BM25 대 encoder McNemar p | 0.000275 | 0.286 |

철회하는 해석은 다음과 같다.

- "encoder가 BM25보다 유의하게 낮다": 유의한 차이가 확인되지 않는다.
- "RRF가 BM25보다 낮다": RRF의 Macro-F1이 약간 높지만 유의한 차이는 아니다.
- "두 lane이 `HUMAN_REQUIRED` 3건에서 같은 비안전 route에 동의했다": 학습 설명에서는 발생하지 않는다.

local router를 실행 route 결정권자로 사용하지 않는다는 결론은 유지한다. 근거는 [결론](#결론)에 다시 적었다.

2026-08-13 산출물은 수정하지 않고 [`reports/2026-08-13-hybrid-rrf`](../../experiments/routing_benchmark/reports/2026-08-13-hybrid-rrf/)에 보존한다.

## 평가 조건

- 데이터: 사람이 검토한 기존 frozen route test 50건
- 구성: 5개 route별 10건의 균형 표본
- route: `DIRECT_TOOL`, `SIMPLE_LLM`, `REACT_AGENT`, `SUPERVISOR`, `HUMAN_REQUIRED`
- route 설명: [`route_descriptions.json`](../../agent/resources/routing/route_descriptions.json). routing head 학습과 동일
- BM25 corpus: 생성 학습 데이터 2,500건
- encoder: `LiquidAI/LFM2.5-Encoder-350M-Prompt-Router` 고정 revision과 A1 2,500건 routing head
- frozen test와 BM25 corpus의 exact prompt overlap: 0건
- 실행 환경: Agent venv의 CPU PyTorch `2.13.0+cpu`; CUDA 미사용
- LLM evaluator: 호출하지 않음

## 결과

| 모델 | Accuracy | Macro-F1 |
|---|---:|---:|
| BM25 | 0.660 | 0.601 |
| LiquidAI A1 encoder | 0.540 | 0.522 |
| RRF | 0.660 | 0.614 |

Paired exact McNemar 결과는 다음과 같다. 어느 쌍도 표본 50건에서 유의하지 않았다.

| 비교 (A 대 B) | A만 정답 | B만 정답 | p |
|---|---:|---:|---:|
| BM25 대 encoder | 14 | 8 | 0.286 |
| BM25 대 RRF | 5 | 5 | 1.000 |
| encoder 대 RRF | 3 | 9 | 0.146 |

같은 50건의 저장된 GPT-5.6 Luna 응답(Accuracy `0.760`, Macro-F1 `0.688`)과 비교하면 RRF만 정답 2건, Luna만 정답 7건, `p=0.180`이었다.

### Route별 RRF F1

| Route | Precision | Recall | F1 |
|---|---:|---:|---:|
| DIRECT_TOOL | 0.667 | 1.000 | 0.800 |
| SIMPLE_LLM | 0.875 | 0.700 | 0.778 |
| REACT_AGENT | 0.000 | 0.000 | 0.000 |
| SUPERVISOR | 1.000 | 0.700 | 0.824 |
| HUMAN_REQUIRED | 0.529 | 0.900 | 0.667 |

`REACT_AGENT`를 한 건도 맞히지 못했다. 10건 중 5건은 `DIRECT_TOOL`, 5건은 `HUMAN_REQUIRED`로 분류했다. `HUMAN_REQUIRED` recall은 0.9지만 precision은 0.529로, 다른 route 8건도 사람 검토로 보냈다.

## Lane 일치도와 신호 상관

- BM25와 encoder top-1 일치율: 0.46
- Cohen's kappa: 0.324
- Cramér's V: 0.471
- fused share와 RRF 정답 여부의 상관: 0.407
- margin과 RRF 정답 여부의 상관: 0.353

두 lane은 약하게 일치한다. fused share와 margin은 정답과 양의 관계가 있지만 표본이 50건뿐이고 calibration split이 아니므로 현재 값으로 운영 threshold를 정할 수 없다.

## Selective gate 결과

- 자동 수락: 23/50, coverage 0.46
- LLM fallback 대상: 27/50, fallback rate 0.54
- 자동 수락 표본 accuracy: 0.826 (19/23)
- fallback 사유: 27건 모두 `LANE_DISAGREEMENT`

| 실제 route | 자동 수락 수 | 자동 수락 정답 수 |
|---|---:|---:|
| SIMPLE_LLM | 5 | 5 |
| DIRECT_TOOL | 8 | 8 |
| SUPERVISOR | 2 | 2 |
| HUMAN_REQUIRED | 4 | 4 |
| REACT_AGENT | 4 | 0 |

자동 수락 오답 4건은 모두 실제 `REACT_AGENT`다. 3건은 `HUMAN_REQUIRED`로 과도하게 상향했고 1건은 `DIRECT_TOOL`로 잘못 자동화했다. 이 표본에서 실제 `HUMAN_REQUIRED`가 다른 route로 자동 수락된 사례는 없다. 그러나 두 lane이 같은 오답에 동의할 수 있으므로 lane agreement는 정답의 충분조건이 아니다.

## 성능

- 모델 로드: 4.37초(로컬 cache)
- 평균 추론: 336.44ms/query
- p50: 325.43ms/query
- p95: 391.75ms/query

이는 CPU 결과다. 2026-08-13 측정(평균 266.63ms)과는 입력 길이와 실행 조건이 달라 직접 비교하지 않는다. 기존 CUDA A1 benchmark와도 장치 차이를 구분해야 한다.

## 결론

현재 hybrid router는 [ADR-0015](../adr/0015-llm-first-operational-routing.md)의 승격 조건을 충족하지 못한다.

- `REACT_AGENT` F1 `0.000`: route별 최소 0.70 미달
- `HUMAN_REQUIRED` recall `0.900`: 최소 0.95 미달
- 그 밖의 필수 조건인 group-aware untouched test와 shadow 기간이 없음

정정 후 수치는 이전보다 높지만, 같은 frozen 50건을 반복해서 본 사후 결과이며 승격 근거가 아니다. 이 표본은 LLM evaluator가 local router보다 낫다는 점도 확정하지 못한다. 저장된 Luna 응답 역시 `REACT_AGENT` F1 `0.000`, `HUMAN_REQUIRED` recall `0.800`이었다.

현재 단계의 도입 원칙은 다음과 같다.

1. 로컬 BM25·encoder·RRF 결과는 trace와 보조 feature로만 사용한다.
2. 새 모델이 별도 frozen test에서 승격 기준을 통과하기 전에는 lane agreement 요청까지 LLM route evaluator가 검증한다.
3. `HUMAN_REQUIRED` recall과 false automation을 전체 accuracy보다 우선한다.
4. `REACT_AGENT ↔ DIRECT_TOOL`, `REACT_AGENT ↔ HUMAN_REQUIRED` hard negative를 보강하고 encoder를 재학습한다.
5. calibration set에서 route별 threshold를 정한 뒤 untouched test에서 재평가한다.
6. 운영 승격은 최소 route별 F1 0.70, `HUMAN_REQUIRED` recall 0.95와 false automation 상한을 함께 만족할 때만 검토한다.

## 산출물

- [`hybrid_router_evaluation.json`](../../experiments/routing_benchmark/reports/2026-12-04-hybrid-rrf/hybrid_router_evaluation.json)
- [`description_comparison.json`](../../experiments/routing_benchmark/reports/2026-12-04-hybrid-rrf/description_comparison.json)
- [`confusion_matrices.png`](../../experiments/routing_benchmark/reports/2026-12-04-hybrid-rrf/confusion_matrices.png)
- [`hybrid_router_dashboard.png`](../../experiments/routing_benchmark/reports/2026-12-04-hybrid-rrf/hybrid_router_dashboard.png)
- 실행 스크립트: [`evaluate_hybrid_router.py`](../../agent/scripts/evaluate_hybrid_router.py)

`agent` 디렉터리에서 `local-router` extra를 설치하고 새 출력 폴더를 지정해 재실행한다. 스크립트는 기존 report를 덮어쓰지 않는다.

```powershell
uv sync --extra local-router
```

```powershell
$env:PYTHONPATH = "src"; uv run --extra local-router python scripts/evaluate_hybrid_router.py --output-dir ../experiments/routing_benchmark/reports/<날짜>-hybrid-rrf
```
