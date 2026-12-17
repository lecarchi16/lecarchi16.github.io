---
id: 15_전력한계_DVFS_열제어
title: 전력 한계 · DVFS · 열 제어
type: concept
domain: [power]
status: draft
related: ["15_전력모델_측정", "기초_성능측정_Amdahl법칙"]
source: ["15_Power_Thermal.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/15_Power_Thermal.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2011_Esmaeilzadeh_Dark_Silicon_End.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2023_Bharadwaj_Predict_Dont_React.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Stojkovic_TAPAS.pdf"]
---

# 전력 한계 · DVFS · 열 제어

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## power wall과 dark silicon

전압을 과거처럼 낮추지 못하는 상태에서 주파수·병렬 자원을 계속 늘리면 전력 밀도·전류·열 한계가 먼저 온다. 모든 transistor를 동시에 최대 속도로 사용할 수 없는 상황을 dark silicon 관점에서 본다. 면적이 늘어난 만큼 성능이 선형 증가하지 않는 이유다. [Power 계보 2](/arch/papers/15_Power_Thermal), [Dark Silicon 원전](/arch/papers/doc/Reading_List_By_Domain#paper-63068d8e6200dc17).

[[기초_성능측정_Amdahl법칙]]의 직렬 비율 외에 memory bandwidth·전력 예산이 병렬 성능을 제한한다. CPU·GPU·특화 유닛을 서로 다른 시점에 사용하는 이종 구성도 가능한 선택이다.

## DVFS의 작동과 손익

DVFS는 허용 동작점 안에서 전압·주파수를 바꾼다. 높은 주파수에는 타이밍을 만족하는 전압이 필요하며 두 값이 임의로 독립적이지 않다. 전압/주파수 전환의 순서·안정화·지연은 구현 계약이다. 목표에 따라 controller가 utilization·stall·온도·전력 등을 보고 동작점을 고른다.

$P_{dyn}\propto V^2f$에서 f만 낮추면 순간 전력은 줄어도 실행시간이 늘어 dynamic energy가 크게 줄지 않을 수 있다. V도 낮추면 연산당 에너지를 줄일 여지가 있다. 반면 시간이 늘면 누설·주변장치 에너지가 증가할 수 있다. memory-bound 구간은 core clock을 낮춰도 성능 손실이 작을 수 있지만 검증 없이 일반화하지 않는다.

[Predict; Don’t React](/arch/papers/doc/Reading_List_By_Domain#paper-2339cf804358e0a1)는 짧은 구간의 GPU DVFS 제어, [TAPAS](/arch/papers/doc/Reading_List_By_Domain#paper-eb6439c0b2a9eac2)는 LLM 배치·요청·서버 수준의 열/전력 제어로 연결된다. 제어 시간축과 조작 변수가 다르다.

## 열과 throttling

단순 thermal RC 모델은

$$C_{th}\frac{dT}{dt}=P-\frac{T-T_{amb}}{R_{th}}$$

로 쓸 수 있다. 실제 chip에는 공간적 hotspot·여러 thermal time constant가 있다. 같은 평균 전력도 배치·냉각·직전 부하에 따라 온도가 다르다.

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="일정 전력을 가하면 온도가 한계에 점근하다가, 온도 한계에 닿으면 throttling으로 전력을 깎아 그 이상 못 올라가게 막는 과정">
<path d="M40 150 H660" stroke="var(--sub)" stroke-width="1.1"/>
<path d="M40 150 V20" stroke="var(--sub)" stroke-width="1.1"/>
<text x="20" y="85" text-anchor="middle" font-size="9" fill="var(--sub)" transform="rotate(-90 20 85)">온도</text>
<text x="620" y="166" font-size="9" fill="var(--sub)">시간 →</text>
<line x1="40" y1="50" x2="660" y2="50" stroke="var(--cmp)" stroke-width="1.3" stroke-dasharray="4 3"/>
<text x="600" y="44" font-size="8.5" fill="var(--cmp)">온도 한계</text>
<path d="M40 150 C 150 140 250 90 340 55" stroke="var(--mem)" stroke-width="2" fill="none"/>
<path d="M340 55 C 420 50 500 50 660 50" stroke="var(--accent)" stroke-width="2" fill="none"/>
<text x="150" y="110" font-size="8.5" fill="var(--mem)">전력 그대로 → 온도 상승(RC 점근)</text>
<text x="500" y="26" font-size="8.5" fill="var(--accent)">한계 도달 → throttling으로 전력·클럭 깎아 유지</text>
<line x1="340" y1="55" x2="340" y2="150" stroke="var(--line-2)" stroke-dasharray="2 3"/>
</svg>
<figcaption class="figcap">그림 — 전력을 그대로 유지하면 온도가 RC 모델대로 한계에 점근하고, 한계에 닿는 순간부터 throttling이 전력/클럭을 깎아 그 이상 못 오르게 막는다 — boost 성능과 지속 성능이 다른 이유</figcaption>
</figure>

thermal throttling은 온도 한계에 대응해 주파수·작업률 등을 제한하는 동작이다. 전력·전류 한계 때문에 clock이 내려가는 경우와 구별한다. 짧은 benchmark의 boost 성능과 장시간 유지 성능이 다를 수 있어 clock·온도·power cap·throttle 이유를 함께 기록한다.

## TODO(검증 필요)

- 실제 기기에서 전압/주파수 지원·전환 지연·sensor·throttle 이유를 확인한다.
- compute/memory-bound 구간별 지속 성능·총에너지·SLO를 동일 열 초기조건에서 비교한다.
