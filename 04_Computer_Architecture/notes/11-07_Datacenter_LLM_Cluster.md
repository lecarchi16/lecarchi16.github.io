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
<svg viewBox="0 0 760 220" role="img" aria-label="체크포인트 간격이 너무 짧으면 저장 오버헤드가, 너무 길면 재작업 손실이 커져 중간 지점에서 낭비 비율이 최소가 되는 U자 곡선">
<path d="M60 190 V20" stroke="var(--sub)" stroke-width="1.2"/>
<path d="M60 190 H580" stroke="var(--sub)" stroke-width="1.2"/>
<text x="20" y="110" text-anchor="middle" font-size="9.5" fill="var(--sub)" transform="rotate(-90 20 110)">낭비 비율 W</text>
<text x="560" y="206" font-size="9.5" fill="var(--sub)" text-anchor="end">간격 τ →</text>
<path d="M60.0 55.0 L67.1 67.3 L74.3 77.5 L81.4 86.2 L88.6 93.6 L95.7 100.0 L102.9 105.6 L110.0 110.6 L117.1 115.0 L124.3 118.9 L131.4 122.5 L138.6 125.7 L145.7 128.6 L152.9 131.3 L160.0 133.8 L167.1 136.0 L174.3 138.1 L181.4 140.0 L188.6 141.8 L195.7 143.4 L202.9 145.0 L210.0 146.5 L217.1 147.8 L224.3 149.1 L231.4 150.3 L238.6 151.4 L245.7 152.5 L252.9 153.5 L260.0 154.5 L267.1 155.4 L274.3 156.2 L281.4 157.1 L288.6 157.9 L295.7 158.6 L302.9 159.3 L310.0 160.0 L317.1 160.7 L324.3 161.3 L331.4 161.9 L338.6 162.4 L345.7 163.0 L352.9 163.5 L360.0 164.0 L367.1 164.5 L374.3 165.0 L381.4 165.5 L388.6 165.9 L395.7 166.3 L402.9 166.7 L410.0 167.1 L417.1 167.5 L424.3 167.9 L431.4 168.2 L438.6 168.6 L445.7 168.9 L452.9 169.2 L460.0 169.5 L467.1 169.9 L474.3 170.1 L481.4 170.4 L488.6 170.7 L495.7 171.0 L502.9 171.2 L510.0 171.5 L517.1 171.8 L524.3 172.0 L531.4 172.2 L538.6 172.5 L545.7 172.7 L552.9 172.9 L560.0 173.1" stroke="var(--mem)" stroke-width="1.8" fill="none"/>
<path d="M60.0 175.0 L67.1 173.5 L74.3 172.0 L81.4 170.5 L88.6 169.0 L95.7 167.5 L102.9 166.0 L110.0 164.5 L117.1 163.0 L124.3 161.5 L131.4 160.0 L138.6 158.5 L145.7 157.0 L152.9 155.5 L160.0 154.0 L167.1 152.5 L174.3 151.0 L181.4 149.5 L188.6 148.0 L195.7 146.5 L202.9 145.0 L210.0 143.5 L217.1 142.0 L224.3 140.5 L231.4 139.0 L238.6 137.5 L245.7 136.0 L252.9 134.5 L260.0 133.0 L267.1 131.5 L274.3 130.0 L281.4 128.5 L288.6 127.0 L295.7 125.5 L302.9 124.0 L310.0 122.5 L317.1 121.0 L324.3 119.5 L331.4 118.0 L338.6 116.5 L345.7 115.0 L352.9 113.5 L360.0 112.0 L367.1 110.5 L374.3 109.0 L381.4 107.5 L388.6 106.0 L395.7 104.5 L402.9 103.0 L410.0 101.5 L417.1 100.0 L424.3 98.5 L431.4 97.0 L438.6 95.5 L445.7 94.0 L452.9 92.5 L460.0 91.0 L467.1 89.5 L474.3 88.0 L481.4 86.5 L488.6 85.0 L495.7 83.5 L502.9 82.0 L510.0 80.5 L517.1 79.0 L524.3 77.5 L531.4 76.0 L538.6 74.5 L545.7 73.0 L552.9 71.5 L560.0 70.0" stroke="var(--cmp)" stroke-width="1.8" fill="none"/>
<path d="M60.0 40.0 L67.1 50.8 L74.3 59.5 L81.4 66.7 L88.6 72.6 L95.7 77.5 L102.9 81.6 L110.0 85.1 L117.1 88.0 L124.3 90.4 L131.4 92.5 L138.6 94.2 L145.7 95.6 L152.9 96.8 L160.0 97.8 L167.1 98.5 L174.3 99.1 L181.4 99.5 L188.6 99.8 L195.7 99.9 L202.9 100.0 L210.0 100.0 L217.1 99.8 L224.3 99.6 L231.4 99.3 L238.6 98.9 L245.7 98.5 L252.9 98.0 L260.0 97.5 L267.1 96.9 L274.3 96.2 L281.4 95.6 L288.6 94.9 L295.7 94.1 L302.9 93.3 L310.0 92.5 L317.1 91.7 L324.3 90.8 L331.4 89.9 L338.6 88.9 L345.7 88.0 L352.9 87.0 L360.0 86.0 L367.1 85.0 L374.3 84.0 L381.4 83.0 L388.6 81.9 L395.7 80.8 L402.9 79.7 L410.0 78.6 L417.1 77.5 L424.3 76.4 L431.4 75.2 L438.6 74.1 L445.7 72.9 L452.9 71.7 L460.0 70.5 L467.1 69.4 L474.3 68.1 L481.4 66.9 L488.6 65.7 L495.7 64.5 L502.9 63.3 L510.0 62.0 L517.1 60.8 L524.3 59.5 L531.4 58.2 L538.6 57.0 L545.7 55.7 L552.9 54.4 L560.0 53.1" stroke="var(--accent)" stroke-width="2.4" fill="none"/>
<text x="572" y="57" font-size="9" fill="var(--accent)">합계 W</text>
<text x="572" y="74" font-size="8.5" fill="var(--cmp)">τ/2M 재작업 손실 (τ↑일수록 큼)</text>
<text x="572" y="177" font-size="8.5" fill="var(--mem)">C/τ 저장 오버헤드 (τ↓일수록 큼)</text>
<line x1="202.9" y1="100.0" x2="202.9" y2="190" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<circle cx="202.9" cy="100.0" r="5" fill="var(--accent)"/>
<text x="203" y="120" text-anchor="middle" font-size="9" fill="var(--accent)">최적점 τ* ≈ √(2CM)</text>
</svg>
<figcaption class="figcap">그림 — 간격을 줄이면 저장 오버헤드(회색)가 늘고, 늘리면 장애 시 재작업 손실(색)이 늘어 총 낭비(굵은 선)가 U자를 그린다. 최적 간격은 양쪽이 균형을 이루는 지점이다</figcaption>
</figure> 복구시간·queue 대기·예고된 중단·상관 장애를 추가하면 최적 주기가 달라진다.

## 계층화·비동기 저장·에너지

로컬 RAM/NVMe는 빠르지만 노드 손실에 취약하고, 다른 노드 복제·병렬 파일시스템·원격 저장은 다른 장애 범위를 견딘다. 비동기 checkpoint도 snapshot 생성·복사·대역폭 경쟁 비용이 있다. 저장 중 학습 상태가 바뀌면 일관된 snapshot을 보장해야 한다.

총 GPU 시간 대신 실제 학습 진전으로 이어진 goodput을 본다. 재실행·idle·checkpoint·통신이 차지한 에너지를 포함하고, [[09-07_GPU_Collectives_Symmetric_Memory]]의 collective 및 [[13-01_Power_Modeling]]과 연결한다. 전력 제한으로 step이 느려져도 joule/유효 token은 좋아질 수 있어 둘을 따로 측정한다.

## TODO(검증 필요)

- GPU 수만으로 MTBF를 추정하지 말고 해당 클러스터의 중단 원인·관측 기간·영향 job을 확보한다.
- shard checkpoint에 장애를 주입해 일관성·복구시간·유효 학습 진행을 확인한다.
