---
id: 기초_Flynn_분류
title: Flynn의 분류 — SISD · SIMD · MISD · MIMD
type: concept
domain: [fundamentals]
status: draft
related: ["기초_병렬성_ILP_TLP_DLP", "02_GPU_아키텍처"]
source: ["COD RISC-V 2e §6.3", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf"]
---

# Flynn의 분류 — SISD · SIMD · MISD · MIMD

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 명령어 스트림 × 데이터 스트림

Flynn 분류는 동시에 처리하는 **명령어 스트림 수와 데이터 스트림 수**를 구분한다. 한 명령어에 피연산자가 둘 있다고 데이터 스트림이 둘인 것은 아니다. *COD 2e §6.3*

| 분류 | 명령어 스트림 | 데이터 스트림 | 대표 해석 |
|---|---|---|---|
| SISD | 하나 | 하나 | 순차 스칼라 실행 모델 |
| SIMD | 하나 | 여러 개 | packed SIMD·벡터 연산 |
| MISD | 여러 개 | 하나 | 동일 데이터에 다른 연산을 적용하는 드문 구조 |
| MIMD | 여러 개 | 여러 개 | 독립 스레드를 실행하는 멀티코어 |

MISD에는 일관되게 합의된 범용 제품 예가 드물다. 이중·삼중화 시스템이 같은 프로그램을 복제 실행한다고 자동으로 MISD가 되는 것도 아니다. 내결함성 여부와 명령어 스트림의 독립성은 다른 축이다.

<figure>
<svg viewBox="0 0 560 420" role="img" aria-label="명령어 스트림 수와 데이터 스트림 수를 두 축으로 한 SISD·SIMD·MISD·MIMD 2x2 분류">
<text x="280" y="20" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">데이터 스트림 수 →</text>
<text x="20" y="220" font-size="12" font-weight="700" fill="var(--fg)" transform="rotate(-90 20 220)" text-anchor="middle">명령어 스트림 수 →</text>
<rect x="60" y="40" width="220" height="170" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="170" y="65" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">SISD</text>
<text x="170" y="86" text-anchor="middle" font-size="9.5" fill="var(--sub)">명령 1 · 데이터 1</text>
<text x="170" y="104" text-anchor="middle" font-size="9" fill="var(--sub)">순차 스칼라 실행</text>
<rect x="290" y="40" width="220" height="170" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="400" y="65" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">SIMD</text>
<text x="400" y="86" text-anchor="middle" font-size="9.5" fill="var(--sub)">명령 1 · 데이터 多</text>
<text x="400" y="104" text-anchor="middle" font-size="9" fill="var(--sub)">packed SIMD · 벡터</text>
<rect x="60" y="220" width="220" height="170" fill="var(--line)" fill-opacity="0.15" stroke="var(--line-2)"/>
<text x="170" y="245" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">MISD</text>
<text x="170" y="266" text-anchor="middle" font-size="9.5" fill="var(--sub)">명령 多 · 데이터 1</text>
<text x="170" y="284" text-anchor="middle" font-size="9" fill="var(--sub)">합의된 범용 사례 드묾</text>
<rect x="290" y="220" width="220" height="170" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="400" y="245" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">MIMD</text>
<text x="400" y="266" text-anchor="middle" font-size="9.5" fill="var(--sub)">명령 多 · 데이터 多</text>
<text x="400" y="284" text-anchor="middle" font-size="9" fill="var(--sub)">독립 스레드의 멀티코어</text>
</svg>
<figcaption class="figcap">그림 — 명령어 스트림 수(행)와 데이터 스트림 수(열)로 나눈 Flynn의 4분류. SIMD(오른쪽 위)·MIMD(오른쪽 아래)가 실무에서 가장 흔하다</figcaption>
</figure>

## ILP·TLP·DLP와 다른 점

[[기초_병렬성_ILP_TLP_DLP]]는 **무엇에서 병렬성을 찾는가**를 묻는다. Flynn 분류와 일대일 대응하지 않는다.

- ILP: 한 스레드의 독립 명령들을 겹친다. superscalar/OoO CPU도 소프트웨어에 한 순차 스트림을 제공하므로 여러 issue slot을 MIMD로 세지 않는다.
- DLP: 데이터 원소마다 같은 연산을 한다. SIMD·vector가 대표적이지만 MIMD 스레드로 배열을 분할해 구현할 수도 있다.
- TLP: 여러 스레드의 진행을 겹친다. MIMD 멀티코어·SMT와 연결되지만 각 스레드 안에서는 다시 SIMD를 사용할 수 있다.

8코어 CPU가 코어마다 8개 FP32 원소의 SIMD 명령을 실행하면 칩 전체는 MIMD이고 각 벡터 연산은 SIMD다. 분류할 경계를 먼저 정해야 한다.

## SPMD·벡터·GPU SIMT

SPMD는 여러 처리 요소가 **같은 프로그램**을 서로 다른 데이터에 실행하는 프로그래밍 방식이다. 분기·진행 위치는 달라질 수 있어 단일 명령어 스트림을 뜻하지 않는다. MPI 프로그램은 MIMD 하드웨어 위에서 SPMD로 작성할 수 있다.

벡터 명령은 여러 원소의 연산을 한 명령으로 표현한다. 벡터 길이와 실제 lane 수는 다를 수 있어 모든 원소가 한 사이클에 끝나는 것은 아니다. GPU SIMT는 독립 thread라는 프로그래밍 모델을 warp 단위 실행에 대응시킨다. warp 내부의 분기 divergence는 실행 효율을 낮추며, 여러 warp·SM은 별도로 진행한다. [[02_GPU_아키텍처]]와 함께 읽는다.

## TODO(검증 필요)

- 실제 CPU+GPU 시스템을 코어·warp·lane 경계로 나눠 분류하고, SPMD와 SIMD를 구분하는 코드 예를 작성한다.
- MISD의 역사적 사례를 추가할 때는 원전에서 사용한 분류 기준부터 확인한다.
