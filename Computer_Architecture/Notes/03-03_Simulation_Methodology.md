---
id: 03-03_Simulation_Methodology
title: 성능 측정 · 시뮬레이션 방법론
type: concept
domain: [fundamentals]
status: draft
related: ["03-01_Performance_Amdahls_Law"]
source: ["01_CPU.md 계보4, 02_GPU.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/01_CPU.md", "Study/CS/Computer_Architecture/_Papers/maps/02_GPU.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2011_Binkert_Gem5_Simulator.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2002_Sherwood_Automatically_Characterizing_Large.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2020_Khairy_Accel-Sim.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/slides/L16_Simulation.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/slides/L16B_Simulation-Premiere.pdf"]
---

# 성능 측정 · 시뮬레이션 방법론

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 무엇을 모사하고 무엇을 재는가

기능 시뮬레이션은 명령의 의미·정답을, timing 모델은 자원 경쟁·지연·처리율을 모사한다. cycle-accurate라는 이름만으로 상용 CPU/GPU의 모든 내부 동작을 정확히 재현한다는 뜻은 아니다. 대상·검증 범위·오차를 함께 적어야 한다. [CPU 계보 4](/arch/papers/01_CPU), [gem5 원전](/arch/papers/doc/Reading_List_By_Domain#paper-4a79c94d0eaba32b).

gem5는 CPU·메모리·인터커넥트 등의 모델을 조합한다. syscall emulation과 full-system 모드는 OS를 포함하는 범위가 다르다. fast-forward에 빠른 CPU 모델을 쓰고 ROI에서 상세 모델로 바꾸는 경우, cache·예측기 상태의 초기화가 결과에 영향을 준다. 통계 reset과 상태 reset도 같은 작업이 아니다.

## 기능과 timing의 분리, 그리고 그 사이의 함정

Functional 모델은 architectural state(PC·register·메모리 값)를, timing 모델은 microarchitectural state(cache·predictor·명령 queue·자원 점유)를 각각 추적한다. 최종 register 값이 맞아도 요청의 대기·중첩·완료 시점까지 맞았다고 보장하지 않는다. 성능 모델의 상태와 진행은 기능 검증과 별도로 확인해야 한다.

- 같은 miss 개수에 고정 penalty를 곱하는 계산은 outstanding request가 여러 개 겹쳐 처리될 때 실행시간을 과대평가할 수 있다. 자원별 중첩 가능 여부를 모델에 반영해야 한다.
- Timing이 실행 순서 자체를 바꿀 수 있다. 두 thread가 같은 lock을 두고 경쟁하면 먼저 도착하는 쪽이 timing에 따라 달라지고, 결과 순서(`[A,B]` 대 `[B,A]`)도 함께 달라진다. 한 번 기록한 trace를 그대로 재생하면 이런 timing-dependent 분기를 고정해 버린다.
- 분기 오예측 후 squash되는 wrong-path 명령을 penalty 한 번으로만 처리하면, 그 명령이 이미 cache·bandwidth에 남긴 영향(오염 또는 우연한 선행 접근)을 놓친다.
- event-driven 방식(빈 시간을 검사하지 않고 다음 event로 건너뜀)과 모델이 생략하는 물리적 세부사항의 수준(정확도)은 서로 다른 축이다. full-system 실행도 마찬가지로 "범위가 넓다"가 곧 "정확하다"를 뜻하지 않는다. [L16 — Simulation](/arch/course/eth-computerarchitecture-fall2026/L16) 슬라이드 44–62 참조.

## SimPoint의 표본과 가중치

SimPoint는 실행을 instruction interval로 나누고 basic-block vector 등의 특징으로 phase를 묶어 대표 구간을 선택한다. 동일 길이 구간에 instruction 비율 가중치 $w_i$를 썼다면

$$\widehat{CPI}=\sum_iw_iCPI_i,\qquad\sum_iw_i=1$$

IPC를 같은 가중치로 산술평균하면 일반적으로 전체 IPC가 되지 않는다. 먼저 cycles/instructions를 적절히 합산해야 한다. 길이가 다른 구간에는 길이·가중치 정의를 다시 확인한다. [SimPoint 원전](/arch/papers/doc/Reading_List_By_Domain#paper-24b2920f623f1a3d).

<figure>
<svg viewBox="0 0 760 170" role="img" aria-label="전체 실행 타임라인에서 SimPoint가 고른 대표 구간 몇 개만 detail 모드로 시뮬레이션하고 나머지는 fast-forward하는 흐름">
<text x="16" y="18" font-size="11" fill="var(--sub)">전체 실행(수십억 명령) →</text>
<rect x="16" y="26" width="720" height="30" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="60" y="26" width="40" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="220" y="26" width="40" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="430" y="26" width="40" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="610" y="26" width="40" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="400" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">색칠된 구간 = SimPoint이 고른 대표 phase (basic-block vector로 유사 구간을 묶음)</text>
<text x="16" y="110" font-size="11" fill="var(--sub)">대표 구간 하나 확대 →</text>
<rect x="16" y="118" width="120" height="30" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="76" y="138" text-anchor="middle" font-size="9" fill="var(--fg)">fast-forward</text>
<rect x="136" y="118" width="80" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="176" y="138" text-anchor="middle" font-size="8.5" fill="var(--fg)">warm-up</text>
<rect x="216" y="118" width="100" height="30" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="266" y="138" text-anchor="middle" font-size="8.5" fill="var(--fg)">ROI(측정)</text>
<text x="450" y="138" font-size="9" fill="var(--sub)">warm-up은 cache·예측기 상태만 채우고, ROI만 실제로 측정에 쓴다</text>
</svg>
<figcaption class="figcap">그림 — SimPoint이 전체 실행에서 대표 구간 몇 개만 골라(위), 각 구간은 빠른 모델로 건너뛰다가(fast-forward) 상태를 데운 뒤(warm-up) 관심 구간(ROI)만 상세 모델로 측정한다</figcaption>
</figure>

대표 구간은 시간의 일부만 실행하므로 희귀 사건·OS 간섭·병렬 상호작용을 놓칠 수 있다. checkpoint 복원 후 cache·TLB·예측기를 데우는 warm-up을 측정 구간과 구분한다. 표본을 바꿨을 때 결론이 유지되는지도 확인한다.

## DRAM 시뮬레이터 계보: Ramulator

Ramulator(CAL 2015)는 다양한 DRAM 표준과 controller 정책을 빠르게 비교하려는 simulator다. DDR3/4·LPDDR·GDDR5·HBM뿐 아니라 SALP·AL-DRAM·RowClone 같은 연구 제안도 모델에 추가할 수 있게 설계했다.

- 입력 방식이 세 가지다: 미리 만든 DRAM trace만 돌리는 standalone, CPU trace로 돌리는 방식, gem5와 연동해 더 넓은 시스템 실행에서 요청을 공급받는 방식. 같은 DRAM 모델도 요청을 누가 공급하느냐에 따라 평가 범위가 달라진다.
- 후속 버전은 modularity를 강화하는 방향으로 갔다. Ramulator 2.0(modern·modular·extensible), Ramulator 2.1(composable, 2026 preprint)로 이어지며, 정책과 나머지 시스템을 분리해 baseline과 비교하기 쉽게 만드는 게 핵심 동기다.
- GitHub `CMU-SAFARI/ramulator2`. [L16 — Simulation](/arch/course/eth-computerarchitecture-fall2026/L16) 슬라이드 68–78 참조.

## 이벤트 기반 시뮬레이션의 동작 원리

Cycle마다 전체 상태를 검사하는 대신, 다음에 뭔가 바뀔 시점(event)으로 바로 건너뛰는 방식이 discrete-event simulation이다. MQSim 구현이 이 구조를 보여준다. 완료 예정 event를 timestamp 순으로 red-black tree에 넣어두고 가장 이른 event부터 꺼내 처리한다.

- 동작 하나는 "현재 시각 + 소요 시간"으로 완료 event를 등록하는 식으로 표현된다. 그 event가 처리되며 상태를 바꾸고 다음 event를 다시 등록하는 인과 연쇄로 시간이 진행된다.
- 이 방식 자체가 정확도를 보장하지는 않는다. 필요한 상태 전이와 자원 경합 조건을 빠뜨리면 event-driven이어도 결과가 틀릴 수 있다. [L16B — Simulation Premiere](/arch/course/eth-computerarchitecture-fall2026/L16B) 슬라이드 238–241 참조.

## FPGA와 GPU 모델

FPGA emulation/prototyping은 RTL을 FPGA에 매핑해 소프트웨어 RTL 시뮬레이션보다 긴 실행을 빠르게 관찰하는 방법이다. FPGA의 clock·메모리 지연이 목표 ASIC과 다를 수 있어 host wall time을 목표 chip time으로 그대로 해석할 수 없다. timing-faithful 모델이라면 target cycle과 FPGA cycle의 대응을 명시해야 한다.

GPU 실행 기반 모델은 프로그램을 실행하며 동작을 만들고, trace 기반 모델은 기록된 명령·메모리 접근을 상세 timing 모델에 공급한다. trace는 수집 당시 실행 경로·입력을 반영하므로 스케줄 변경이 경로를 바꾸는 실험에는 한계가 있다. [GPU 계보 2](/arch/papers/02_GPU), [Accel-Sim](/arch/papers/doc/Reading_List_By_Domain#paper-f347a617628ac7c7).

## 좁은 범위를 모방해 속도를 버는 기법: Virtuoso와 MQSim

전체 시스템을 다 구현하는 대신, 연구 질문에 필요한 부분만 골라 모방(imitate)하는 접근이 있다. Virtuoso(ASPLOS 2025)의 MimicOS는 Linux 커널 전체를 포팅하지 않고 buddy allocator·page table·huge page·swap 같은 가상메모리 관리 기능만 사용자공간 C++ module로 재현한다.

- 이득은 구현 속도(작은 module만 새로 작성)와 실행 속도(관련 없는 kernel 경로를 실행하지 않음)다. 대신 "어떤 기능을 뺐을 때 결론이 바뀌는가"는 연구마다 따로 검증해야 한다. NUMA나 swapping이 결과를 바꾸는 실험이라면 빼면 안 된다.
- MQSim(FAST 2018)은 같은 문제를 저장장치 쪽에서 보여준다. 기존 SSD simulator들은 multi-queue 경쟁·steady-state 동작·host-to-NAND 전체 지연(end-to-end latency) 세 가지를 제대로 모델링하지 못해 실제 장치 대비 68–85% 오차를 냈다. MQSim은 이 세 요소를 모델에 넣어 네 실제 MQ-SSD 기준 오차를 6–18%로 줄였다.
- 공통 교훈은 "빠른 모델"과 "정확한 모델"이 항상 trade-off는 아니라는 것이다. 문제의 핵심 요인을 정확히 짚어 그것만 상세히 모델링하면 나머지를 생략해도 속도와 정확도를 함께 얻을 수 있다.
- 같은 틀은 컴퓨터 시스템 밖에서도 쓰인다. Agent-based modeling(각 개체가 지역 규칙으로 상호작용, 예: 새 무리의 separation·alignment·cohesion)은 생물학(BioDynaMo의 cell sorting)·역학(COVIDHunter의 전염병 확산 예측)에도 같은 틀로 쓰인다. 바뀌는 건 agent가 뜻하는 대상과 검증에 쓰는 관측 자료뿐, "얼마나 자세히 표현할지"와 "실제 관측과 어떻게 대조할지"를 결정해야 하는 과제는 같다.
- GitHub `CMU-SAFARI/Virtuoso`, `CMU-SAFARI/MQSim`. [L16B — Simulation Premiere](/arch/course/eth-computerarchitecture-fall2026/L16B) 슬라이드 93–177, 108–139 참조.

## 재현 가능한 비교

버전·commit·config·입력·ROI·warm-up·가중치·반복/seed·측정 지표를 남긴다. baseline과 제안의 자원 예산을 맞추고 실행시간뿐 아니라 miss·대역폭·stall 같은 원인 지표를 본다. 실측과의 검증은 같은 workload·구성에서 수행하며 한 벤치마크의 오차를 전체 설계의 정확도처럼 제시하지 않는다. [[03-01_Performance_Amdahls_Law]] 참조.

## TODO(검증 필요)

- vault의 도구 설치·버전을 확인한 뒤 짧은 full run과 SimPoint 추정의 CPI 오차를 직접 비교한다.
- FPGA·GPU 실험은 아직 실행하지 않았다. 대상 모델의 지원 명령·timing 검증 범위를 확인한다.
- Ramulator 2.1·MQSim은 직접 설치·실행해보지 않았다. 슬라이드의 오차 수치(MQSim 6–18% 등)는 원 논문 수치를 슬라이드에서 그대로 가져온 것이라 원 논문 대조가 필요하다.
- Virtuoso의 "무엇을 생략해도 되는가" 판단 기준(어떤 OS 기능이 결과를 바꾸는지)은 슬라이드에 일반 원칙으로만 제시돼 있어, 실제 사례별 판단 근거는 원논문에서 더 확인해야 한다.
