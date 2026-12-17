---
id: 12_신흥_Ising_Annealing
title: 신흥 컴퓨팅 — Ising · Annealing
type: concept
domain: [emerging]
status: draft
related: ["12_신흥_비폰노이만", "12_신흥_양자_AI설계공진화"]
source: ["12_Emerging.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/12_Emerging.md", "https://arxiv.org/abs/2608.26100", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Liu_Integrated_Hardware_Annealing.pdf"]
---

# 신흥 컴퓨팅 — Ising · Annealing

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 조합 문제를 에너지로 바꾼다

Ising 변수 $s_i\in\{-1,+1\}$에 대해 여기서는

$$E(s)=-\sum_{i<j}J_{ij}s_is_j-\sum_i h_is_i$$

를 최소화하는 부호 관례를 쓴다. $J$는 pair coupling, $h$는 local field다. 문헌마다 앞의 부호가 달라 값을 옮길 때 주의한다. QUBO의 $x_i\in\{0,1\}$는 $x_i=(s_i+1)/2$로 바꿀 수 있으며 선형항·상수항이 함께 생긴다. [Emerging 계보 3](/arch/papers/12_Emerging).

예를 들어 두 spin에 $J=-1$, $h=0$이면 $E=s_1s_2$여서 서로 반대일 때 에너지가 최소다. Max-Cut·scheduling 등의 제약은 목적함수와 penalty로 표현할 수 있지만 penalty가 작으면 제약 위반 해가, 너무 크면 필요한 coupling 정밀도 문제가 생길 수 있다.

## annealing과 국소 최소

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="울퉁불퉁한 에너지 지형에서 annealing이 초반엔 노이즈로 국소최소를 넘나들다 점차 가장 낮은 전역최소에 정착하는 과정">
<path d="M20 140 C 80 60 120 150 180 100 C 230 60 270 140 320 50 C 370 20 420 130 470 90 C 520 60 570 140 620 110 C 650 95 670 100 680 95" stroke="var(--line-2)" stroke-width="1.6" fill="none"/>
<text x="70" y="95" font-size="8.5" fill="var(--sub)">국소 최소(local minimum)</text>
<circle cx="139" cy="116" r="5" fill="var(--mem)"/>
<circle cx="447" cy="99" r="5" fill="var(--mem)"/>
<circle cx="595" cy="117" r="6" fill="var(--accent)"/>
<text x="595" y="103" text-anchor="middle" font-size="9" fill="var(--accent)">전역 최소(목표)</text>
<path d="M139 116 C 175 75 230 65 263 95" stroke="var(--cmp)" stroke-width="1.6" fill="none" stroke-dasharray="4 3"/>
<text x="200" y="150" text-anchor="middle" font-size="8.5" fill="var(--cmp)">초기엔 noise가 커서 국소최소를 넘어다님</text>
<text x="500" y="150" text-anchor="middle" font-size="8.5" fill="var(--sub)">noise가 줄면 더 못 빠져나오고 정착 — schedule이 느리면 더 좋은 상태를 찾을 기회가 늘지만 시간이 든다</text>
</svg>
<figcaption class="figcap">그림 — 에너지 지형의 울퉁불퉁한 국소 최소(회색 점) 중 annealing은 noise/temperature를 줄여가며 더 낮은 상태로 이동을 시도한다. 전역 최소(색 점)에 반드시 도달한다는 보장은 없다</figcaption>
</figure>

annealing은 초기 탐색을 넓게 하고 점차 noise·temperature·구동 조건을 바꿔 좋은 상태를 찾는 접근이다. 에너지가 내려간다고 항상 전역 최솟값을 얻는 것은 아니다. 문제 mapping·연결 구조·update 규칙·noise schedule·초기 상태가 성공 확률을 바꾼다.

고전 방식에는 digital simulated annealing, stochastic spin/p-bit, oscillator·아날로그 방식 등이 있다. 모두 양자 효과가 필요한 것은 아니다. [Langevin 기반 hardware annealing](/arch/papers/doc/Reading_List_By_Domain#paper-5367520c099cfcde)은 잡음에 의한 확률적 탐색을 회로에 연결한 사례다. 해당 원전의 chip-level simulation을 제작 칩 실측으로 쓰지 않는다. [저자 공개 초록](https://arxiv.org/abs/2608.26100).

## 양자 annealing과의 차이

양자 annealing은 driver Hamiltonian에서 목표 Hamiltonian으로 변화시키며 양자 동역학을 활용한다. 실제 유한 온도·잡음·제한된 연결과 읽기 비용이 존재한다. 고전 annealing·광학 Ising machine과 같은 에너지 문제를 풀더라도 물리 원리와 보장 범위가 다르다. [[12_신흥_양자_AI설계공진화]]의 gate-based quantum computing과도 구분한다.

## 성능은 목표 품질까지의 시간

한 번의 성공 확률 $p$, 목표 누적 성공 확률 $q$라면 독립 반복 가정에서 필요한 횟수는

$$r=\left\lceil\frac{\ln(1-q)}{\ln(1-p)}\right\rceil$$

이다. time-to-solution에는 반복 실행 외에 mapping·embedding·programming·읽기·검증의 포함 범위를 명시한다. coupling graph가 제한되면 logical 변수를 여러 physical spin으로 표현하는 embedding 비용이 커질 수 있다. spin 수나 한 번의 낮은 에너지만으로 최신 고전 solver보다 빠르다고 결론 내리지 않는다.

## TODO(검증 필요)

- 작은 QUBO를 Ising으로 변환해 전수 탐색과 비교하고 penalty·부호·상수항을 확인한다.
- 동일 instance·목표 품질·성공 확률에서 고전 baseline과 종단간 시간을 비교한다.
