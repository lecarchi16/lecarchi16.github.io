---
id: 10-03_Low_Precision_Formats
title: 저정밀 수치 포맷 — FP32에서 FP4·MX까지
type: concept
domain: [ai-accel]
status: draft
related: [AI_LLM_서빙, AI_가속기, GPU_아키텍처]
---

# 저정밀 수치 포맷 — FP32에서 FP4·MX까지
> 딥러닝이 IEEE FP32에서 출발해 지수·가수 비트를 깎아 내려온 수치 포맷 계열(TF32·BF16·FP16·FP8·FP4·INT8/4)과 그 부족분을 메우는 블록 스케일링(MX). 비트 반감 = 메모리 사용·대역폭 절반 + 같은 실리콘에서 행렬 처리량 배증 — decode 병목을 데이터타입 쪽에서 공격하는 축이다.

## 무엇인가
부동소수점은 세 조각이다: **부호 1비트 + 지수(어느 자릿수 근처인가 = 범위) + 가수(그 안에서 얼마나 촘촘한가 = 정밀도)**. 값 ≈ ±(1.가수) × 2^(지수−바이어스). 같은 비트 예산에서 지수에 더 주면 표현 범위가 넓어지고, 가수에 더 주면 눈금이 촘촘해진다 — 저정밀 포맷의 역사는 이 배분 싸움의 역사다.

- **FP32 (1/8/23)** — 기준선. 학습의 마스터 가중치·누적(accumulation)은 지금도 고정밀에 남는다: 곱은 저비트로 해도 부분합 누적은 FP16/FP32로 하는 것이 텐서코어의 기본 구도다.
- **FP16 (1/5/10)** — 첫 혼합정밀 학습 포맷. 지수 5비트라 최대값 65504 — 그래디언트가 쉽게 넘치거나 사라져 loss scaling을 동반해야 했다.
- **BF16 (1/8/7)** — FP32의 지수 8비트를 그대로 두고 가수만 잘랐다. 범위가 FP32와 같아 loss scaling 없이 학습이 돌고, FP32 상위 16비트 절단만으로 변환 → 학습의 사실상 표준이 된 이유.
- **TF32 (1/8/10, 19비트만 사용)** — 포맷이라기보다 텐서코어 내부 연산 모드. FP32 입력을 받아 내부에서 가수를 10비트로 절단 → 코드 수정 없이 Ampere 텐서코어 가속을 먹인다.
- **FP8 — E4M3 대 E5M2** (NVIDIA·Arm·Intel 공동 제안 2022, OCP 8비트 표준화). 같은 8비트의 두 배분:
  - **E4M3**(1/4/3) — 최대 448·inf 없음, 눈금 우선(가중치·활성값용).
  - **E5M2**(1/5/2) — 최대 57344·IEEE식 inf/NaN, 범위 우선(동적 범위가 넓은 그래디언트용).
  - **채택** — Hopper 텐서코어가 두 변종을 네이티브 지원하며 학습·추론 실전에 진입.
- **FP4 E2M1 (1/2/1)** — 표현 가능한 크기 값이 {0, 0.5, 1, 1.5, 2, 3, 4, 6}의 ± 16개뿐. 단독으로는 불성립, **스케일링과 결합해서만** 의미 → Blackwell이 마이크로텐서 스케일링을 업고 네이티브 지원.
- **INT8 / INT4** — 지수가 없는 균일 격자 정수, 스케일 인자 하나로 실수 구간을 매핑. 추론 양자화의 고전 경로(Turing부터 텐서코어 네이티브)이며 INT4는 가중치 전용 양자화(GPTQ·AWQ 계열)의 주력.
- **마이크로스케일링 MX** (OCP 2023 — AMD·Arm·Intel·Meta·Microsoft·NVIDIA·Qualcomm 공동):
  - **구성** — **원소 32개 블록마다 8비트 공유 스케일(E8M0, 2의 거듭제곱)**, 원소는 FP8/FP6/FP4/INT8로 → 지수 역할을 블록 밖으로 외주화해 원소 비트를 가수에 몰아준다.
  - **NVFP4 변형** — 블록 16 + FP8(E4M3) 스케일(2의 거듭제곱 제약 없음) + 텐서 수준 FP32 스케일.
