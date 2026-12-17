---
id: 10_AI_LLM_서빙
title: LLM 서빙 — Prefill/Decode · KV 캐시 · 배칭
type: concept
domain: [ai-accel]
status: draft
related: [AI_가속기, AI_저정밀_수치포맷, CXL, HBM]
---

# LLM 서빙 — Prefill/Decode · KV 캐시 · 배칭
> 자기회귀 LLM 추론을 다수 요청에 대해 운영하는 시스템 계층. 추론은 컴퓨트 바운드인 prefill과 대역폭 바운드인 decode의 두 국면으로 갈리고, 둘 사이의 상태인 KV 캐시가 메모리 용량을 지배한다 — "메모리 월 × LLM 추론" 명제의 소프트웨어 쪽 절반.

## 무엇인가
Transformer LLM의 생성은 자기회귀다: 다음 토큰 하나를 만들려면 지금까지의 모든 토큰이 문맥으로 필요하다. 이 한 문장이 추론을 성격이 정반대인 두 국면으로 쪼갠다.

- **Prefill — 프롬프트 국면 (요청당 1회).**
  - **동작** — 프롬프트의 모든 토큰을 한 번의 대형 행렬·행렬곱(GEMM)으로 동시 처리.
  - **성격** — 토큰 수만큼 병렬성이 있어 MAC 활용률이 높은 **컴퓨트 바운드** 작업.
  - **산출** — 두 가지: 첫 토큰(TTFT 결정)·**KV 캐시**.
- **Decode — 생성 국면 (토큰마다 반복).**
  - **동작** — 토큰을 한 번에 하나씩만. 매 스텝 모델 **가중치 전체 + 그 요청의 KV 캐시 전체를 HBM에서 다시 읽고**, 산출은 토큰 1개(행렬·벡터곱).
  - **연산강도 바닥** — 배치 1 기준 파라미터당 곱-누적 2 FLOP, FP16이면 읽은 바이트당 약 1 FLOP → 균형점이 수백 FLOP/바이트인 현대 GPU에서 연산기는 거의 논다.
  - **결론** — 토큰 간격(TPOT) 하한 ≈ 읽어야 할 바이트 ÷ HBM 대역폭 = **메모리 대역폭 바운드**.
- **KV 캐시.**
  - **왜 저장** — attention에서 각 토큰의 K·V 벡터는 이후 모든 스텝이 재사용하므로 재계산 대신 저장.
  - **크기 식** — 토큰당 = 2(K·V) × 레이어 수 × KV 헤드 수 × 헤드 차원 × 원소 바이트.
  - **예시** — 7B급 MHA 모델(레이어 32·헤드 32·헤드차원 128)이 FP16이면 토큰당 512 KB → 4K 시퀀스 요청 하나가 2 GB 점유, 시퀀스 길이·배치 크기에 비례해 계속 성장.
  - **다이어트** — MQA·GQA(KV 헤드 수 축소)·MLA(잠재 벡터로 압축, DeepSeek)가 이 식의 항을 모델 아키텍처 수준에서 깎는 시도.
- **배칭 계보.** 처리량 회복 수단 = 배칭 — 가중치 1회 읽기를 여러 요청에 상각(단 KV는 요청마다 고유해 상각 안 됨). 요청 길이가 제각각이라 정적 배칭은 짧은 요청이 긴 요청을 기다리며 슬롯 낭비. 계보:
  - **연속 배칭**(Orca, OSDI 2022) — 요청이 아니라 반복(iteration) 단위로 스케줄, 끝난 자리에 새 요청 즉시 투입.
  - **PagedAttention**(vLLM, SOSP 2023) — KV를 고정 크기 블록으로 페이징해 비연속 배치, 사전 예약·단편화로 KV 메모리의 60–80%를 낭비하던 기존 시스템을 4% 미만 낭비로.
  - **chunked prefill**(Sarathi-Serve, OSDI 2024) — 긴 prefill을 조각내 decode 배치에 끼워 넣어 두 국면의 간섭 완화.
  - **분리형 서빙**(Splitwise ISCA 2024 · DistServe OSDI 2024) — prefill 머신과 decode 머신을 아예 분리하고 KV를 인터커넥트로 전송.
  - **Mooncake**(FAST 2025 최우수논문) — KV 캐시의 저장·재사용·전송을 1급 자원으로 삼는 데이터센터 운영(Kimi 실서비스).

