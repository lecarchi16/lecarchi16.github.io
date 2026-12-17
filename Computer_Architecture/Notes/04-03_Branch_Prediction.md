---
id: 04-03_Branch_Prediction
title: 분기 예측 — 2비트 카운터, 2단계(gshare), 하이브리드, 실제 칩의 수치
type: concept
domain: [fundamentals]
status: draft
related: ["04-02_Pipelining", "04-08_CPU_Microarchitecture_OoO", "04-01_Datapath"]
source: ["Mutlu DDCA S2026 L15B·L17 해설(Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_DDCA_S2026/해설_KR/)", "Zen 2~5 Software Optimization Guide(_ChipStandards/_whitepapers/CPU_ISA/)", "Hot Chips 슬라이드(_Papers/_HotChips/)", "Intel 최적화 매뉴얼 rev050"]
---

# 분기 예측 — 2비트 카운터, 2단계(gshare), 하이브리드, 실제 칩의 수치

> AI 초안, 사람 검증 전. 개념은 Mutlu DDCA의 L15B와 L17 해설에서, 칩 수치는 AMD 최적화 가이드와 Hot Chips 슬라이드에서 가져왔다. 출처 쪽수는 각 항목에 적었다.
> 이 노트는 HDL Labs의 Phase 3(분기 예측기를 RTL로 만들기)의 이론 배경이다. [[LAB08_cpu]]에서 만드는 CPU는 분기를 `pc + 4`로 가정하지 않고 `beq`를 그 자리에서 해결하므로, 파이프라인이 되면 이 문제가 생긴다.

## 왜 예측하는가

- 파이프라인에서 분기 명령어가 fetch된 뒤 그 방향과 목표가 정해지기까지는 여러 cycle이 걸린다. 그동안 다음에 fetch할 주소를 모른다(control dependence).
- 기다리면(stall) 그 시간만큼 빈 칸(bubble)이 낭비된다. Mutlu L17의 타이밍도 예에서 "fetch를 멈춤"은 12 cycle, "예측"은 8 cycle이 걸렸다.
- 그래서 **추측해서 계속 fetch**하고, 틀리면 그 사이에 fetch한 명령어를 버린다(flush). 틀렸을 때의 낭비가 **misprediction penalty**다.
- 파이프라인이 깊고 out-of-order인 칩일수록 penalty가 크다. 예: Alpha 21264는 최소 7, 전형적으로 11 cycle 이상(Mutlu L17 슬라이드 62). 최근 AMD 코어는 11~18 cycle이고 대표값이 13~15 cycle이다(아래 표).

## 예측할 것 세 가지 (Mutlu L17 슬라이드 14)

1. **이 명령어가 분기인가** — BTB에 이 주소의 항목이 있으면 분기로 본다(과거에 분기로 등록된 주소만 들어 있다).
2. **방향(taken인가)** — 이 노트와 강의의 대부분이 이 문제를 다룬다.
3. **목표 주소** — BTB에 저장된 지난번 목표를 쓴다.

fetch 단계는 PC로 **방향 예측 표와 BTB를 동시에** 읽는다. BTB가 적중하고(`hit`) 방향이 taken일 때만 목표 주소를 다음 PC로 쓰고, 그 외에는 `PC + 명령어 크기`다(L17 슬라이드 12). 이 경로(표 읽기 → AND → mux)가 **한 cycle 안에** 닫혀야 해서 설계의 어려움은 게이트 수가 아니라 타이밍이다.

## 방향 예측기의 발전

