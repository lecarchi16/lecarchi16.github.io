---
id: 11-01_SoC_Real_Time_Heterogeneous
title: SoC — 실시간 이종 아키텍처
type: concept
domain: [systems]
status: draft
related: ["14-07_CPU_vs_SoC", "14-08_Automotive_Semiconductors", "11-02_Embedded_Systems", "08-04_Accelerator_Multitenancy"]
source: ["09_SoC.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/09_SoC.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Pal_ARTEMIS.pdf"]
---

# SoC — 실시간 이종 아키텍처

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 연산량과 deadline을 함께 배치한다

자동차·로봇 SoC는 CPU·GPU·DSP·NPU·ISP 등을 결합해 센서 입력부터 제어 출력까지 처리한다. [[14-07_CPU_vs_SoC]]의 통합 자체에 더해 deadline·jitter·공유 자원 간섭·격리 조건이 생긴다. 평균 TOPS가 높다고 최악 응답시간이 보장되지는 않는다. [SoC 계보 3](/arch/papers/09_SoC).

## 작업 DAG와 critical path

센서→전처리→인식→계획→제어를 DAG로 표현한다. task의 실행시간은 어떤 PE에 배정하는지에 따라 달라지고, edge에는 전송·동기화 비용이 붙는다. deadline에서 예상 완료시간을 뺀 slack이 작은 작업은 지연에 민감하다.

<figure>
<svg viewBox="0 0 760 140" role="img" aria-label="센서부터 제어까지 DAG의 각 단계를 다른 PE에 배정했을 때 critical path가 각 단계 실행시간의 합으로 쌓이는 예">
<defs><marker id="rt1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="20" y="40" width="130" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="85" y="62" text-anchor="middle" font-size="9.5" fill="var(--fg)">CPU 전처리</text>
<text x="85" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">2 ms</text>
<path d="M150 65 H190" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#rt1)"/>
<rect x="190" y="40" width="150" height="50" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="265" y="62" text-anchor="middle" font-size="9.5" fill="var(--fg)">NPU 추론</text>
<text x="265" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">4 ms</text>
<path d="M340 65 H380" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#rt1)"/>
<rect x="380" y="40" width="130" height="50" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="445" y="62" text-anchor="middle" font-size="9.5" fill="var(--fg)">자료 이동</text>
<text x="445" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">2 ms</text>
<path d="M510 65 H550" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#rt1)"/>
<rect x="550" y="40" width="130" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="615" y="62" text-anchor="middle" font-size="9.5" fill="var(--fg)">CPU 제어</text>
<text x="615" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">1 ms</text>
<text x="400" y="118" text-anchor="middle" font-size="10" fill="var(--sub)">직렬 critical path = 2+4+2+1 = 9 ms — NPU만 2ms로 줄여도 전체는 7ms, 2배가 안 됨</text>
</svg>
<figcaption class="figcap">그림 — DAG의 각 단계가 다른 PE(CPU→NPU→CPU)에 배정돼도 겹치지 않으면 critical path는 단순 합이다. 자료 이동 비용도 이 합에 들어간다</figcaption>
</figure>

계산 예: CPU 전처리 2 ms+NPU 추론 4 ms+자료 이동 2 ms+CPU 제어 1 ms이면 직렬 critical path는 9 ms다. NPU 추론만 2 ms로 줄이면 7 ms이지 전체가 2배 빨라지는 것은 아니다. 서로 겹칠 수 있는 단계와 동일 buffer를 재사용하는 단계는 별도로 모델링한다.

## 공유 자원과 스케줄링

동일 NPU에 두 작업을 넣으면 비선점 layer 때문에 높은 우선순위 작업이 기다릴 수 있다. 서로 다른 PE에 넣어도 LLC·DRAM·NoC·DMA·thermal budget을 경쟁한다. priority inversion·blocking·WCET 가정에 간섭을 포함해야 한다.

정적 mapping은 분석하기 쉽지만 입력 변화에 보수적일 수 있다. 동적 mapping은 활용률을 높일 수 있으나 결정 비용·상태 이동·예측 실패의 안전한 처리 조건이 필요하다. admission control·자원 예약·bandwidth 제한·공간/시간 격리는 필요한 보장을 만드는 도구다.

## 시스템 수준 설계 탐색

[ARTEMIS](/arch/papers/doc/Reading_List_By_Domain#paper-a47f8bc2a97bdde7)는 microarchitecture와 task-to-hardware mapping을 함께 고려하는 실시간 이종 SoC 설계 탐색 사례다. task DAG→실행/이동시간→slack·mapping→하드웨어 변경의 feedback을 본다. 탐색 모델에서 deadline을 만족한 것과 실제 칩에서 모든 간섭에 대해 증명한 것은 구분한다.

[[14-08_Automotive_Semiconductors]]는 기능안전·자동차 요구, [[11-02_Embedded_Systems]]은 MCU·실시간 기초, [[08-04_Accelerator_Multitenancy]]는 shared array의 자원 분할을 다룬다. 실시간 보장과 기능안전 인증은 서로 관련되지만 같은 결과가 아니다.

## TODO(검증 필요)

- ARTEMIS의 입력·WCET·작업 도착·메모리 간섭 가정과 FPGA 검증 범위를 원문에서 확인한다.
- 실제 센서 DAG의 worst-case 입력·DMA 간섭·열 제한을 넣고 deadline 위반과 안전한 fallback을 검증한다.