- **Outlier 문제** — 저비트가 어려운 진짜 이유.
  - **현상** — 수 B 파라미터급 이상 LLM의 활성값에는 특정 채널에 크기가 자릿수로 큰 outlier가 나타난다(LLM.int8()의 관찰).
  - **왜 치명적** — 텐서 하나에 스케일 하나면 outlier가 범위를 독점해 나머지 값이 0 근처로 뭉개진다.
  - **해법 계열** — 스케일 세분화(per-channel → per-block = MX), 난이도 이전(SmoothQuant — 활성값의 어려움을 가중치로), 중요 가중치 보호(AWQ), 2차 정보 보정(GPTQ).

<figure>
<svg viewBox="0 0 800 296" role="img" aria-label="비트 레이아웃 비교 — FP32·BF16·FP16·FP8·FP4의 부호·지수·가수 구획">
<rect x="80" y="8" width="14" height="12" fill="var(--accent-soft)" stroke="var(--line-2)"/>
<text x="100" y="18" font-size="10" fill="var(--sub)">지수 (범위)</text>
<rect x="200" y="8" width="14" height="12" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="220" y="18" font-size="10" fill="var(--sub)">가수 (정밀도)</text>
<text x="340" y="18" font-size="10" fill="var(--sub)">맨 앞 1비트 = 부호(S) · 폭 = 비트 수 비례</text>
<text x="16" y="54" font-size="10" font-weight="700" fill="var(--fg)">FP32</text>
<rect x="80" y="36" width="22" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="91" y="54" text-anchor="middle" font-size="10" fill="var(--sub)">S</text>
<rect x="102" y="36" width="176" height="28" fill="var(--accent-soft)" stroke="var(--line-2)"/>
<text x="190" y="54" text-anchor="middle" font-size="10" fill="var(--fg)">지수 8</text>
<rect x="278" y="36" width="506" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="531" y="54" text-anchor="middle" font-size="10" fill="var(--fg)">가수 23</text>
<text x="16" y="100" font-size="10" font-weight="700" fill="var(--fg)">BF16</text>
<rect x="80" y="82" width="22" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="91" y="100" text-anchor="middle" font-size="10" fill="var(--sub)">S</text>
<rect x="102" y="82" width="176" height="28" fill="var(--accent-soft)" stroke="var(--line-2)"/>
<text x="190" y="100" text-anchor="middle" font-size="10" fill="var(--fg)">지수 8</text>
<rect x="278" y="82" width="154" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="355" y="100" text-anchor="middle" font-size="10" fill="var(--fg)">가수 7</text>
<text x="444" y="100" font-size="10" fill="var(--sub)">FP32와 지수 동일 — 범위 유지, 상위 절단 변환</text>
<text x="16" y="146" font-size="10" font-weight="700" fill="var(--fg)">FP16</text>
<rect x="80" y="128" width="22" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="91" y="146" text-anchor="middle" font-size="10" fill="var(--sub)">S</text>
<rect x="102" y="128" width="110" height="28" fill="var(--accent-soft)" stroke="var(--line-2)"/>
<text x="157" y="146" text-anchor="middle" font-size="10" fill="var(--fg)">지수 5</text>
<rect x="212" y="128" width="220" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="322" y="146" text-anchor="middle" font-size="10" fill="var(--fg)">가수 10</text>
<text x="444" y="146" font-size="10" fill="var(--sub)">최대 65504 — 오버플로 관리(loss scaling) 필요</text>
<text x="16" y="188" font-size="10" font-weight="700" fill="var(--fg)">FP8</text>
<text x="16" y="202" font-size="10" font-weight="700" fill="var(--fg)">E4M3</text>
<rect x="80" y="174" width="22" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="91" y="192" text-anchor="middle" font-size="10" fill="var(--sub)">S</text>
<rect x="102" y="174" width="88" height="28" fill="var(--accent-soft)" stroke="var(--line-2)"/>
<text x="146" y="192" text-anchor="middle" font-size="10" fill="var(--fg)">지수 4</text>
<rect x="190" y="174" width="66" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="223" y="192" text-anchor="middle" font-size="10" fill="var(--fg)">가수 3</text>
<text x="268" y="192" font-size="10" fill="var(--sub)">최대 448 · inf 없음 — 스케일링과 결합 사용</text>
<text x="16" y="234" font-size="10" font-weight="700" fill="var(--fg)">FP4</text>
<text x="16" y="248" font-size="10" font-weight="700" fill="var(--fg)">E2M1</text>
<rect x="80" y="220" width="22" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="91" y="238" text-anchor="middle" font-size="10" fill="var(--sub)">S</text>
<rect x="102" y="220" width="44" height="28" fill="var(--accent-soft)" stroke="var(--line-2)"/>
<text x="124" y="238" text-anchor="middle" font-size="10" fill="var(--fg)">지수 2</text>
<rect x="146" y="220" width="22" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="157" y="238" text-anchor="middle" font-size="10" fill="var(--fg)">1</text>
<text x="180" y="238" font-size="10" fill="var(--sub)">가수 1비트 — 크기 값 {0, 0.5, 1, 1.5, 2, 3, 4, 6}의 ± 뿐, 블록 스케일 없이는 불성립</text>
<rect x="16" y="260" width="768" height="30" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="279" text-anchor="middle" font-size="11" fill="var(--fg)">막대의 왼쪽 절반이 사라질 때마다 메모리 사용·대역폭 부담도 절반 — decode 병목을 데이터타입에서 공격</text>
</svg>
<figcaption class="figcap">그림 — 비트 레이아웃 비교(폭 = 비트 수 비례): FP32 → BF16/FP16 → FP8 → FP4로 내려가며 지수·가수가 깎이는 과정</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **비트 절반 = decode 병목 직접 완화.** decode의 토큰 속도 하한 = "읽을 바이트 ÷ HBM 대역폭"([[10-05_LLM_Serving|AI_LLM_서빙]]). 가중치·KV의 비트를 반으로 줄이면 같은 HBM에서 토큰 속도 상한이 배가 되고, 같은 용량에 배 크기의 모델·배치가 들어간다 → 포맷은 정확도와 메모리 월 사이의 환율.
- **같은 실리콘에서 처리량 배증.** 곱셈기 면적·에너지는 피연산자 폭에 따라 줄어 텐서코어는 세대마다 저비트 배속 제공. 정밀도 릴레이 = Volta FP16 → Turing INT8/INT4 → Ampere TF32·BF16 → Hopper FP8 → Blackwell FP4 + 마이크로텐서 스케일링, AMD도 CDNA 4에서 FP4·FP6 합류([[07-01_GPU_Architecture|GPU_아키텍처]]의 정밀도 릴레이 도해가 이 연표).
- **포맷 = 표준 전장.** IEEE 754 바깥에서 업계 컨소시엄(FP8 공동 제안, OCP MX)이 사실상 표준을 만들고 있고, 4비트에서는 NVFP4 대 MXFP4의 경쟁 구도 — 포맷은 하드웨어에 박히는 순간 세대 단위로 고정되므로 아키텍트의 결정 사항이다(연구 레이더 동향 2 "포맷 전쟁").
- **스케일링 로직의 하드웨어화.** 블록 스케일 곱·outlier 처리·고정밀 누적이 텐서코어와 가속기 데이터패스 안으로 들어왔다 — 수치 포맷이 소프트웨어 문제가 아니라 아키텍처 설계 변수가 됐다는 뜻.