<figure>
<svg viewBox="0 0 800 264" role="img" aria-label="Prefill과 Decode 두 국면 대비 — 병렬 행렬곱 대 순차 토큰 생성">
<defs><marker id="as1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">PREFILL — 프롬프트 국면 (요청당 1회)</text>
<rect x="16" y="34" width="64" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="48" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 1</text>
<rect x="86" y="34" width="64" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="118" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 2</text>
<rect x="156" y="34" width="64" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="188" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 3</text>
<rect x="226" y="34" width="64" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="258" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 4</text>
<rect x="296" y="34" width="64" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="328" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 5</text>
<line x1="48" y1="60" x2="48" y2="74" stroke="var(--sub)" marker-end="url(#as1)"/>
<line x1="118" y1="60" x2="118" y2="74" stroke="var(--sub)" marker-end="url(#as1)"/>
<line x1="188" y1="60" x2="188" y2="74" stroke="var(--sub)" marker-end="url(#as1)"/>
<line x1="258" y1="60" x2="258" y2="74" stroke="var(--sub)" marker-end="url(#as1)"/>
<line x1="328" y1="60" x2="328" y2="74" stroke="var(--sub)" marker-end="url(#as1)"/>
<rect x="16" y="78" width="344" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="188" y="96" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">한 번의 대형 행렬곱(GEMM)</text>
<text x="188" y="112" text-anchor="middle" font-size="10" fill="var(--sub)">프롬프트 전체 병렬 처리 → KV 캐시 생성</text>
<rect x="16" y="134" width="344" height="48" rx="6" fill="var(--accent-soft)"/>
<text x="188" y="153" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">병목 = 연산 (컴퓨트 바운드)</text>
<text x="188" y="170" text-anchor="middle" font-size="10" fill="var(--sub)">MAC 활용률 높음 · TTFT(첫 토큰 지연) 결정</text>
<line x1="400" y1="14" x2="400" y2="186" stroke="var(--sub)" stroke-dasharray="3 3"/>
<text x="420" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">DECODE — 생성 국면 (토큰마다 반복)</text>
<rect x="420" y="34" width="80" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="460" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 N+1</text>
<line x1="500" y1="47" x2="516" y2="47" stroke="var(--sub)" marker-end="url(#as1)"/>
<rect x="520" y="34" width="80" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="560" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 N+2</text>
<line x1="600" y1="47" x2="616" y2="47" stroke="var(--sub)" marker-end="url(#as1)"/>
<rect x="620" y="34" width="80" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="660" y="51" text-anchor="middle" font-size="10" fill="var(--fg)">토큰 N+3</text>
<text x="716" y="51" font-size="10" fill="var(--sub)">…</text>
<line x1="602" y1="60" x2="602" y2="74" stroke="var(--sub)" stroke-dasharray="3 3" marker-end="url(#as1)"/>
<rect x="420" y="78" width="364" height="44" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="602" y="96" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">매 스텝: 가중치 전체 + KV 캐시 전체 재읽기</text>
<text x="602" y="112" text-anchor="middle" font-size="10" fill="var(--sub)">산출은 토큰 1개 — 행렬·벡터곱, 연산강도 바닥</text>
<rect x="420" y="134" width="364" height="48" rx="6" fill="var(--accent-soft)"/>
<text x="602" y="153" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">병목 = HBM 대역폭 (메모리 바운드)</text>
<text x="602" y="170" text-anchor="middle" font-size="10" fill="var(--sub)">토큰 간격(TPOT) 하한 ≈ 읽을 바이트 ÷ 대역폭</text>
<rect x="16" y="198" width="768" height="52" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="218" text-anchor="middle" font-size="11" fill="var(--fg)">prefill은 연산량으로, decode는 바이트 이동량으로 값을 치른다</text>
<text x="400" y="236" text-anchor="middle" font-size="11" fill="var(--fg)">같은 모델·같은 GPU에서 국면마다 병목이 다름 — 연속 배칭·chunked prefill·분리형 서빙의 출발점</text>
</svg>
<figcaption class="figcap">그림 — 두 국면 대비: 프롬프트는 한 번에 병렬로(컴퓨트 바운드), 생성은 토큰마다 가중치·KV 전체를 다시 읽으며 순차로(대역폭 바운드)</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **레이더 명제의 소프트웨어 쪽 절반.** "decode = 대역폭 바운드"가 메모리 월 × LLM 추론 수렴의 출발 사실이다. [[HBM]](대역폭), PIM(연산을 메모리로 — `../../../_Papers/maps/04_Memory.md` 계보 2), [[CXL]](용량 계층), HBF(용량–대역폭 절충)는 전부 같은 병목의 하드웨어 쪽 답 — 서빙 계층을 모르면 이 하드웨어들이 "왜" 나오는지 절반만 보인다.
- **SLO 이질성 → 머신·칩 분화.** TTFT(prefill)와 TPOT(decode)는 요구 자원이 다르다. Splitwise는 국면별로 다른 하드웨어 구성(연산 위주 대 대역폭 위주)까지 논증했고, 이 분화가 추론 전용 칩([[AI_가속기]]의 Ironwood·RNGD)과 decode를 겨냥한 PIM의 설계 논거다.
- **KV 캐시 = 새 메모리 계층 시민.** 페이징(가상 메모리 개념의 부활), prefix 재사용, 계층 오프로드, 압축·양자화 — OS 메모리 관리의 어휘가 통째로 KV에 재적용되는 중이다. KV 용량이 배치 크기 상한 = 처리량 상한을 정한다.
- **배칭 = 연산강도를 움직이는 노브.** 배치를 키우면 가중치 읽기가 상각되어 roofline 위 작업점이 오른쪽으로 이동한다(KV 읽기는 그대로) — 가속기 스펙을 "FLOPS 대 대역폭 비"로 읽는 감각과 짝을 이룬다.

