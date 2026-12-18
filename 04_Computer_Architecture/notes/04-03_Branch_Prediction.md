---
id: 04-03_Branch_Prediction
title: 분기 예측 — 2비트 카운터, 2단계(gshare), 하이브리드, 실제 칩의 수치
type: concept
domain: [fundamentals]
status: draft
related: ["04-02_Pipelining", "04-08_CPU_Microarchitecture_OoO", "04-01_Datapath", "01-03_Sequential_Logic", "03_Automata_To_Hardware_FSM"]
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

<figure style="overflow-x:auto">
<svg style="min-width:600px" viewBox="0 0 720 345" role="img" aria-label="1비트 예측기와 2비트 포화 카운터의 상태 전이도. 1비트는 상태 두 개를 결과대로 오가고, 2비트는 상태 네 개를 T면 오른쪽, N이면 왼쪽으로 한 칸씩 움직이며 양 끝에서 멈춘다">
<defs><marker id="bpA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--fg)"/></marker></defs>
<text x="16" y="22" font-size="13" font-weight="700" fill="var(--fg)">1비트 (last-time) — 상태 = 지난번 결과</text>
<circle cx="250" cy="92" r="30" fill="var(--card)" stroke="var(--mem)" stroke-width="2"/>
<text x="250" y="89" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">0</text>
<text x="250" y="107" text-anchor="middle" font-size="11" fill="var(--sub)">N 예측</text>
<circle cx="470" cy="92" r="30" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/>
<text x="470" y="89" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">1</text>
<text x="470" y="107" text-anchor="middle" font-size="11" fill="var(--sub)">T 예측</text>
<path d="M276,76 Q360,40 444,76" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="360" y="54" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">T</text>
<path d="M444,108 Q360,144 276,108" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="360" y="144" text-anchor="middle" font-size="14" fill="var(--sub)">N</text>
<path d="M223,82 C184,62 184,122 223,102" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="176" y="97" text-anchor="middle" font-size="14" fill="var(--sub)">N</text>
<path d="M497,82 C536,62 536,122 497,102" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="546" y="97" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">T</text>
<line x1="16" y1="168" x2="704" y2="168" stroke="var(--line-2)" stroke-dasharray="4 4"/>
<text x="16" y="194" font-size="13" font-weight="700" fill="var(--fg)">2비트 포화 카운터 — T면 +1, N이면 −1, 양 끝에서 멈춤</text>
<circle cx="120" cy="262" r="32" fill="var(--card)" stroke="var(--mem)" stroke-width="2"/>
<text x="120" y="259" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">00</text>
<text x="120" y="278" text-anchor="middle" font-size="11" fill="var(--sub)">강한 N</text>
<circle cx="280" cy="262" r="32" fill="var(--card)" stroke="var(--mem)" stroke-width="2"/>
<text x="280" y="259" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">01</text>
<text x="280" y="278" text-anchor="middle" font-size="11" fill="var(--sub)">약한 N</text>
<circle cx="440" cy="262" r="32" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/>
<text x="440" y="259" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">10</text>
<text x="440" y="278" text-anchor="middle" font-size="11" fill="var(--sub)">약한 T</text>
<circle cx="600" cy="262" r="32" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/>
<text x="600" y="259" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">11</text>
<text x="600" y="278" text-anchor="middle" font-size="11" fill="var(--sub)">강한 T</text>
<path d="M146,244 Q200,212 254,244" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="200" y="224" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">T</text>
<path d="M306,244 Q360,212 414,244" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="360" y="224" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">T</text>
<path d="M466,244 Q520,212 574,244" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="520" y="224" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">T</text>
<path d="M254,280 Q200,312 146,280" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="200" y="314" text-anchor="middle" font-size="14" fill="var(--sub)">N</text>
<path d="M414,280 Q360,312 306,280" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="360" y="314" text-anchor="middle" font-size="14" fill="var(--sub)">N</text>
<path d="M574,280 Q520,312 466,280" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="520" y="314" text-anchor="middle" font-size="14" fill="var(--sub)">N</text>
<path d="M91,252 C50,232 50,292 91,272" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="42" y="267" text-anchor="middle" font-size="14" fill="var(--sub)">N</text>
<path d="M629,252 C670,232 670,292 629,272" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#bpA)"/>
<text x="678" y="267" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">T</text>
<line x1="360" y1="236" x2="360" y2="290" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<text x="360" y="338" text-anchor="middle" font-size="11" fill="var(--sub)">점선 왼쪽 = N 예측(최상위 비트 0) · 오른쪽 = T 예측(최상위 비트 1)</text>
</svg>
<figcaption class="figcap">그림 — 1비트는 결과 하나에 예측이 바로 뒤집힌다. 2비트는 강한 상태(00, 11)에서 한 번 틀리면 약한 상태로만 물러나고, 연속 두 번 틀려야 예측이 바뀐다.</figcaption>
</figure>

