---
id: 13-01_Power_Modeling
title: 전력 모델 · 측정
type: concept
domain: [power]
status: draft
related: ["13-02_Power_DVFS_Thermal", "13-03_Edge_Sensor_Energy"]
source: ["15_Power_Thermal.md 계보1", "Study/CS/Computer_Architecture/_Papers/maps/15_Power_Thermal.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2009_Li_McPAT.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2023_Yang_Part-time_Power_Measurements.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Tschand_MLPerf_Power.pdf"]
---

# 전력 모델 · 측정

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 전력·에너지의 단위

전력은 W=J/s, 에너지는 J다. 같은 작업이라도 빠르게 끝내면 높은 평균 전력이 더 낮은 에너지로 이어질 수 있다. 평균 전력 $\overline P$와 구간 $T$에서 $E=\overline PT$, 시간에 따라 달라지면 $E=\int P(t)dt$다. [Power 계보 1](/arch/papers/15_Power_Thermal).

동적 switching 전력의 대표 근사는 $P_{dyn}\approx\alpha C_{eff}V^2f$다. $\alpha$는 선택한 정의에 따른 유효 switching activity이며, 0→1 전환 비율인지 모든 전환 비율인지에 따라 계수 관례가 달라진다. 누설 전력은 대략 $VI_{leak}$이며 공정·온도·상태에 의존한다. clock tree·short-circuit·memory·I/O·전원 변환 손실 등도 관측 경계에 따라 포함한다.

## 아키텍처 모델·회로 추정·실측

[McPAT](/arch/papers/doc/Reading_List_By_Domain#paper-78f40dd4f137d0dc)은 구조 파라미터·activity·기술 가정을 전력·면적·timing 모델로 연결한다. simulator의 IPC 하나를 넣으면 모든 회로 활동이 정확히 정해지는 도구는 아니다. cache 접근 수·연산·clock/power 상태 등의 입력 매핑이 필요하다. CACTI는 cache/memory array의 조직·기술에 따른 비용 추정에 쓰이는 연결 도구다.

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="아키텍처 레벨 추정(McPAT)·RTL/게이트 레벨 추정·실제 실측 세 증거 층이 신뢰도와 획득 비용에서 어떻게 다른지">
<rect x="20" y="30" width="200" height="50" fill="var(--mem)" fill-opacity="0.2" stroke="var(--mem)"/>
<text x="120" y="50" text-anchor="middle" font-size="9.5" fill="var(--fg)">아키텍처 모델</text>
<text x="120" y="66" text-anchor="middle" font-size="8" fill="var(--sub)">McPAT/CACTI — 빠름, 거침</text>
<rect x="250" y="30" width="200" height="50" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/>
<text x="350" y="50" text-anchor="middle" font-size="9.5" fill="var(--fg)">RTL/게이트 레벨</text>
<text x="350" y="66" text-anchor="middle" font-size="8" fill="var(--sub)">switching trace+cell library</text>
<rect x="480" y="30" width="200" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="580" y="50" text-anchor="middle" font-size="9.5" fill="var(--fg)">실제 칩 실측</text>
<text x="580" y="66" text-anchor="middle" font-size="8" fill="var(--sub)">sensor 응답지연·필터 한계 있음</text>
<path d="M120 110 L350 110 L580 110" stroke="var(--sub)" stroke-width="1.2"/>
<text x="120" y="130" text-anchor="middle" font-size="8.5" fill="var(--sub)">느슨한 가정</text>
<text x="580" y="130" text-anchor="middle" font-size="8.5" fill="var(--sub)">강한 증거</text>
<text x="350" y="150" text-anchor="middle" font-size="9" fill="var(--sub)">세 층은 서로 다른 증거다 — 한 층의 결과를 다른 층의 "측정값"으로 부르면 안 된다</text>
</svg>
<figcaption class="figcap">그림 — 아키텍처 모델(빠르지만 거친 가정)·RTL/게이트 추정(조건에 민감)·실측(강하지만 sensor 한계)은 신뢰도가 다른 별개의 증거다</figcaption>
</figure>

RTL/gate-level 전력 추정은 switching trace·cell library·전압·corner 등의 조건에 의존한다. 상위 모델·합성 결과·제작 chip 측정은 각각 다른 증거다. vault의 `_Bench/power_models` 디렉터리는 존재하지만 이 노트 작성 중 도구 실행·보정은 하지 않았다. 노트와 실험 빌드의 home은 분리한다.

## 측정 범위와 sensor 한계

chip/package·board DC·wall AC 중 어디를 재는지 정한다. GPU 내장 sensor는 sampling·필터·응답 지연·갱신 간격 때문에 짧은 kernel의 변화를 그대로 보여주지 않을 수 있다. 측정 API 호출 빈도와 실제 sensor 갱신률도 다르다. [GPU 내장 sensor 연구](/arch/papers/doc/Reading_List_By_Domain#paper-dd1daaaac4642e11).

반복 kernel로 측정 창을 늘릴 때 warm-up·clock·온도·idle 상태를 고정한다. 비동기 GPU 실행은 완료 시점과 측정 창을 맞춘다. 표본 사이 에너지는 적절한 시간 간격으로 적분하며 시작/종료 경계의 누락을 확인한다.

## 비교 지표

joule/task·joule/token·성능/W를 같은 품질·지연 조건에서 비교한다. 전체 에너지와 idle을 뺀 증가 에너지를 둘 다 정의하고, 한쪽만 유리하게 선택하지 않는다. [MLPerf Power](/arch/papers/doc/Reading_List_By_Domain#paper-e4aba3c29e51c450)는 시스템 측정 절차의 연결점이다. [[13-02_Power_DVFS_Thermal]]와 [[13-03_Edge_Sensor_Energy]]에서 이 기준을 사용한다.

## TODO(검증 필요)

- McPAT/CACTI의 실제 버전·입력 필드·공정 가정을 확인하고 가능한 실측점으로 오차를 보정한다.
- sensor의 시간 응답·반복 변동·측정 경계에 따른 에너지 차이를 확인한다.