<figure>
<svg viewBox="0 0 800 288" role="img" aria-label="KV 캐시 성장과 오프로드 계층 — HBM에서 CXL·SSD로 흘러넘치는 구조">
<defs><marker id="as2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">GPU 안 — 시퀀스가 길수록 KV가 HBM을 잠식</text>
<rect x="44" y="34" width="300" height="170" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="194" y="52" text-anchor="middle" font-size="10" fill="var(--sub)">HBM (수십 GB)</text>
<line x1="90" y1="84" x2="90" y2="66" stroke="var(--sub)" marker-end="url(#as2)"/>
<text x="232" y="78" text-anchor="middle" font-size="10" fill="var(--sub)">남은 공간 잠식 → 배치 크기 상한</text>
<rect x="58" y="88" width="272" height="56" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="194" y="110" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">KV 캐시 — 계속 성장</text>
<text x="194" y="128" text-anchor="middle" font-size="10" fill="var(--sub)">요청마다 고유 · 시퀀스 길이 × 배치에 비례</text>
<rect x="58" y="150" width="272" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="194" y="169" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">모델 가중치 (고정)</text>
<text x="194" y="185" text-anchor="middle" font-size="10" fill="var(--sub)">상주 — 줄이려면 저정밀 포맷</text>
<path d="M348 116 C 410 116, 420 56, 482 56" fill="none" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#as2)"/>
<text x="420" y="100" text-anchor="middle" font-size="10" fill="var(--sub)">가득 차면</text>
<text x="420" y="114" text-anchor="middle" font-size="10" fill="var(--sub)">아래 층으로</text>
<text x="490" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">오프로드 계층 (04_Memory 계보 3)</text>
<rect x="490" y="34" width="260" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="620" y="53" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBM — TB/s급 대역폭</text>
<text x="620" y="69" text-anchor="middle" font-size="10" fill="var(--sub)">용량 수십 GB · 활성 KV의 자리</text>
<line x1="620" y1="78" x2="620" y2="96" stroke="var(--sub)" marker-end="url(#as2)"/>
<text x="632" y="92" font-size="10" fill="var(--sub)">KV 오프로드</text>
<rect x="490" y="100" width="260" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="620" y="119" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">호스트 DDR · CXL 메모리</text>
<text x="620" y="135" text-anchor="middle" font-size="10" fill="var(--sub)">수백 GB급 — 대역폭은 한 단 아래</text>
<line x1="620" y1="144" x2="620" y2="162" stroke="var(--sub)" marker-end="url(#as2)"/>
<text x="632" y="158" font-size="10" fill="var(--sub)">더 넘치면</text>
<rect x="490" y="166" width="260" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="620" y="185" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">SSD · HBF</text>
<text x="620" y="201" text-anchor="middle" font-size="10" fill="var(--sub)">TB급 — HBF가 용량·대역폭 간극 겨냥</text>
<rect x="16" y="224" width="768" height="52" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="244" text-anchor="middle" font-size="11" fill="var(--fg)">장문맥·에이전트 워크로드가 KV를 "캐시"에서 "지속 상태"로 바꿨다</text>
<text x="400" y="262" text-anchor="middle" font-size="11" fill="var(--fg)">어느 층에 두고 언제 옮기나 — CXL 티어링·HBF·Near-storage가 전부 이 질문의 답</text>
</svg>
<figcaption class="figcap">그림 — KV 성장과 오프로드 계층: KV가 HBM을 채우면 DDR/CXL → SSD/HBF로 흘러넘긴다 (`_Papers/maps/04_Memory.md` 계보 3의 용량 축·계층 축과 접합)</figcaption>
</figure>