- 두 예측기 모두 출력(예측)이 상태만으로 정해지므로 **Moore FSM**이다([[01-03_Sequential_Logic]]). 2비트 카운터를 계산이론 쪽에서 보면 [[03_Automata_To_Hardware_FSM]].

**상태 전이표와 식**: 상태 $c_1 c_0$, 실제 결과 $t$(taken = 1).

| $c_1 c_0$ | $t=0$ (N) | $t=1$ (T) | 예측 $c_1$ |
|---|---|---|---|
| 00 | 00 | 01 | N |
| 01 | 00 | 10 | N |
| 10 | 01 | 11 | T |
| 11 | 10 | 11 | T |

$$c_1' = \mathrm{MAJ}(c_1,\ c_0,\ t) = c_1 c_0 + c_1 t + c_0 t$$
$$c_0' = \mathrm{MAJ}(c_1,\ \overline{c_0},\ t) = c_1 \overline{c_0} + c_1 t + \overline{c_0}\, t$$
$$\text{예측} = c_1$$

- MAJ는 세 입력 중 둘 이상이 1이면 1을 내는 다수결 함수다. 다음 상태 두 비트가 모두 다수결 게이트 하나로 끝난다. 위 식을 표의 8칸에 넣으면 모두 일치한다.
- 실제 BHT에서는 분기가 해결된 cycle에만 갱신하므로, 위 식의 결과를 `update` 신호로 고른다(update = 0이면 $c' = c$). 플립플롭의 enable 입력이 이 역할을 한다.
- 1비트 예측기는 더 짧다. $S' = t$, 예측 $= S$. 플립플롭 하나가 지난 결과를 들고 있을 뿐이다.

**루프 분기로 돌려 보기**: 4번 도는 루프의 끝 분기는 `T T T N`을 반복한다. 루프를 한 번 이상 돈 뒤의 정상 상태에서 시작한다.

| 실제 결과 | T | T | T | N | T | T | T | N |
|---|---|---|---|---|---|---|---|---|
| 1비트 상태 → 예측 | 0 → N ✗ | 1 → T ✓ | 1 → T ✓ | 1 → T ✗ | 0 → N ✗ | 1 → T ✓ | 1 → T ✓ | 1 → T ✗ |
| 2비트 상태 → 예측 | 10 → T ✓ | 11 → T ✓ | 11 → T ✓ | 11 → T ✗ | 10 → T ✓ | 11 → T ✓ | 11 → T ✓ | 11 → T ✗ |

- 1비트는 루프를 나갈 때(N) 한 번, 다시 들어올 때(N 뒤의 첫 T) 한 번, 반복마다 두 번 틀린다. 정확도 (N-2)/N = 2/4.
- 2비트는 나갈 때 11 → 10으로 물러날 뿐 예측은 여전히 T라서 재진입 때 맞힌다. 반복마다 한 번만 틀린다. 정확도 (N-1)/N = 3/4.
- 한계: `TNTNTN...`처럼 완벽하게 예측 가능한 주기 2 패턴을 못 맞힌다. 강한 상태에서 시작하면 강한 쪽과 약한 쪽을 오가며 **50%**, 약한 상태에서 어긋난 위상으로 시작하면(예: `10`에서 N부터) `10`↔`01`을 오가며 매번 틀려 **0%**다. 카운터는 "얼마나 자주 taken인가"만 기억하고 "어떤 순서로"는 기억하지 못한다. 순서를 기억하려면 이력이 필요하다.
- 구현: 2비트 up/down 카운터에 경계 조건 논리를 붙인 것이다.

```systemverilog
module counter2 (
    input  logic clk, reset,
    input  logic update,                 // 분기가 해결된 cycle에 1
    input  logic taken,                  // 실제 결과
    output logic predict                 // 1 = taken 예측
);
    logic [1:0] c;

    always_ff @(posedge clk)
        if (reset)
            c <= 2'b01;                  // 약한 N에서 시작
        else if (update) begin
            if (taken && c != 2'b11)     // 11에서 멈춤 (포화)
                c <= c + 2'd1;
            else if (!taken && c != 2'b00)   // 00에서 멈춤
                c <= c - 2'd1;
        end

    assign predict = c[1];               // 최상위 비트가 예측
endmodule
```

- `TTTN`을 세 번, 이어서 `NTNT`를 넣으면 예측이 `N T T T / T T T T / T T T T / T N T N`으로 나온다. 첫 반복은 약한 N(`01`)에서 시작해 한 번 더 틀리고, 그 뒤로는 반복마다 N에서만 틀린다. 마지막 `NTNT`는 `10`에서 시작해 네 번 다 틀린다(Icarus Verilog 12, Vivado xsim 2021.1로 확인).
- `c != 2'b11` 조건을 빼면 11에서 +1이 00으로 넘어가 "강한 T"가 "강한 N"으로 뒤집힌다. 위 입력으로 시뮬레이션하면 예측 16개 중 7개가 달라진다.
- 실제 BHT는 이 카운터를 배열로 두고 PC 아래 비트로 하나를 골라 읽고 갱신한다.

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