## 핵심 구조
확립된 포맷만. 비트 구성은 부호/지수/가수.

| 포맷 | 비트 구성 (부호/지수/가수) | 대표 용도 |
|---|---|---|
| FP32 | 1/8/23 | 범용 기준선 · 마스터 가중치 · 누적 |
| TF32 | 1/8/10 (19비트만 사용) | Ampere 텐서코어의 FP32 대체 연산 모드 |
| BF16 | 1/8/7 | 학습 표준 — FP32 범위 유지 |
| FP16 | 1/5/10 | 혼합정밀 학습(loss scaling 동반) · 추론 |
| FP8 E4M3 | 1/4/3 (최대 448) | 가중치·활성값 — Hopper 이후 학습·추론 |
| FP8 E5M2 | 1/5/2 (최대 57344) | 그래디언트 — 범위 우선 |
| FP4 E2M1 | 1/2/1 | 블록 스케일과 결합한 추론(Blackwell 네이티브) |
| INT8 | 8비트 정수 (지수 없음) | 고전 추론 양자화 — Turing 이후 네이티브 |
| INT4 | 4비트 정수 | 가중치 전용 양자화(GPTQ·AWQ 계열) |
| MXFP4 | E2M1 × 32개 + E8M0 공유 스케일 8비트 | OCP 블록 포맷 — 개방 표준 진영 |
| NVFP4 | E2M1 × 16개 + FP8(E4M3) 스케일 | NVIDIA Blackwell 변형 — 세밀 스케일 |