모델·정밀도·시퀀스·배치를 직접 조절하며 KV가 HBM을 얼마나 차지하는지 확인:

<div data-widget="kvcalc"></div>

## 핵심 구조
| 국면 | 연산 형태 | 병목 | 지표 |
|---|---|---|---|
| Prefill | 행렬·행렬곱(GEMM) — 프롬프트 전체 병렬 | 연산 (컴퓨트 바운드) | TTFT (첫 토큰 지연) |
| Decode | 행렬·벡터곱 — 토큰당 1스텝 순차 | HBM 대역폭 + KV 용량 | TPOT (토큰 간격) · 처리량 |

| 기법 | 핵심 아이디어 | 대표 |
|---|---|---|
| 연속 배칭 | 요청이 아닌 반복(iteration) 단위 스케줄 — 빈 슬롯 즉시 재충전 | Orca (OSDI 2022) |
| PagedAttention | KV를 고정 크기 블록으로 페이징 — 단편화 제거 | vLLM (SOSP 2023) |
| Chunked prefill | prefill을 조각내 decode 배치에 혼합 — 국면 간섭 완화 | Sarathi-Serve (OSDI 2024) |
| Prefill/Decode 분리 | 국면별 전용 머신 + KV 인터커넥트 전송 | Splitwise (ISCA 2024) · DistServe (OSDI 2024) |
| KV 중심 운영 | KV 저장·재사용·전송을 1급 자원으로 | Mooncake (Kimi, FAST 2025) |

## 현재 전선 (2026)
- **분리형 서빙의 표준화.** 논문(Splitwise·DistServe)에서 시작된 prefill/decode 분리가 vLLM·SGLang 등 오픈소스 스택과 NVIDIA Dynamo류 추론 프레임워크의 기본 구성 옵션으로 흡수되는 국면 — "국면별 자원 분리"가 데이터센터 설계 상식이 됐다.
- **워크로드 재정의: 에이전트·장문맥.** 멀티턴 에이전트와 긴 추론 체인은 prefix 재사용(공유 프롬프트 KV)과 계층 오프로드를 필수로 만든다 — KV가 요청 수명을 넘어 살아남는 상태 저장소가 되는 중(연구 레이더 동향 4 "agentic/reasoning 워크로드"의 서빙 쪽 얼굴).
- **KV 다이어트의 두 층.** 모델 층에서는 GQA가 표준이 됐고 MLA(잠재 압축)가 뒤를 이었으며, 시스템 층에서는 KV 압축·축출·양자화가 최대 물량 연구 축(레이더 동향 5 — Oaken 등 알고리즘+HW 코디자인으로 분화).
- **하드웨어로 내려온 분화.** decode 병목을 겨냥한 PIM(PAPI·CENT, `../../../_Papers/maps/04_Memory.md` 계보 2), CXL-tiered KV·near-storage 추론(레이더 동향 3), 추론 우선 칩(Ironwood) — 서빙 계층의 국면 분리가 실리콘 계층의 분화로 재현되고 있다.
- **순차성 자체를 공격.** 투기 디코딩(Medusa·EAGLE — 초안 토큰을 병렬 생성 후 검증)은 "스텝당 토큰 1개"라는 decode의 정의를 흔들어 대역폭당 토큰 수를 늘리는 곁가지 — `_Papers/maps/03_NPU.md` 계보 2의 곁가지 축.

