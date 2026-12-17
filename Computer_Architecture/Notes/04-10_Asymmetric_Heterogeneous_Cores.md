---
id: 04-10_Asymmetric_Heterogeneous_Cores
title: 비대칭 이종 코어와 병목 가속 — ACS·BIS·UBA
type: concept
domain: [processor]
status: draft
related: [기초_병렬성_ILP_TLP_DLP, 00_CPU_마이크로아키텍처]
source: ["Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_F2025/해설_KR/L26A_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_F2025/해설_KR/L26B_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/slides/L15_Parallelism-Heterogeneity-and-Bottleneck-Acceleration.pdf"]
---

# 비대칭 이종 코어와 병목 가속 — ACS·BIS·UBA

> AI 초안, 사람 검증 전.

## 큰그림: Amdahl 법칙이 막아놓은 두 겹의 벽

Amdahl's Law는 Speedup = 1 / ((1−f) + f/N)로, f(병렬화 가능 비율)가 고정이면 코어 수 N을 아무리 늘려도 속도향상이 1/(1−f)에서 막힌다. 이게 **serial bottleneck**이다.

- 실제로는 여기서 한 겹 더 막힌다. 병렬 구간(f) 자체도 완벽히 병렬이 아니라 synchronization(락 경쟁), load imbalance(불균등 분할), resource sharing contention(코어 간 자원 경쟁)으로 또 직렬화된다.
- 직렬화가 생기는 지점은 네 가지로 분류된다: Amdahl의 순수 sequential portion, critical section(락으로 보호되는 상호배제 구간), barrier(모든 스레드가 모여야 진행), pipelined 프로그램의 limiter stage(가장 느린 단계).
- 뒤의 셋은 정적 분석으로 안 잡히는 **동적** 직렬화다. 이 노트가 다루는 전체 계보(ACS → BIS → UBA)는 이 동적 병목을 어떻게 찾아 가속하느냐는 한 질문의 점진적 일반화다.

## 핵심 아이디어: 비대칭 멀티코어로 직렬 구간만 큰 코어에 맡긴다

