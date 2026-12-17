---
id: 10_HPC_GPU_collective_대칭메모리
title: HPC — GPU collective·대칭 메모리
type: concept
domain: [hpc]
status: draft
related: ["02_GPU_아키텍처", "05_스케일업_패브릭"]
source: ["10_HPC.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/10_HPC.md", "https://docs.nvidia.com/nvshmem/archives/nvshmem-101/api/docs/gen/overview.html", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Hu_Demystifying_NCCL.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Ma_Demystifying_NVSHMEM.pdf"]
---

# HPC — GPU collective·대칭 메모리

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## collective가 만드는 통신

all-reduce는 여러 rank의 배열을 연산으로 합쳐 결과를 모든 rank에 돌려준다. data-parallel 학습의 gradient 동기화가 대표적이다. reduce-scatter는 결과 shard를 나누고 all-gather는 각 shard를 모두 모은다. tensor/expert parallelism은 다른 collective·point-to-point 패턴을 만들 수 있다. [HPC 계보 2](/arch/papers/10_HPC).

## ring과 tree의 비용

ring all-reduce는 보통 reduce-scatter+all-gather로 설명한다. $n$개 rank, rank별 전체 메시지 $m$ byte, 단계 고정비 $\alpha$, byte당 전송시간 $\beta$의 단순 모델에서

$$T\approx2(n-1)\alpha+2\frac{n-1}{n}m\beta$$

<figure>
<svg viewBox="0 0 560 260" role="img" aria-label="4개 rank가 링으로 연결돼 각자 옆 rank에만 데이터를 보내는 ring all-reduce의 통신 패턴">
<defs><marker id="rg1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--accent)"/></marker></defs>
<circle cx="280" cy="60" r="38" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="280" y="65" text-anchor="middle" font-size="11" fill="var(--fg)">rank0</text>
<circle cx="460" cy="130" r="38" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="460" y="135" text-anchor="middle" font-size="11" fill="var(--fg)">rank1</text>
<circle cx="280" cy="200" r="38" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="280" y="205" text-anchor="middle" font-size="11" fill="var(--fg)">rank2</text>
<circle cx="100" cy="130" r="38" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="100" y="135" text-anchor="middle" font-size="11" fill="var(--fg)">rank3</text>
<path d="M312 85 C 370 95 420 105 435 100" stroke="var(--accent)" stroke-width="1.6" fill="none" marker-end="url(#rg1)"/>
<path d="M448 165 C 400 190 330 205 310 198" stroke="var(--accent)" stroke-width="1.6" fill="none" marker-end="url(#rg1)"/>
<path d="M258 232 C 200 220 140 180 125 165" stroke="var(--accent)" stroke-width="1.6" fill="none" marker-end="url(#rg1)"/>
<path d="M112 100 C 150 80 220 60 248 55" stroke="var(--accent)" stroke-width="1.6" fill="none" marker-end="url(#rg1)"/>
<text x="280" y="245" text-anchor="middle" font-size="9.5" fill="var(--sub)">각 rank는 옆 rank에만 보낸다 — n단계로 reduce-scatter 뒤 n단계로 all-gather</text>
</svg>
<figcaption class="figcap">그림 — ring all-reduce는 전원이 전원에게 직접 보내지 않고, 옆 rank에만 넘겨 2(n-1) 단계로 완성한다. 큰 메시지의 대역폭 활용에 유리하다</figcaption>
</figure>

이다. local reduction·혼잡·overlap은 제외했다. ring은 큰 메시지의 bandwidth 활용에 유리할 수 있고, tree는 단계 수를 줄여 작은 메시지 latency에 유리할 수 있다. 실제 라이브러리는 topology·메시지 크기·protocol·channel에 따라 달리 선택한다. [NCCL 분석 진입점](/arch/papers/doc/Reading_List_By_Domain#paper-f60ef027636cddcb).

예를 들어 $n=4$, $m=12$ MiB이면 단순 ring 모델의 rank당 전송량은 18 MiB다. 이를 네트워크 전체 byte나 NIC link당 byte와 혼동하지 않는다. 물리 경로와 여러 logical channel의 대응도 필요하다.

## symmetric memory의 정확한 의미

NVSHMEM은 PE별 대응 객체를 가진 symmetric heap과 one-sided put/get·atomic 등을 제공한다. 원격 객체는 보통 **내 PE의 대응 객체 주소와 대상 PE 번호**로 지정한다. symmetric heap의 실제 가상주소가 모든 PE에서 같아야 한다거나, 임의 pointer를 다른 GPU에서 그대로 dereference할 수 있다는 뜻이 아니다. [NVSHMEM 모델 문서](https://docs.nvidia.com/nvshmem/archives/nvshmem-101/api/docs/gen/overview.html), [NVSHMEM 분석](/arch/papers/doc/Reading_List_By_Domain#paper-514b7034d1b87d32).

device-initiated 통신은 GPU 실행 중 CPU의 매 요청 개입을 줄일 수 있다. 그러나 접근 가능 transport·topology·등록·symmetric allocation 조건이 있다. put/get이 반환됐다는 사실, 원격 완료, 다른 thread의 가시성, barrier 도달은 별개다. fence·quiet·signal·barrier의 정확한 보장을 구분해 사용한다.

## 패브릭과 실행의 결합

[[05_스케일업_패브릭]]은 GPU 사이의 물리 전송 경로다. 빠른 link가 있어도 chunk·channel·buffer·producer/consumer 동기화가 부적절하면 쓰지 못한다. compute와 collective overlap은 독립 작업이 있고 실제 자원 여유가 있을 때 가능하다. 통신과 계산이 SM·HBM을 경쟁하는 비용도 본다.

## TODO(검증 필요)

- NCCL의 algorithm bandwidth·bus bandwidth 정의와 실제 rank별 전송량을 버전 문서로 대조한다.
- 현재 NVSHMEM의 fence/quiet·동기화·직접 pointer 접근 조건을 확인하고 작은 다중 GPU 예제를 검증한다.