## 계보·논문 연결
- 관계 지도: `../../../_Papers/maps/03_NPU.md` **계보 2 "LLM 추론 서빙: 커널과 시스템의 두 층"** — 이 문서의 뼈대. 커널 축(FlashAttention → FA-4)과 시스템 축(vLLM → Sarathi·FastGen → Splitwise·DistServe → Mooncake)의 병행 진화, 곁가지(투기 디코딩·KV 다이어트·오프로딩)까지.
- 관계 지도: `../../../_Papers/maps/04_Memory.md` **계보 3 "LLM 메모리 장벽: HBM 대안 지도"** — 위 KV 오프로드 도해의 하드웨어 쪽. 용량 축(HBF)·계층 축(CXL 티어링)·연산 이동 축(PIM)·경제 축의 공통 뿌리가 "자기회귀 디코딩 = 대역폭 바운드".
- 도메인 큐 `../../../_Papers/domains/03_NPU.md`: vLLM·Splitwise·Mooncake·Sarathi-Serve·DistServe 원논문 수집분(아래 1차 자료). 읽기 순서는 맵 제안대로 FlashAttention → vLLM → Sarathi-Serve → DistServe(또는 Splitwise) → Mooncake.
- 연구 레이더(cs-trends `/arch/radar`): **동향 3(Near-storage/CXL-tiered KV)·동향 5(KV 압축·축출·양자화)**가 이 문서의 "현재 전선"과 직결.
- 이웃 위키: [[HBM]]·[[CXL]] (병목의 하드웨어 쪽), [[AI_가속기]] (prefill/decode 이질성의 칩 설계 반영), [[AI_저정밀_수치포맷]] (같은 병목의 데이터타입 축 — 비트를 줄여 읽을 바이트 자체를 줄인다).

## 1차 자료
### 로컬 수집본
경로는 이 문서(`Notes/Wiki/AI/`) 기준 상대경로.
- `../../../_Papers/pdfs/2023_Kwon_Efficient_Memory_Management.pdf` — PagedAttention 원논문(SOSP 2023). KV 단편화 60–80% 낭비 수치의 출처.
- `../../../_Papers/pdfs/2023_Patel_Splitwise.pdf` — prefill/decode 머신 분리(ISCA 2024). 국면별 하드웨어 이질 구성 논증.
- `../../../_Papers/pdfs/2024_Zhong_DistServe.pdf` — 분리형 서빙의 goodput 논증(OSDI 2024).
- `../../../_Papers/pdfs/2024_Agrawal_Taming_Throughput-Latency_Tradeoff.pdf` — chunked prefill(OSDI 2024).
- `../../../_Papers/pdfs/2024_Qin_Mooncake_arXiv.pdf` — KV 중심 분리형 서빙, Kimi 운영(FAST 2025 최우수논문).
- `../../../_Papers/pdfs/2022_Pope_Efficiently_Scaling_Transformer.pdf` — 추론 스케일링 분석(배치·병렬화·메모리 비용 모델)의 표준 출발점.

### 웹 1차 자료
- Orca (연속 배칭 원전, 로컬 미수집): https://www.usenix.org/conference/osdi22/presentation/yu — OSDI 2022, iteration-level scheduling.
