---
id: 10-06_PD_Disaggregation
title: PD disaggregation — 2026 AI 추론 인프라 표준 (cv-learn 분석)
source: https://www.cv-learn.com/efficient-ai-infrastructure/
source_author: Hyunggi Chang (2026-07-18)
type: frontier  # LLM compile — 핵심 claim은 1차 자료(아래 출처)로 재검증할 것
domain: [inference-infra]
status: draft
related: [Roadmap_CompArch]
note: 관련 [[Roadmap_CompArch]] 메모리시스템·인터커넥트·DSA 갈래. Roofline 사고의 서빙 경제학 적용 사례.
---

# PD disaggregation — Prefill/Decode 분리가 2026 추론 인프라 기준이 된 이유

**한 줄**: 가중치+KV를 VRAM에 눌러담는 max-fit 통합 서빙은 끝났다. Prefill(compute-bound)과 Decode(memory-bound)를 다른 GPU 풀로 분리하면 같은 하드웨어에서 더 싸고 빠르고 많이 서빙한다.

## 물리 — 왜 한 칩에서 둘을 못 돌리나 (§02)

| | Prefill | Decode |
|---|---|---|
| 병목 | 연산 FLOPs | HBM 대역폭 (매 스텝 전체 가중치+KV 읽기) |
| 포화 | 긴 요청 1개 = batch 1로 포화 (NVIDIA 벤치도 `max_batch_size=1`) | 수십~수백 요청 배칭 필요 |
| 지표 | TTFT | TPOT/ITL |
| 병렬화 | 작은 TP+SP, 장문은 청크드 PP | DP attention + Wide EP |

- **MoE 배치 산수**: Expert당 스텝당 토큰 수가 모자라면 GEMM→GEMV 전락(연산 강도 ~O(1) FLOP/byte). Wide EP 선순환: EP폭↑ → GPU당 Expert↓ → HBM이 KV로 풀림 → batch↑ → 전 Expert GEMM 유지.
- **max-fit 4중 실패**: ①Prefill이 Decode 간섭(ITL 스파이크, chunked prefill은 TTFT↔ITL 트레이드오프로 바꿀 뿐) ②페이즈별 병렬화 상이 ③커널도 상이(DeepEP normal vs low-latency, 한 통신그룹 공존 불가) ④작은 batch → MoE 효율 붕괴.

### 재도출 가능한 산수 (예제)
- Kimi K2.7(1T) FP8 가중치 ~1,000 GB + 런타임 ~90 GB + 256K KV ~18 GB ≈ 1,108 / 8×H200=1,128 GB → **동시 유저 1명**. KV = 256K tok × 70 KB (MLA 잠재 KV: 576 dim × 61 layer × 2 B/tok).
- 4노드(32× H200, 4,512 GB)로 확장: KV ~3,150 GB → batch 175. 그래도 활성 1,400/Expert 384 = Expert당 ~3.7토큰(얕은 GEMM), 256K Prefill 1개 오면 175명 전원 정지.
- 분리하면: batch가 노드 한계 → Decode 풀 한계로. DeepSeek Decode EP320 = GPU당 Expert ~1개.

### 그림 — DeepSeek V3 프로덕션 토폴로지 (1:10 비대칭)

```mermaid
flowchart LR
    R["Router / Load Balancer"] --> P & D
    subgraph P["Prefill 최소 유닛 · 4노드 · 32× H800"]
        P1["Attention TP4+SP · DP8 · MoE EP32<br/>~73.7k input tok/s / 노드"]
    end
    subgraph D["Decode 인스턴스 · 40노드 · 320× H800"]
        D1["Attention TP4+SP · DP80 · MoE EP320<br/>GPU당 ~1 Expert · ~14.8k output tok/s / 노드"]
    end
    P -- "KV 전달 (InfiniBand 비동기)" --> D
    classDef pre fill:#dbeafe,stroke:#2563eb,color:#1e3a5f
    classDef dec fill:#fee2e2,stroke:#dc2626,color:#7f1d1d
    class P,P1 pre
    class D,D1 dec
```

<figure>
<svg viewBox="0 0 800 150" role="img" aria-label="Prefill 32 GPU 대 Decode 320 GPU — 같은 모델을 국면별 GPU 풀로 나눈 1:10 배치">
<text x="16" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">PREFILL — 32 GPU</text>
<rect x="16" y="32" width="77" height="32" rx="6" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="108" y="52" font-size="10" fill="var(--sub)">← 같은 모델, 국면만 다른 풀</text>
<text x="16" y="94" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">DECODE — 320 GPU (10×)</text>
<rect x="16" y="104" width="768" height="32" rx="6" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
</svg>
</figure>

## 배치 기록 (핵심만)

| 운영자 | 구성 | 수치 |
|---|---|---|
| DeepSeek V3/R1 자체 프로덕션 | Prefill 32× H800(EP32) : Decode 320×(EP320) = **1:10** | 노드당 73.7k in / 14.8k out tok/s · 비용 $87k/일 vs 이론매출 $562k/일 |
| SGLang 재현 (96× H100) | 3P:9D 노드 | **$0.20/M 출력** — 당시 API의 ~1/5. "보조금 루머" 종결 |
| Mooncake/Kimi (FAST'25) | 128× H200 · 4P:12D + CPU DRAM/SSD KV 스토어 | 동일 SLO 유효용량 **+59~498%** |
| InferenceX GB300 vs GB200 | HBM 288 vs 192 GB | +50% HBM이 GB200에 없는 레시피(28P+32D EP16) 잠금해제 → **2.83×** (스펙비 초과) |
| 패브릭 비교 | GB200 NVL72 vs B200, 둘 다 PD 분리 | 4,130 vs 941 tok/s/GPU — NVLink 아일랜드 밖 all-to-all **18× 절벽** |

- **MTP**(자기 투기적 디코딩): memory-bound Decode의 노는 연산으로 드래프트 검증 → 유저당 최대 1.87×, $2.35/M → $0.11/M (GB300·R1).
- **실리콘화**: Rubin CPX = GDDR7 Prefill 전용 GPU. PD 분리가 칩 설계 전제로.
- 결론 질문의 전환: "모델이 어느 서버에 들어가나" → **"어떤 패브릭이 Decode 풀을 넓게 펼치게 해 주나"**.

## 주의
- Tenstorrent Galaxy 수치(500/900 tok/s/u)는 사내 실측·비공개 — 검증등급 낮음.
- "산술" 표기 수치 다수 = 공개값 나눗셈 파생. 소규모(수 노드) 배포에서 통합 서빙이 합리적인 경계선은 글이 다루지 않음.

## 1차 자료 (뼈대 3+α)
- DistServe (OSDI'24) — 학술적 원점: https://arxiv.org/abs/2401.09670
- Mooncake (FAST'25): https://arxiv.org/abs/2407.00079
- DeepSeek-V3 Tech Report §3.4: https://arxiv.org/pdf/2412.19437
- DeepSeek open-infra day-6 (마진 공개): github.com/deepseek-ai/open-infra-index
- LMSYS 대규모 EP / GB300 장문 컨텍스트 블로그, NVIDIA Dynamo 레시피