| 예측기 | 아이디어 | 한계 |
|---|---|---|
| 정적(항상 not taken, 뒤로 가는 분기는 taken 등) | 컴파일러나 규칙으로 고정 | 프로그램을 모른다 |
| last-time(1비트) | 지난번 결과를 그대로 | N번 루프에서 재진입 때마다 틀려 정확도 (N-2)/N |
| **2비트 포화 카운터** | 강한 예측은 두 번 연속 틀려야 바뀐다 | 패턴 순서를 기억 못 한다 |
| **2단계(two-level)** | 최근 분기 결과들(이력)로 표를 찾는다 | 이력이 길면 표가 지수로 커진다 |
| **gshare** | 전역 이력과 PC를 XOR해서 표를 찾는다 | PC를 기다려야 해서 접근이 느려진다 |
| 하이브리드(tournament) | 여러 예측기를 두고 선택기가 고른다 | 선택기와 표가 늘어 느리고 크다 |

### 2비트 포화 카운터 (L17 슬라이드 33~35)

- 상태 4개: `11` strongly taken, `10` weakly taken, `01` weakly not taken, `00` strongly not taken. **예측은 최상위 비트 하나**가 정한다(1이면 taken).
- 갱신: 실제가 taken이면 +1(11에서 멈춤), not taken이면 -1(00에서 멈춤). 포화라서 11에서 +1해도 00으로 돌아가지 않는다.
- 효과: N번 루프 정확도가 (N-2)/N에서 (N-1)/N으로 좋아진다. 루프를 빠져나갈 때 한 번 틀리지만 다음 재진입 때는 맞힌다.
- 한계: `TNTNTN...`처럼 완벽하게 예측 가능한 주기 2 패턴이 **50%**에 머문다. 카운터는 "얼마나 자주 taken인가"만 기억하고 "어떤 순서로"는 기억하지 못한다. 순서를 기억하려면 이력이 필요하다.
- 구현: 2비트 up/down 카운터에 경계 조건 논리를 붙인 것이다. 이 vault의 [[01-03_Sequential_Logic]]의 FSM 그대로다.

### 2단계 전역 이력 예측 (L17 슬라이드 43~44)

- **GHR**(global history register)은 최근 N개 분기의 결과를 담은 shift register다. 새 결과가 LSB로 들어오고 오래된 비트는 밀려난다.
- **PHT**(pattern history table)는 GHR 값을 주소로 읽는 표이고 항목은 2비트 포화 카운터다. N비트 GHR이면 **2^N개** 항목이다.
- 이력 패턴이 "어느 분기이고 어떤 국면인지"를 함께 알려 준다. 이중 루프 예에서 이력 `TTTN`(안쪽 루프가 방금 끝남)이면 바깥 루프 분기는 taken으로 확정된다.
- 문제: N이 늘면 표가 지수로 커진다(4비트 16개, 12비트 4096개). 긴 이력이 필요한데 표는 못 키우는 긴장이 TAGE 같은 설계의 동기다.

### gshare (L17 슬라이드 50)

- 전역 이력과 PC를 **XOR**한 값으로 PHT를 찾는다. 서로 다른 분기가 같은 표 항목을 쓰는 충돌(aliasing)을 줄이려는 것이다.
- 비용: 2단계 예측은 GHR이 이미 레지스터에 있어 PHT 읽기를 PC보다 먼저 시작할 수 있지만, gshare는 PC가 확정된 뒤 XOR → PHT 읽기 → AND → mux 순서가 된다. 접근 latency가 늘어난다.
- 그래서 실제 설계는 **작고 빠른 예측기를 먼저, 느리지만 정확한 예측기를 나중에** 두어 나중 것이 앞의 결과를 덮어쓰는(overriding) 구조를 쓴다(L17 슬라이드 50, 80에서 Zen 2가 예로 나온다).

### 하이브리드 (L17 슬라이드 61~62)

- 여러 종류의 예측기를 동시에 돌리고 **meta-predictor(선택기)**가 분기마다 어느 쪽을 믿을지 고른다. 장점은 정확도와 초반 학습(warmup) 시간 단축, 단점은 선택기, 표, 접근 지연이다. 원전은 McFarling 1993.
- 예: Alpha 21264 tournament predictor — 국소 이력 표(1024×10비트) + 국소 예측(1024×3비트) + 전역 예측(4096×2비트, 12비트 전역 이력) + 선택기(4096×2비트).

