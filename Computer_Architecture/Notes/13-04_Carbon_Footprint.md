---
id: 13-04_Carbon_Footprint
title: 제조·운영 탄소
type: concept
domain: [power]
status: draft
related: ["13-01_Power_Modeling"]
source: ["15_Power_Thermal.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/15_Power_Thermal.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Lee_Architecture_Carbon_Tool.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Wang_Designing_Cloud_Servers.pdf"]
---

# 제조·운영 탄소

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 제조와 운영을 분리한다

embodied carbon은 원재료·wafer 제조·package·운송·폐기 등 선택한 수명주기 경계에서 생기는 배출이다. operational carbon은 사용 중 전력 등에 따른 배출이다. 전력 W나 에너지 kWh와 달리 탄소 배출은 kgCO2e 같은 단위로 표현한다. [Power 계보 3](/arch/papers/15_Power_Thermal).

$$C_{life}=C_{emb}+\int P_{facility}(t)\,CI(t)dt$$

$CI$는 전력의 탄소집약도다. IT 전력만 가진 경우 facility 에너지로 확장하는 PUE 등의 가정이 필요하다. 이미 facility 전력이라면 PUE를 다시 곱하지 않는다. grid의 평균 탄소집약도와 추가 수요에 대한 marginal 값도 같은 지표가 아니다.

## 아키텍처 선택의 영향

더 큰 die·더 많은 HBM·첨단 packaging은 제조 배출을 바꿀 수 있고, 더 좋은 효율·활용률은 운영 배출을 줄일 수 있다. 특정 공정의 수치를 다른 공정·수율·지역에 그대로 적용하지 않는다. chiplet도 yield·package·통신·재사용 조건을 함께 계산해야 한다.

[Architecture Carbon Tool v3](/arch/papers/doc/Reading_List_By_Domain#paper-242c6d34336b69e9)는 이러한 가정을 바꿔 설계를 탐색하는 모델링 도구다. 모델의 계산값을 제조사의 직접 측정값으로 표현하지 않는다. [[13-01_Power_Modeling]]의 전력 경계·오차가 운영 탄소에도 전파된다.

## 사용률·수명·교체의 손익

공유 서버의 제조 배출을 요청 하나에 배분하려면 수명·사용률·분담 기준을 정해야 한다. idle을 제외하거나 최대 사용률을 가정하면 실제 서비스 탄소를 과소평가할 수 있다. 정확도·지연·가용성이 같은 서비스량을 functional unit으로 삼는다. 예를 들어 “동일 품질의 백만 요청”처럼 분모를 명시한다.

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="새 장비의 추가 제조 배출이 초기에 손해로 시작해, 매년 운영 절감이 쌓이면서 6년째 기존 장비와 같아지는 손익분기 그래프">
<path d="M40 150 H660" stroke="var(--sub)" stroke-width="1.1"/>
<path d="M40 150 V20" stroke="var(--sub)" stroke-width="1.1"/>
<text x="20" y="85" text-anchor="middle" font-size="9" fill="var(--sub)" transform="rotate(-90 20 85)">누적 순배출 차이</text>
<line x1="40" y1="150" x2="660" y2="150" stroke="var(--line-2)"/>
<path d="M40 150 L40 70" stroke="var(--mem)" stroke-width="2"/>
<text x="55" y="75" font-size="8.5" fill="var(--mem)">제조 추가 600 kgCO2e(즉시 발생)</text>
<path d="M40 70 L660 130" stroke="var(--accent)" stroke-width="2.2" fill="none"/>
<text x="400" y="100" font-size="8.5" fill="var(--accent)">매년 100 kgCO2e씩 운영 절감</text>
<line x1="400" y1="110" x2="400" y2="150" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<circle cx="400" cy="110" r="5" fill="var(--fg)"/>
<text x="400" y="166" text-anchor="middle" font-size="9" fill="var(--fg)">6년째 손익분기(단순 가정)</text>
</svg>
<figcaption class="figcap">그림 — 새 장비는 제조 단계에서 바로 배출이 늘지만(회색 수직), 매년 운영 절감이 쌓이면서(대각선) 가정한 해에 기존 장비와 같아진다 — 그 전에 교체하면 총탄소는 오히려 늘어난다</figcaption>
</figure>

계산용 가정으로 추가 제조 배출 600 kgCO2e가 들고 운영에서 매년 100 kgCO2e를 절감한다면 단순 회수기간은 6년이다. 실제 비교에서는 기존 장치의 남은 수명·재사용·전력 지역/시간·성능 증가로 달라진 작업량을 포함한다. 새 장비의 낮은 W만으로 총탄소 감소를 단정하지 않는다. [저탄소 서버 연구 연결](/arch/papers/doc/Reading_List_By_Domain#paper-2252eb23a572a31e).

## 시간·지역 이동과 한계

지연에 여유가 있는 작업은 낮은 탄소집약도의 시간·지역으로 옮길 수 있지만 이동·복제·데이터 저장·SLO 비용이 생긴다. 총량과 요청당 배출을 함께 보고, 제조 수율·수명·PUE·사용률·CI의 민감도 범위를 제시한다.

## TODO(검증 필요)

- ACT3 입력의 공정·면적·수율·package·메모리·지역·수명 근거를 확인한다.
- 실제 서비스량 기준으로 제조/운영을 배분하고 주요 가정을 바꾼 범위를 계산한다.