**Tile-large**(큰 코어만 여럿)와 **tile-small**(작은 코어만 다수)은 정확히 대칭인 손익을 가진다. 면적예산을 작은코어 16개 기준으로 맞추면, tile-large(큰코어4)는 직렬성능 2·병렬처리량 8, tile-small(작은코어16)은 직렬성능 1·병렬처리량 16이다(큰 코어는 면적을 4배 써도 성능은 2배뿐이라는 Pollack's rule류 수확체감 때문).

- **ACMP(Asymmetric Chip Multiprocessor)**: 큰 코어 1개 + 작은 코어 다수를 한 칩에 섞는다. 같은 면적예산에서 직렬성능은 tile-large 수준(2)을 유지하면서 병렬처리량은 tile-small(16)에 근접(예: 1+12 구성에서 14)한다.
- Amdahl 법칙도 이에 맞춰 다시 쓸 수 있다: Speedup = 1 / ((1−f)/X + f/(S + X·L)). X=큰코어의 작은코어 대비 speedup, L=큰코어 수, S=작은코어 수. 직렬항을 X로 나눈 것이 ACMP가 Amdahl 상한 자체를 밀어 올리는 지점이다.
- 실물 사례는 이미 소비자 칩의 표준이다: Apple M1(Firestorm 4개 + Icestorm 4개), Intel Alder Lake(Golden Cove P-core + Gracemont E-core), ARM big.LITTLE, IBM Cell(PPE+SPE).

ACMP가 처리하는 건 Amdahl의 정적 직렬부뿐이다. 문제는 "병렬부 안에 숨은 동적 직렬화(critical section 등)도 같은 방식으로 가속할 수 있나"이고, 여기서부터 ACS → BIS → UBA 계보가 시작된다.

## 대표 사례 1: Accelerated Critical Sections(ACS)

ACS(Suleman+, ASPLOS 2009)는 critical section을 ACMP의 큰 코어로 **ship**해서 실행한다. 경쟁이 심한 critical section은 락으로 직렬화돼 critical path에 올라가므로, 거기를 IPC 높은 큰 코어에서 빨리 통과시키면 락 보유 시간이 줄어 다른 스레드의 대기(idle)까지 줄어든다.

- 메커니즘: 작은 코어가 critical section 진입 시 `CSCALL`로 요청을 보내면 큰 코어 앞의 **CSRB(Critical Section Request Buffer)**에 쌓이고, 큰 코어가 대신 실행한 뒤 `CSDONE`으로 결과를 돌려준다. 인자·결과는 스택으로 오간다(원격 프로시저 호출과 유사).
- 부작용은 **false serialization**: 서로 다른 락의 critical section끼리도 큰 코어 하나를 두고 줄서다 직렬화될 수 있다. SEL(Selective Acceleration)은 락별 saturating counter로 경쟁이 낮은 critical section을 걸러내 로컬 실행시킨다.
- Trade-off: 공유 데이터는 큰 코어에 상주해 locality가 좋아지지만, critical section이 건드리는 thread-private 데이터는 오히려 큰 코어로 끌려가 miss가 늘어난다.
- 결과: equal-area SCMP(대칭) 대비 평균 실행시간 34% 단축, equal-area ACMP(직렬부만 가속) 대비 23% 단축. coarse-grain 락 워크로드(puzzle·qsort·sqlite 등)에서 이득이 특히 크다.

## 대표 사례 2: Bottleneck Identification and Scheduling(BIS)

ACS는 critical section 한 종류만 가속한다. BIS(Joao+, ASPLOS 2012)는 "병목 = 스레드들이 서로 대기하게 만드는 코드 구간"이라는 한 성질로 critical section·barrier·pipeline stage를 묶어 하나의 메커니즘으로 처리한다.

- 핵심 관찰: 어느 병목이 지금 성능을 제한하는지는 **실행 중에 바뀐다**(예: MySQL 실측에서 LOCK_open과 LOCK_log가 시간대별로 번갈아 지배). 정적으로 "이 락이 병목"이라 못박으면 후반부 병목을 놓친다.
- 측정 지표는 **TWC(Thread Waiting Cycles)** = $\sum(\text{대기 중인 스레드 수} \times \text{사이클})$. 소프트웨어는 병목 코드를 `BottleneckCall`/`BottleneckWait`/`BottleneckReturn` 세 명령으로 표시하고, 하드웨어는 **BT(Bottleneck Table)**로 TWC를 집계해 임계값을 넘은 병목만 **AIT**→**SB(Scheduling Buffer)** 경로로 큰 코어에 위임 실행시킨다.
- 하드웨어 비용은 작다(56개 작은 코어 + 2개 큰 코어 기준 총 저장 비용 19KB 미만, critical path 밖에 위치해 클록에 영향 없음).
- 결과: ACS/FDP(부분 해법들) 대비 평균 15%, ACMP 대비 32% 향상(gmean). 이득의 출처는 정확도(72→73.5%)는 유지한 채 critical path 커버리지를 39%에서 59%로 크게 늘린 것이다. 코어 수가 늘수록(8→64) BIS의 우위도 커진다(2.4%→19%).

## 대표 사례 3: Utility-Based Acceleration(UBA)

BIS는 "대기 시간(TWC)"만 보고 가속 대상을 고른다. UBA(Joao+, ISCA 2013)는 여기에 **lagging thread**(아직 병목은 아니지만 barrier에서 곧 critical path가 될 뒤처진 스레드) 개념을 더하고, 가속 결정을 utility 수식으로 정량화한다.

- Utility 공식: $U_c = (\Delta t/t) \times (t/T) \times (\Delta T/\Delta t)$. 각 인자는 local speedup(세그먼트 자체가 얼마나 빨라지나), 실행시간 비중(Amdahl의 가속 가능 분율과 같은 역할), global criticality(세그먼트를 줄였을 때 전체 실행시간이 실제로 얼마나 주는가)다.
- 구조적으로 **Bottleneck Identification**과 **Lagging Thread Identification** 두 경로가 후보를 뽑아 **Acceleration Coordination**이 utility라는 공통 척도로 비교해 최종 결정을 내린다. 여러 앱이 동시에 도는 상황에서 "어느 앱의 무엇을 가속할까"까지 다룬다.
- 결과: MA-BIS 및 다른 대안 대비 평균 약 8% 추가 개선(55개 2-앱 워크로드 조합, hmean speedup).

## 데이터 이동 문제와 해법: Data Marshaling(DM)

ACS·BIS처럼 코드 세그먼트를 다른 코어로 옮기는 방식(**staged execution**) 전부가 공유하는 약점이 있다. 세그먼트가 코어를 넘을 때 그 세그먼트가 필요로 하는 데이터가 원래 코어 캐시에 남아 있어 **inter-segment cache miss**가 난다.

- 관찰: 세그먼트 경계를 넘어 소비되는 데이터에 마지막으로 쓰는 명령, 즉 **generator instruction**의 집합은 실행 시간과 입력이 바뀌어도 안정적이다.
- 아이디어: 프로파일러가 generator를 식별해 `G:` 표시와 `MARSHAL` 명령을 바이너리에 심어두면, 런타임 하드웨어는 generator가 쓴 캐시 블록 주소를 **Marshal Buffer**(코어당 16-entry, 약 96바이트)에 기록해뒀다가 다음 세그먼트의 코어로 미리 push한다. 주소 패턴을 추측하는 prefetch와 달리 "생산자 명령"을 정확히 알고 보낸다.
- 정확도(accuracy)는 중간 수준(51–62%)이어도 세그먼트당 밀어줄 블록 수 자체가 적어(5–7개) 대역폭 낭비가 미미하고, coverage·timeliness는 모두 높다(84–91% 이상).
- 결과: Accelerated Critical Sections에 적용 시 9%, Pipeline Parallelism에 적용 시 16% 향상이고, 두 경우 모두 "inter-segment miss를 전부 없앤 이상적 상한"의 대부분을 실제로 회수한다.

## 한계와 열린 질문

비대칭 설계는 공짜가 아니다. 설계·검증 복잡도가 올라가고, 작업을 비대칭 자원에 어떻게 매핑할지(scheduling) 자체가 새 문제이며, 코어 간 전환(switching) 비용이 오히려 성능을 깎을 수 있다.

- ACS의 false serialization, BIS/UBA의 하드웨어 테이블 교체 정책처럼 각 기법은 "비대칭을 도입하며 생긴 2차 문제"를 다시 메커니즘으로 막는 구조다.
- 비대칭을 만드는 다른 경로로 **frequency boosting**(EPI throttling, DVFS 기반, 코어 재설계 불필요하지만 memory-bound 워크로드엔 무력하고 CPI는 못 줄임)과 **core fusion/configurable core**(작은 코어를 런타임에 합성, MorphCore·Core Fusion 등)가 있다. 이 강의 계보는 그중 "코어 마이그레이션" 경로를 택한 것이다.
- Mutlu의 **Asymmetry Everywhere** 구상은 이 논리를 코어뿐 아니라 캐시·interconnect·메인메모리까지 전 계층으로 확장하자는 position paper다. 다만 "무엇을 모니터링하고, 어떻게 최적 자원을 자동으로 고르는가"는 여전히 열린 연구 질문으로 남아 있다.

## TODO(검증 필요)
- UBA의 criticality 추정이 실제 하드웨어에서 어떻게 근사되는지(이론식 $\Delta T/\Delta t$는 사후적이라 런타임 계산엔 근사가 필요할 것) 원논문 대조.
- ACS/BIS/DM 세 메커니즘을 한 칩에 동시 적용했을 때의 상호작용(테이블 자원 공유, false serialization 중첩)은 슬라이드에 없어 원논문 확인 필요.
