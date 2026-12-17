---
id: 기초_Roofline_모델
title: Roofline 모델 — 연산강도와 성능 상한
type: concept
domain: [fundamentals]
status: draft
related: ["기초_성능측정_Amdahl법칙"]
source: ["10_HPC.md 계보1", "Study/CS/Computer_Architecture/_Papers/maps/10_HPC.md", "Study/CS/Computer_Architecture/_Books/Computer Architecture - A Quantitative Approach/Roofline 성능모델 (CA 6판 발췌).pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2009_Williams_Roofline.pdf"]
---

# Roofline 모델 — 연산강도와 성능 상한

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 연산강도와 두 상한

Roofline은 정해진 workload·정밀도·메모리 계층에서 가능한 처리율의 상한을 그린다. 연산강도 $I$는 수행 연산 수를 **관찰하는 계층 경계를 실제로 통과한 바이트 수**로 나눈 값이다. 배열의 논리 크기만 세면 cache 재사용·write allocation·spill을 놓칠 수 있다. [Roofline 원전](/arch/papers/doc/Reading_List_By_Domain#paper-e81617801b88276c), [HPC 계보 1](/arch/papers/10_HPC).

$$I=\frac{F}{Q},\qquad P\le\min(P_{peak},B\times I)$$

$F$는 FLOP, $Q$는 byte, $B$는 byte/s다. FLOP/s와 byte/s의 접두 단위를 맞춘다. FMA를 2 FLOP으로 셀지, 정수 MAC을 1 또는 2 operations로 셀지도 명시한다. 서로 다른 정밀도의 peak를 섞지 않는다.

## 꺾이는 지점과 계산 예

로그–로그 축에서 $BI$는 기울기 1인 선, $P_{peak}$는 수평선이다. 교차점은 $I^*=P_{peak}/B$다. 계산용 가정으로 peak=10 TFLOP/s, 지속 대역폭=500 GB/s이면 ridge point는 20 FLOP/byte다.

- $I=2$이면 대역폭 상한이 1 TFLOP/s다. 연산 유닛만 늘려도 이 선은 올라가지 않는다.
- $I=40$이면 대역폭 상한은 20 TFLOP/s지만 연산 peak 때문에 상한은 10 TFLOP/s다.

<figure>
<svg viewBox="0 0 700 320" role="img" aria-label="로그-로그 축에서 대역폭 상한(기울기1 대각선)과 연산 peak(수평선)이 ridge point에서 만나는 Roofline 그래프, I=2와 I=40 두 예시 점 표시">
<defs><marker id="rf1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<path d="M60 280 V30" stroke="var(--sub)" stroke-width="1.2" marker-end="url(#rf1)"/>
<path d="M60 280 H660" stroke="var(--sub)" stroke-width="1.2" marker-end="url(#rf1)"/>
<text x="20" y="155" text-anchor="middle" font-size="10" fill="var(--sub)" transform="rotate(-90 20 155)">성능(log, FLOP/s)</text>
<text x="640" y="296" font-size="10" fill="var(--sub)" text-anchor="end">연산강도 I(log, FLOP/byte)</text>
<path d="M60 250 L310 70" stroke="var(--mem)" stroke-width="2"/>
<text x="140" y="150" font-size="9.5" fill="var(--mem)" transform="rotate(-37 140 150)">기울기 1 = 대역폭 B (메모리 바운드)</text>
<path d="M310 70 H620" stroke="var(--cmp)" stroke-width="2"/>
<text x="470" y="60" text-anchor="middle" font-size="9.5" fill="var(--cmp)">연산 peak (연산 바운드)</text>
<line x1="310" y1="70" x2="310" y2="280" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<circle cx="310" cy="70" r="4" fill="var(--fg)"/>
<text x="318" y="68" font-size="8.5" fill="var(--fg)">ridge point I* = Ppeak/B (예: 20 FLOP/byte)</text>
<circle cx="140" cy="210" r="5" fill="var(--accent)"/>
<text x="150" y="208" font-size="9" fill="var(--accent)">I=2 → 대역폭 벽에 막힘(1 TFLOP/s)</text>
<path d="M140 210 V250" stroke="var(--accent)" stroke-width="1" stroke-dasharray="2 2"/>
<circle cx="470" cy="70" r="5" fill="var(--accent)"/>
<text x="480" y="90" font-size="9" fill="var(--accent)">I=40 → 연산 peak에 막힘(10 TFLOP/s,</text>
<text x="480" y="102" font-size="9" fill="var(--accent)">대역폭 상한 20은 넘지 못함)</text>
</svg>
<figcaption class="figcap">그림 — 대각선(대역폭 B)과 수평선(연산 peak)이 ridge point에서 만난다. ridge point 왼쪽(I 작음)은 대역폭이, 오른쪽(I 큼)은 연산 유닛 수가 상한을 정한다</figcaption>
</figure>

이는 측정 성능 예측의 보장이 아니다. 메모리 지연·낮은 동시성·분기·동기화·불균형으로 실제 점은 상한 아래에 놓일 수 있다. *CA 6판 발췌, Fig.4.33 등*

## 상한에 다가가는 방법

blocking·fusion·재사용으로 DRAM traffic을 줄이면 같은 연산을 오른쪽으로 이동시킬 수 있다. SIMD·병렬화·명령 조합 개선은 도달 가능한 연산 천장을 높이는 데 도움을 준다. fusion이 register spill을 늘리거나 occupancy를 낮추면 오히려 손해일 수 있다.

cache별 hierarchical Roofline은 L1·L2·DRAM의 $Q$와 $B$를 각각 맞춰 그린다. DRAM 기준 연산강도에 L1 대역폭을 곱하는 식은 의미가 없다. bandwidth도 이론 pin bandwidth와 STREAM 같은 지속 실측값을 구분한다.

## 논문을 읽을 때의 질문

논문이 memory-bound라 할 때 어떤 계층·입력·batch·정밀도인지 확인한다. LLM prefill/decode도 batch와 KV 길이에 따라 연산강도가 달라진다. 희소 연산은 유효 FLOP과 실제 수행 FLOP을 구분한다. Roofline은 [[기초_성능측정_Amdahl법칙]]의 전체 실행시간·비연산 비용 분석을 대신하지 않는다.

## TODO(검증 필요)

- 실제 기기에서 지속 대역폭·정밀도별 연산 처리율을 측정하고 kernel의 traffic을 같은 계층에서 수집한다.
- 해당 점이 상한 아래인 원인은 counter·동시성 실험으로 확인한다.