<figure>
<svg viewBox="0 0 800 272" role="img" aria-label="정밀도와 범위의 트레이드 — E4M3 대 E5M2, 그리고 MX 블록 공유 지수">
<defs><marker id="ap2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">FP8 두 변종 — 같은 8비트, 다른 배분</text>
<rect x="16" y="36" width="170" height="72" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="101" y="58" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">E4M3</text>
<text x="101" y="76" text-anchor="middle" font-size="10" fill="var(--sub)">지수 4 · 가수 3</text>
<text x="101" y="92" text-anchor="middle" font-size="10" fill="var(--sub)">최대 448 · 눈금 촘촘</text>
<rect x="206" y="36" width="170" height="72" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="291" y="58" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">E5M2</text>
<text x="291" y="76" text-anchor="middle" font-size="10" fill="var(--sub)">지수 5 · 가수 2</text>
<text x="291" y="92" text-anchor="middle" font-size="10" fill="var(--sub)">최대 57344 · 범위 넓음</text>
<line x1="150" y1="132" x2="40" y2="132" stroke="var(--sub)" marker-end="url(#ap2)"/>
<line x1="240" y1="132" x2="352" y2="132" stroke="var(--sub)" marker-end="url(#ap2)"/>
<text x="95" y="152" text-anchor="middle" font-size="10" fill="var(--sub)">가수↑ 정밀 우선</text>
<text x="296" y="152" text-anchor="middle" font-size="10" fill="var(--sub)">지수↑ 범위 우선</text>
<rect x="16" y="166" width="360" height="44" rx="6" fill="var(--accent-soft)"/>
<text x="196" y="184" text-anchor="middle" font-size="11" fill="var(--fg)">가중치·활성값 = E4M3 · 그래디언트 = E5M2</text>
<text x="196" y="200" text-anchor="middle" font-size="11" fill="var(--fg)">무엇이 먼저 부족한가(눈금 대 범위)의 선택</text>
<line x1="400" y1="14" x2="400" y2="210" stroke="var(--sub)" stroke-dasharray="3 3"/>
<text x="420" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">MX — 블록 공유 지수 (OCP 2023)</text>
<rect x="500" y="34" width="200" height="30" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="600" y="53" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">공유 스케일 E8M0 · 8비트</text>
<line x1="600" y1="64" x2="446" y2="92" stroke="var(--sub)"/>
<line x1="600" y1="64" x2="488" y2="92" stroke="var(--sub)"/>
<line x1="600" y1="64" x2="530" y2="92" stroke="var(--sub)"/>
<line x1="600" y1="64" x2="572" y2="92" stroke="var(--sub)"/>
<line x1="600" y1="64" x2="614" y2="92" stroke="var(--sub)"/>
<line x1="600" y1="64" x2="656" y2="92" stroke="var(--sub)"/>
<line x1="600" y1="64" x2="698" y2="92" stroke="var(--sub)"/>
<line x1="600" y1="64" x2="740" y2="92" stroke="var(--sub)"/>
<rect x="428" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="446" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<rect x="470" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="488" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<rect x="512" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="530" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<rect x="554" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="572" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<rect x="596" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="614" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<rect x="638" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="656" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<rect x="680" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="698" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<rect x="722" y="96" width="36" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="740" y="113" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<text x="593" y="140" text-anchor="middle" font-size="10" fill="var(--sub)">원소 32개 블록이 스케일 하나를 공유 (도해는 8개로 축약)</text>
<rect x="420" y="156" width="364" height="54" rx="6" fill="var(--accent-soft)"/>
<text x="602" y="176" text-anchor="middle" font-size="11" fill="var(--fg)">지수를 블록 밖으로 외주화 — 원소 비트는 가수에 집중</text>
<text x="602" y="194" text-anchor="middle" font-size="11" fill="var(--fg)">outlier의 오염 반경도 텐서 전체에서 블록 단위로 축소</text>
<rect x="16" y="224" width="768" height="36" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="246" text-anchor="middle" font-size="11" fill="var(--fg)">지수 = 표현 범위, 가수 = 눈금 간격 — 모자란 지수는 블록 스케일이 대신 진다</text>
</svg>
<figcaption class="figcap">그림 — 왼쪽: 같은 8비트를 두고 갈린 E4M3(정밀)·E5M2(범위) / 오른쪽: MX의 블록 공유 지수 — FP4 시대의 성립 조건</figcaption>
</figure>

