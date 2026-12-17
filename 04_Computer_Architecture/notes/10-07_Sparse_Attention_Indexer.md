---
id: 10-07_Sparse_Attention_Indexer
title: 희소 어텐션 indexer 상태의 계층 배치 — Sparse-Attention Indexer Placement
type: technology
domain: [ai-accel, memory]
status: draft
related: [10_AI_LLM_서빙, PD_disaggregation_AI추론인프라_2026, 04_HBM, 05_CXL, 04_HBF]
---

# 희소 어텐션 indexer 상태의 계층 배치 — Sparse-Attention Indexer Placement
> 희소 어텐션(DeepSeek Sparse Attention 계열)은 토큰마다 indexer가 과거 전체를 점수화해 top-k만 attention에 넘긴다. KV만이 아니라 indexer 상태도 컨텍스트에 선형으로 커져, 어느 메모리 계층에 둘지가 서빙 병목이 됐다
> 🤖 자동 초안 (2026-12-07) — 다음 사람 검토 시 다듬을 것

## 무엇인가

- indexer는 모든 과거 토큰을 점수화하려고 HBM에 선형으로 커지는 index 상태(Indexer-K)를 둔다. 낮은 동시성에서도 HBM이 고갈돼 batch가 막힌다(IndexServe 초록).
- 이 상태는 매 레이어·매 decode step마다 전체를 스캔하지만, 한 번에 필요한 것은 현재 레이어의 상태뿐이다(IndexerStage 초록).
- KV cache만 offload해서는 indexer 상태가 GPU 메모리에 남는다. 그래서 indexer 상태와 KV를 각자의 접근 패턴에 맞춰 계층에 나누는 논문이 세 주에 걸쳐 이어졌다.
- 해법은 네 갈래다.
	- offload·staging: HBM에는 압축 사본이나 현재 레이어 분량만 두고 나머지를 호스트·외부 tier에 둔다.
	- 계산 위치 이동: GPU 캐시가 최근 선택 항목의 hit를 처리하고 PNM은 miss만 맡는다.
	- 서비스 분리: indexer의 저장과 선택 연산을 추론 엔진에서 떼어 여러 인스턴스가 공유한다.
	- 용량 전환: HBM을 캐시가 아니라 용량으로 써 KV 항목을 한 계층에만 둔다.

## 관련 딥다이브 논문 (갈래별, 날짜 순)

| 갈래 | 논문 | 한 줄 |
|---|---|---|
| offload | Twindex (2611.25078) | HBM에는 indexer 캐시의 압축 사본, 호스트에는 전체를 두어 1M 토큰에서 동시 요청 수 1.62–3.03배 |
| offload | XM-Sparse (2611.22280) | KV와 K-index 두 캐시를 각자의 I/O 방식으로 offload, 16K–1M 디코드 처리량이 PCIe 기반 ECHO 대비 최대 4.98배 |
| staging | IndexerStage (2611.28625) | 완료된 page를 공유 실행 버퍼로 staging, GPU당 로컬 저장 0.65–0.70GiB·batch 12.28–23.08% 증가 |
| 계산 이동 | ANOR (2611.30417) | GPU 캐시가 hit를 처리하고 PNM은 miss만 처리, HiSparse 대비 decode 2.3배 |
| 서비스 분리 | IndexServe (2611.41127) | indexer-as-a-service로 index 메모리와 연산을 풀링, Ascend A3에서 vLLM·SGLang 대비 2.46–10.35배 |
| 용량 전환 | XPool (2612.05921) | KV 항목을 한 계층에만 두는 zero-redundancy 풀, 활성 decode batch 최대 3.44배 |

## 계보·논문 연결

- 04_Memory 지도 계보 3(LLM 메모리 장벽)의 계층 배치 축에 IndexerStage·ANOR·Norn에 이어 IndexServe·XPool이 붙는다.
- [[05-11_HBF]]·[[09-03_CXL]]의 용량 tier 논문과 겹친다. ANOR의 PNM은 CXL 기반이고, HBF는 같은 병목을 용량 쪽에서 푼다.
- 서비스 분리 갈래는 [[10-06_PD_Disaggregation]]의 분리 서빙과 같은 발상이다. 분리 대상이 prefill·decode 단계에서 indexer로 내려왔다.
- 업계 채택 신호는 확인하지 못했다. 각 논문의 초록은 indexer를 쓰는 상용 희소 어텐션 모델 계열을 전제한다.
