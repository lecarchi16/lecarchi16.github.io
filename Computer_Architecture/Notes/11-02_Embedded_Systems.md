---
id: 11-02_Embedded_Systems
title: 임베디드 시스템
type: concept
domain: [fundamentals]
status: draft
related: ["14-08_Automotive_Semiconductors", "11-01_SoC_Real_Time_Heterogeneous"]
source: ["CA:AQA Appendix E (Embedded Systems)", "DDCA RISC-V edition Ch.9", "Study/CS/Computer_Architecture/_Books/Computer Architecture - A Quantitative Approach/Computer Architecture_ A Quantitative Approach 6th Edition.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_Ch9_Harris.pdf"]
---

# 임베디드 시스템

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 전용 기능과 자원 제약

임베디드 시스템은 다른 기기 안에서 제어·측정·통신 같은 목적을 수행한다. MCU부터 고성능 자동차 SoC까지 범위가 넓으며, 임베디드가 곧 저성능이거나 모두 hard real-time인 것은 아니다. 성능 외에도 deadline·에너지·가격·수명·I/O 조건이 설계를 좌우한다. *CA:AQA 6e Appendix E* (PDF p.922)

## MCU의 기본 구성

MCU는 CPU·flash·SRAM·timer·GPIO·ADC·serial interface 등을 한 칩에 통합한다. flash는 프로그램·상수 저장, SRAM은 실행 중 stack·buffer·상태 보관에 쓰는 전형적 구성이지만 제품별 memory map은 다르다. DMA는 주변장치와 메모리 사이의 복사를 CPU의 매 바이트 개입 없이 수행한다. cache·DMA가 함께 있으면 일관성 또는 명시적 cache 관리가 필요하다.

<figure>
<svg viewBox="0 0 700 180" role="img" aria-label="MCU 한 칩 안에 CPU·플래시·SRAM·DMA·주변장치가 통합된 구성과 DMA가 CPU를 거치지 않고 메모리와 주변장치를 잇는 경로">
<rect x="20" y="20" width="660" height="140" rx="8" fill="none" stroke="var(--line-2)" stroke-dasharray="5 4"/>
<text x="40" y="38" font-size="10" fill="var(--sub)">MCU 한 칩</text>
<rect x="40" y="50" width="110" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="95" y="79" text-anchor="middle" font-size="11" fill="var(--fg)">CPU 코어</text>
<rect x="170" y="50" width="90" height="50" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="215" y="71" text-anchor="middle" font-size="10" fill="var(--fg)">Flash</text>
<text x="215" y="87" text-anchor="middle" font-size="8" fill="var(--sub)">프로그램</text>
<rect x="280" y="50" width="90" height="50" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="325" y="71" text-anchor="middle" font-size="10" fill="var(--fg)">SRAM</text>
<text x="325" y="87" text-anchor="middle" font-size="8" fill="var(--sub)">스택·버퍼</text>
<rect x="390" y="50" width="90" height="50" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/>
<text x="435" y="71" text-anchor="middle" font-size="10" fill="var(--fg)">DMA</text>
<rect x="500" y="50" width="160" height="50" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="580" y="71" text-anchor="middle" font-size="10" fill="var(--fg)">주변장치</text>
<text x="580" y="87" text-anchor="middle" font-size="8" fill="var(--sub)">Timer·GPIO·ADC·UART</text>
<path d="M150 75 H170 M260 75 H280 M370 75 H390 M480 75 H500" stroke="var(--sub)" stroke-width="1.1"/>
<path d="M435 100 C 435 130 580 130 580 100" stroke="var(--accent)" stroke-width="1.4" fill="none" stroke-dasharray="4 3"/>
<text x="505" y="146" text-anchor="middle" font-size="8.5" fill="var(--accent)">DMA가 CPU 개입 없이 SRAM↔주변장치 직접 복사</text>
</svg>
<figcaption class="figcap">그림 — CPU·Flash·SRAM·DMA·주변장치가 한 칩에 통합된 MCU 구성. DMA 경로(점선)는 CPU를 거치지 않고 주변장치와 메모리를 직접 잇는다</figcaption>
</figure>

MMU가 없는 MCU도 MPU로 영역별 접근 권한을 제한할 수 있다. 반대로 모든 MCU에 MPU가 있는 것은 아니다. 주변장치는 memory-mapped register로 제어하며 일반 메모리와 접근 순서·부작용이 다를 수 있다. *DDCA RISC-V Ch.9*

## 폴링·인터럽트·실시간성

폴링은 반복해서 상태를 읽으므로 동작이 단순하지만 CPU 시간·전력을 쓴다. 인터럽트는 사건에 반응해 handler를 실행하므로 idle 시간을 줄일 수 있으나 진입 비용·우선순위·중첩·공유 상태를 관리해야 한다. DMA 완료 통지도 인터럽트로 받을 수 있다.

실시간성은 평균적으로 빠른지가 아니라 필요한 시각까지 결과가 나오는지의 문제다. hard deadline 위반은 허용되지 않는 실패, soft deadline 위반은 품질 저하로 취급하는 모델이다. 실행시간 외에 인터럽트 지연·blocking·다른 작업의 간섭을 포함한다.

단순 단일코어 선점 고정우선순위 모델에서는 다음 응답시간 반복식을 사용할 수 있다.

$$R_i=C_i+B_i+\sum_{j\in hp(i)}\left\lceil R_i/T_j\right\rceil C_j$$

$C$는 최악 실행시간, $B$는 blocking, $T$는 주기다. deadline 이하로 수렴하는지 본다. 이는 jitter·멀티코어·복잡한 공유 자원을 자동으로 다루는 식이 아니다.

## 저전력과 노트의 경계

활동 시간 단축·sleep·주변장치 전원 제어를 함께 고려한다. wake-up·센서 안정화 에너지가 있으므로 sleep이 항상 이득인 것도 아니다. [[14-08_Automotive_Semiconductors]]는 기능안전·자동차 요구, [[11-01_SoC_Real_Time_Heterogeneous]]은 여러 종류의 연산 자원에서 deadline을 맞추는 문제를 다룬다. 이 노트는 공통 MCU·I/O·실시간 기초를 담당한다.

## TODO(검증 필요)

- 실제 MCU의 memory map·인터럽트 우선순위·DMA 경로를 데이터시트로 확인한다.
- timer 기반 주기 작업에서 실행시간·응답시간·wake-up 에너지를 측정한다.
