---
id: 07-03_GPU_Multitenancy
title: GPU 멀티테넌시
type: concept
domain: [processor]
status: draft
related: ["07-01_GPU_Architecture", "08-04_Accelerator_Multitenancy", "12-03_GPU_Security"]
source: ["02_GPU.md 계보4", "Study/CS/Computer_Architecture/_Papers/maps/02_GPU.md", "https://docs.nvidia.com/datacenter/tesla/mig-user-guide/latest/introduction.html", "Study/CS/Computer_Architecture/_Papers/pdfs/2016_Wang_Simultaneous_Multikernel_GPU.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Strati_Orion.pdf"]
---

# GPU 멀티테넌시

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 공유할 자원이 여러 종류다

한 GPU를 여러 작업에 나누면 남는 연산 자원을 활용할 수 있다. 그러나 SM·register file·shared memory·L2·메모리 대역폭·copy engine·전력 예산은 서로 다른 자원이다. SM 개수만 나눠도 지연·보안·장애 격리가 모두 보장되는 것은 아니다. [[07-01_GPU_Architecture]], [GPU 계보 4](/arch/papers/02_GPU).

## 시간 분할·공간 분할·동시 공유

<figure>
<svg viewBox="0 0 760 190" role="img" aria-label="시간 분할(번갈아 전체 사용)과 공간 분할(SM을 나눠 동시 사용)의 GPU 자원 점유 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">시간 분할 — 전체 GPU를 번갈아</text>
<rect x="20" y="28" width="340" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="90" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">작업 A (전체 SM)</text>
<rect x="20" y="76" width="340" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="90" y="100" text-anchor="middle" font-size="9.5" fill="var(--fg)">작업 B (전체 SM)</text>
<text x="190" y="135" text-anchor="middle" font-size="8.5" fill="var(--sub)">context 전환마다 선점·상태 저장 비용</text>
<text x="420" y="18" font-size="11" font-weight="700" fill="var(--fg)">공간 분할(MIG) — SM을 나눠 동시에</text>
<rect x="420" y="28" width="160" height="88" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="500" y="76" text-anchor="middle" font-size="9.5" fill="var(--fg)">작업 A</text>
<text x="500" y="92" text-anchor="middle" font-size="8" fill="var(--sub)">(GPU Instance 1)</text>
<rect x="590" y="28" width="160" height="88" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="670" y="76" text-anchor="middle" font-size="9.5" fill="var(--fg)">작업 B</text>
<text x="670" y="92" text-anchor="middle" font-size="8" fill="var(--sub)">(GPU Instance 2)</text>
<text x="585" y="135" text-anchor="middle" font-size="8.5" fill="var(--sub)">동시 실행되지만 각 partition 용량은 줄어듦</text>
</svg>
<figcaption class="figcap">그림 — 시간 분할은 전체 자원을 번갈아 쓰고(선점 비용), 공간 분할은 자원을 나눠 동시에 쓴다(partition 용량 제한). 둘 다 지연·격리를 완전히 보장하지는 않는다</figcaption>
</figure>

시간 분할은 번갈아 실행하며 context 전환·선점 지연이 생긴다. 공간 분할은 SM 등의 일부를 작업별로 배정하지만 작은 partition의 용량 제한과 빈 자원 문제가 있다. 같은 SM 안에서 block/warp를 섞으면 미사용 자원을 채울 수 있으나 register·cache·메모리 경쟁이 복잡해진다.

[Simultaneous Multikernel GPU](/arch/papers/doc/Reading_List_By_Domain#paper-f82154b70ff33d4f)는 서로 다른 kernel의 자원 특성을 활용하는 세밀한 동시 공유와 할당 정책을 제안한다. 논문의 제안 구조를 모든 상용 GPU의 기본 동작으로 읽지 않는다. 예를 들어 연산 위주와 메모리 위주 작업이 보완될 수도 있지만 둘 다 HBM을 포화시키면 경쟁이 커진다.

## MIG와 소프트웨어 공유

NVIDIA MIG는 지원 GPU에서 GPU Instance 단위로 SM과 L2·메모리 controller·DRAM 경로 등의 일부를 분할한다. 인스턴스별 자원과 장애 격리를 제공하는 하드웨어 기능이다. 지원 profile·엔진·재구성·P2P 조건은 세대와 드라이버에 따라 확인한다. GPU Instance 내부 Compute Instance는 같은 수준의 모든 메모리 자원을 다시 독립 분할하는 개념이 아니다. [MIG 공식 안내](https://docs.nvidia.com/datacenter/tesla/mig-user-guide/latest/introduction.html).

MPS는 여러 CUDA process가 효율적으로 동시 실행하도록 돕는 실행 서비스이며, MIG와 같은 방식의 물리 메모리 대역폭 분할을 의미하지 않는다. stream priority도 곧 실행 중인 임의 kernel을 즉시 선점하거나 deadline을 보장한다는 뜻은 아니다.

## QoS를 평가하는 방법

단독 실행시간 $T_i^{solo}$와 공유 실행시간 $T_i^{shared}$의 비로 slowdown을 보고, throughput·fairness·p95/p99 latency·SLO 위반율을 함께 기록한다. 평균 처리량 향상이 지연 민감 작업의 악화를 숨길 수 있다. [Orion](/arch/papers/doc/Reading_List_By_Domain#paper-369ac22147b5fd30)은 간섭을 고려한 공유의 시스템 계층 사례다.

[[08-04_Accelerator_Multitenancy]]는 NPU array 분할·데이터 공급 문제를, [[12-03_GPU_Security]]은 격리와 위협 모델을 추가한다.

## TODO(검증 필요)

- 목표 GPU의 MIG/MPS 지원·profile·메모리 격리 범위를 해당 버전 문서로 확인한다.
- 단독/공유 kernel 조합에서 throughput과 tail latency를 실측한다. 이 노트에는 실측 수치를 넣지 않았다.