## 실제 칩의 수치 (이 vault의 1차 자료)

| 코어 | 분기 예측 구조 | 출처 |
|---|---|---|
| AMD Zen 1 | L0 BTB 8, L1 BTB 256, L2 BTB 4096, indirect target 512, return stack 32. 오예측 penalty 12~18 cycle, 대표값 16 | Zen 1 가이드 55723 p.20~22 |
| AMD Zen 3 | L1 BTB 1024, L2 BTB 6656, indirect 1536, return stack 32(thread당). penalty 11~18, 대표값 13 | Zen 3 가이드 56665 p.24~26 |
| AMD Zen 4 | L1 BTB 1536, L2 BTB 7680, indirect 3072. penalty 11~18, 대표값 13 | Zen 4 가이드 57647 p.21~23 |
| AMD Zen 5 | L1 BTB 16K(zero-bubble), L2 BTB 8K(miss 시 bubble 8), indirect 3072, return stack 52, 한 cycle에 taken 2개 예측. penalty 12~18, 대표값 15 | Zen 5 가이드 58455 p.26~28, Hot Chips 2024 p.6 |
| Qualcomm Oryon | 한 cycle BTB(2K 항목 이상), 조건 예측기 80KB, 간접 예측기 40KB, return stack 50. penalty 13 cycle로 설계 | Hot Chips 2024 슬라이드 p.6~7 |
| Arm Neoverse V2 | 분기 예측과 fetch를 분리, 한 cycle에 분기 2개 예측, 8-table TAGE(V1 대비 table 2배), indirect 전용 예측기 | Hot Chips 35 슬라이드 p.6 |

- 가이드가 예측기 이름을 밝힌 경우는 드물다. Zen 1은 perceptron이고 Zen 2는 L1 perceptron + L2 TAGE(Hot Chips 31 슬라이드 p.7, Mutlu L17 슬라이드 80), Zen 3부터는 TAGE(Hot Chips 33 슬라이드 p.7)라는 것은 슬라이드에서 가져왔고 AMD 가이드 본문에는 이름이 없다.
- **BTB가 한 단계가 아니라 여러 단계다**(L0, L1, L2). 작은 것이 빠르고 큰 것이 느리다. L1에서 놓치고 L2에서 맞으면 bubble이 생긴다(Zen 3는 3개, Zen 5는 8개). 위 overriding 구조의 실제 모습이다.
- 수치를 그대로 믿기 전에: 이 표의 항목 수는 구조가 다른 칩끼리 직접 비교하기 어렵다(예: Oryon은 KB, 나머지는 항목 수).

## Phase 3와의 연결

- 먼저 **2비트 카운터 BHT**(PC의 아래 비트로 읽는 표)를 만들고, 같은 프로그램에서 `beq`의 정확도를 센다.
- 그다음 **gshare + BTB**로 확장한다. RTL의 CPI와 ChampSim 같은 성능 모델의 CPI를 같은 설정으로 비교해서 둘의 차이를 확인한다([[03-03_Simulation_Methodology]]).
- 파이프라인 hazard 처리와 이어진다. 분기 오예측의 flush는 [[04-02_Pipelining]]의 control hazard 처리와 같은 일이다.

## 직접 확인할 것 (TODO)

- 이 노트의 개념은 Mutlu 해설 두 개에서만 가져왔다. 교재(Harris 7장, P&H)와 대조하지 않았다.
- Zen 2의 분기 예측 구조 수치(AMD 가이드 56305의 해당 쪽)와 Intel 코어(Golden Cove는 "더 큰 분기 예측 구조"라고만 적혀 있어 수치 없음)는 표에 넣지 못했다.
- gshare가 일반 2단계 전역 예측보다 항상 낫다는 것은 아니다. 정확도 비교는 직접 측정해서 확인한다.