## 현재 전선 (2026)
- **FP4의 추론 상용 진입.** Blackwell 네이티브 FP4 + 마이크로텐서 스케일링이 트리거가 되어 AMD CDNA 4(FP4·FP6)까지 합류 — 4비트 추론이 연구가 아니라 제품 스펙이 됐다. 그 위에서 NVFP4 대 MXFP4 대 메타데이터 증강 포맷의 제안이 수개월 단위로 이어지는 포맷 전쟁 국면(연구 레이더 동향 2).
- **학습의 저비트 강하.** FP8 학습은 DeepSeek-V3가 세밀 블록 스케일링으로 대규모 실증했고, 다음 질문은 "학습까지 FP8 아래로 내려가는가" — MXFP4 네이티브 학습 연구(Quartet 등, 레이더 참조)가 그 전선.
- **outlier 연구의 지속.** 블록 스케일링으로도 남는 outlier를 겨냥한 마이크로스케일링 변형(MicroScopiQ 등)이 이어진다 — outlier 처리를 어디까지 하드웨어에 넣을지가 가속기 설계 질문.
- **포맷 조합의 시스템화.** 가중치·활성값·KV에 각각 다른 비트를 배정하는 조합 설계(QServe의 W4A8KV4)가 커널·서빙 시스템과 공동 설계되는 흐름 — 포맷 선택이 단일 텐서가 아니라 서빙 스택 전체의 결정이 됐다.
- **KV 캐시로 확전.** 가중치 양자화에서 KV 캐시 양자화로 물량이 이동(레이더 동향 5) — [[10-05_LLM_Serving|AI_LLM_서빙]]의 KV 용량 문제와 이 문서가 만나는 지점.

