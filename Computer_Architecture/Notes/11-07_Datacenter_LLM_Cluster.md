---
id: 11-07_Datacenter_LLM_Cluster
title: 데이터센터 — LLM 클러스터·신뢰성·에너지
type: concept
domain: [systems]
status: draft
related: ["11-05_Datacenter_Architecture", "10-05_LLM_Serving", "09-07_GPU_Collectives_Symmetric_Memory", "13-01_Power_Modeling"]
source: ["06_Datacenter.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/06_Datacenter.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Kokolis_Revisiting_Reliability_Large-Scale.pdf"]
---

# 데이터센터 — LLM 클러스터·신뢰성·에너지

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 동기 학습의 구조적 민감성

대규모 학습은 data/tensor/pipeline/expert parallelism을 결합한다. 각 방식은 gradient·activation·parameter·expert token 등 다른 통신을 만든다. 동기 구간의 가장 느린 rank와 communicator 장애가 전체 step을 지연시킬 수 있다. [[10-05_LLM_Serving]]은 요청별 TTFT·token 지연이 중심이고, 이 노트는 학습 진행·복구·유효 처리량이 중심이다. [Datacenter 계보 3](/arch/papers/06_Datacenter).

## 장치 고장과 job 중단

GPU·NIC·switch·storage·host·driver·software·운영 중단을 나눈다. 장치 오류가 항상 job 종료가 되지는 않고, job 종료가 항상 hardware failure 때문도 아니다. [대규모 ML 클러스터 신뢰성 연구](/arch/papers/doc/Reading_List_By_Domain#paper-065ead6163c76e39)는 job 크기·workload 혼합까지 포함해 이 차이를 살핀다.

독립·일정 고장률 $\lambda$인 $N$개 장치 중 하나만 고장나도 중단되는 단순 모델이면 job MTBF는 $1/(N\lambda)$다. 실제로는 공유 전원·network·firmware의 상관 장애와 장애 허용 범위가 있어 이 식으로 특정 수만 GPU 클러스터의 고장 간격을 단정할 수 없다.

## 체크포인트의 상태와 주기

복구 가능한 checkpoint에는 weight 외에 optimizer state·학습 step·scheduler·RNG·data 순서·병렬 shard의 일관성이 필요할 수 있다. 저장 성공과 실제 복구 성공을 구분한다. 재시작 뒤 중복/누락된 학습 데이터가 없는지도 확인한다.

단순 모델에서 checkpoint 비용 $C$, 간격 $\tau$, 평균 중단 간격 $M$이면 낭비 비율은 대략

$$W\approx C/\tau+\tau/(2M)$$

이다. 미분하면 $\tau\approx\sqrt{2CM}$를 얻지만 독립 고장·작은 비용·일정한 저장시간 등의 근사다.

<figure>
<svg viewBox="0 0 700 220" role="img" aria-label="체크포인트 간격이 너무 짧으면 저장 오버헤드가, 너무 길면 재작업 손실이 커져 중간 지점에서 낭비 비율이 최소가 되는 U자 곡선">
<path d="M60 190 V30" stroke="var(--sub)" stroke-width="1.2"/>
<path d="M60 190 H640" stroke="var(--sub)" stroke-width="1.2"/>
<text x="20" y="110" text-anchor="middle" font-size="9.5" fill="var(--sub)" transform="rotate(-90 20 110)">낭비 비율 W</text>
<text x="600" y="206" font-size="9.5" fill="var(--sub)">간격 τ →</text>
<path d="M80 45 C 150 90 200 150 280 180" stroke="var(--mem)" stroke-width="1.8" fill="none"/>
<text x="130" y="80" font-size="8.5" fill="var(--mem)">C/τ (저장 오버헤드, τ↓일수록 큼)</text>
<path d="M280 180 C 400 150 500 90 600 50" stroke="var(--cmp)" stroke-width="1.8" fill="none"/>
<text x="500" y="90" font-size="8.5" fill="var(--cmp)">τ/2M (재작업 손실, τ↑일수록 큼)</text>
<path d="M80 100 C 150 60 220 50 280 65 C 400 85 500 110 600 150" stroke="var(--accent)" stroke-width="2.4" fill="none"/>
<circle cx="280" cy="68" r="5" fill="var(--accent)"/>
<text x="290" y="60" font-size="9" fill="var(--accent)">최적점 τ*≈√(2CM)</text>
</svg>
<figcaption class="figcap">그림 — 간격을 줄이면 저장 오버헤드(회색)가 늘고, 늘리면 장애 시 재작업 손실(색)이 늘어 총 낭비(굵은 선)가 U자를 그린다. 최적 간격은 양쪽이 균형을 이루는 지점이다</figcaption>
</figure> 복구시간·queue 대기·예고된 중단·상관 장애를 추가하면 최적 주기가 달라진다.

## 계층화·비동기 저장·에너지

로컬 RAM/NVMe는 빠르지만 노드 손실에 취약하고, 다른 노드 복제·병렬 파일시스템·원격 저장은 다른 장애 범위를 견딘다. 비동기 checkpoint도 snapshot 생성·복사·대역폭 경쟁 비용이 있다. 저장 중 학습 상태가 바뀌면 일관된 snapshot을 보장해야 한다.

총 GPU 시간 대신 실제 학습 진전으로 이어진 goodput을 본다. 재실행·idle·checkpoint·통신이 차지한 에너지를 포함하고, [[09-07_GPU_Collectives_Symmetric_Memory]]의 collective 및 [[13-01_Power_Modeling]]과 연결한다. 전력 제한으로 step이 느려져도 joule/유효 token은 좋아질 수 있어 둘을 따로 측정한다.

## TODO(검증 필요)

- GPU 수만으로 MTBF를 추정하지 말고 해당 클러스터의 중단 원인·관측 기간·영향 job을 확보한다.
- shard checkpoint에 장애를 주입해 일관성·복구시간·유효 학습 진행을 확인한다.