## 계보·논문 연결
- 관계 지도: `../../../_Papers/maps/03_NPU.md` **계보 3 "희소성·양자화: 모델 다이어트의 두 레인"**의 양자화 레인 — 16비트 고정소수점 입증(Gupta 2015) → GOBO → GPTQ·SmoothQuant → AWQ → QServe → AlphaQ·STaRQuant. 이 문서의 포맷 표가 그 레인이 딛고 서는 데이터타입 지반이다.
- 도메인 큐 `../../../_Papers/domains/03_NPU.md`: GPTQ·SmoothQuant·AWQ·QServe 원논문 수집분(아래 1차 자료). 읽기 순서는 맵 제안대로 SmoothQuant → GPTQ → AWQ → QServe.
- 이웃 위키:
  - [[07-01_GPU_Architecture|GPU_아키텍처]] — 정밀도 릴레이 도해(Volta FP16 → Blackwell FP4)가 이 문서의 하드웨어 쪽 연표.
  - [[10-05_LLM_Serving|AI_LLM_서빙]] — 이 포맷들이 완화하려는 병목의 정체.
  - [[08-02_AI_Accelerators|AI_가속기]] — 저비트 MAC가 깔리는 무대.
- 연구 레이더(Academia 루트 `_Apps/Career/진로/RESEARCH_RADAR.md` 모듈 A): **동향 2 "저정밀 FP4/마이크로스케일링(MXFP4·NVFP4)"** — 이 문서는 그 동향을 읽기 위한 배경 지식 전체다.

## 1차 자료
### 웹 1차 자료
- OCP Microscaling(MX) 스펙 v1.0: https://www.opencompute.org/documents/ocp-microscaling-formats-mx-v1-0-spec-final-pdf — E8M0 공유 스케일·블록 32·MXFP8/6/4 정의의 원전, 무료 공개.
- FP8 공동 제안 논문(NVIDIA·Arm·Intel): https://arxiv.org/abs/2209.05433 — E4M3/E5M2 배분·최대값·특수값 처리의 원전.
- IEEE 754-2019 — 부동소수점 원 표준(IEEE, 유료). FP32/FP16 정의의 뿌리.

### 로컬 수집본
경로는 이 문서(`Notes/Wiki/AI/`) 기준 상대경로.
- `../../../_Papers/pdfs/2022_Frantar_GPTQ.pdf` — LLM 4비트 사후 가중치 양자화(2차 정보 보정).
- `../../../_Papers/pdfs/2022_Xiao_SmoothQuant.pdf` — 활성값 outlier 난이도를 가중치로 이전하는 W8A8.
- `../../../_Papers/pdfs/2023_Lin_AWQ.pdf` — 활성값 인지 가중치 4비트 양자화(중요 가중치 보호).
- `../../../_Papers/pdfs/2024_Lin_QServe.pdf` — W4A8KV4 포맷 조합의 서빙 직결 설계.
- 텐서코어 세대별 포맷의 하드웨어 원전(같은 `_ChipStandards/_whitepapers/GPU/` 폴더):
  - `../../../_ChipStandards/_whitepapers/GPU/NVIDIA_Volta_V100_whitepaper.pdf` — FP16 텐서코어 1세대.
  - `../../../_ChipStandards/_whitepapers/GPU/NVIDIA_Turing_whitepaper.pdf` — INT8/INT4 정수 경로.
  - `../../../_ChipStandards/_whitepapers/GPU/NVIDIA_Ampere_A100_whitepaper.pdf` — TF32·BF16.
  - `../../../_ChipStandards/_whitepapers/GPU/NVIDIA_AdaLovelace_whitepaper.pdf` — 그래픽스 라인의 FP8.
  - `../../../_ChipStandards/_whitepapers/GPU/AMD_CDNA4_whitepaper.pdf` — FP4·FP6 합류의 근거 문서.
