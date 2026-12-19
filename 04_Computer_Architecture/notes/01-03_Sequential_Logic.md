---
id: 01-03_Sequential_Logic
title: 순차 논리 회로 — Sequential Logic
type: concept
domain: [fundamentals]
status: draft
related: ["01-02_Combinational_Logic", "04-02_Pipelining", "04-01_Datapath", "04-03_Branch_Prediction", "03_Automata_To_Hardware_FSM"]
source: ["DDCA RISC-V edition Ch.3 (Sequential Logic Design)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch3.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/MIT_6.004_ComputationStructures/lectures/L06_Finite_State_Machines.html", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_DDCA_S2026/해설_KR/L4A_해설.md"]
---

# 순차 논리 회로 — Sequential Logic

## 래치·플립플롭·레지스터

순차회로는 입력과 현재 상태에서 다음 상태·출력을 계산한다. 조합회로에 상태 저장을 더한 모델이다. D latch는 enable이 활성인 동안 D를 통과시키고, 비활성일 때 값을 유지한다. D flip-flop은 지정한 clock edge 주변의 값을 저장한다. 레지스터는 여러 비트를 함께 저장하는 묶음이다. *DDCA RISC-V Ch.3 강의자료*

동기식 회로에서는 `현재 상태 → 조합논리 → 다음 상태`를 clock 경계로 나눈다. reset의 동기/비동기 여부, 활성 극성, 해제 시점도 설계 계약이다. 초기화되지 않은 상태를 시뮬레이터의 0으로 가정하면 실제 회로와 어긋날 수 있다.

### 게이트로 만드는 저장 소자
**SR 래치 — NOR 2개를 엇갈려 연결**
$$Q = \overline{R + \overline{Q}}, \qquad \overline{Q} = \overline{S + Q}$$

| S | R | Q | $\overline{Q}$ | 뜻 |
|---|---|---|---|---|
| 0 | 0 | 이전 Q | 이전 $\overline{Q}$ | 유지 — 두 NOR가 서로의 출력을 붙잡는다 |
| 0 | 1 | 0 | 1 | reset |
| 1 | 0 | 1 | 0 | set |
| 1 | 1 | 0 | 0 | 금지 — Q와 $\overline{Q}$가 같아지고, 동시에 0으로 풀면 어느 쪽으로 갈지 정해지지 않는다 |

```verilog
module sr_latch (
    input  wire s, r,
    output wire q, qn
);
    nor g1 (q,  r, qn);
    nor g2 (qn, s, q);
endmodule
```
- 두 NOR 게이트의 출력이 서로의 입력이 되는 고리를 그대로 연결했다. 시뮬레이터는 이 고리를 값이 안정될 때까지 반복 계산한다.

**D 래치 — SR 래치 앞에 AND 2개**
- $S = D \cdot CLK$, $R = \overline{D} \cdot CLK$. S와 R이 동시에 1이 될 수 없어 금지 상태가 사라진다.
- CLK = 1: 투명 — Q가 D를 그대로 따라간다.
- CLK = 0: 불투명 — 마지막 값을 유지한다.

```verilog
module d_latch (
    input  wire clk, d,
    output reg  q
);
    always @(*)
        if (clk) q = d;            // clk = 0이면 대입이 없어 값을 유지 → 래치
endmodule
```
- `clk = 0`일 때 대입하는 문장이 없다. 그래서 값을 유지해야 하고, 합성 도구는 래치를 만든다. 조합 블록에서 `else`를 빠뜨리면 같은 일이 의도와 상관없이 생긴다.

**D 플립플롭 — D 래치 2개를 반대 클록으로 이음 (master-slave)**
- master 래치는 $\overline{CLK}$로, slave 래치는 CLK로 연다.
- CLK = 0: master가 투명이라 D를 따라가고, slave는 닫혀서 Q를 유지한다.
- CLK가 0 → 1로 바뀌는 순간: master가 닫히며 그때의 D를 붙잡고, slave가 열려 그 값을 Q로 내보낸다.
- 결과: **상승 엣지 순간의 D만** Q로 들어간다. 래치는 레벨(CLK가 1인 동안 내내), 플립플롭은 엣지(바뀌는 순간)로 동작한다.

```verilog
module dff_ms (
    input  wire clk, d,
    output wire q
);
    wire m;
    d_latch master (.clk(~clk), .d(d), .q(m));   // clk = 0일 때 열림
    d_latch slave  (.clk(clk),  .d(m), .q(q));   // clk = 1일 때 열림
endmodule
```
- 래치 두 개를 반대 클록으로 이었을 뿐인데, 시뮬레이션에서 상승 엣지 순간의 D만 Q로 나온다. 실제 설계에서는 플립플롭을 이렇게 손으로 만들지 않고 `always @(posedge clk)`로 쓴다(아래).

**enable·reset 붙이기**
- **enable 플립플롭**: D 앞에 2:1 MUX를 둔다. $D_{FF} = EN \cdot D + \overline{EN} \cdot Q$. enable이 0이면 자기 값을 다시 넣어 유지한다. 클록 선에 AND를 거는 방식(clock gating)은 glitch와 skew 위험이 있어서 따로 검증된 셀로만 한다.
- **동기 reset**: $D_{FF} = \overline{RESET} \cdot D$. 다음 클록 엣지에 0이 된다.
- **비동기 reset**: 래치 내부 노드에 직접 연결해 클록과 무관하게 바로 0으로 만든다. 해제 순간이 클록 엣지와 겹치면 metastability가 생길 수 있어서, 해제는 클록에 맞춰 동기화한다.
- **레지스터**: 같은 CLK를 쓰는 플립플롭 N개를 묶은 것이다.

```verilog
module dff_en_sr (
    input  wire clk, rst, en, d,
    output reg  q
);
    always @(posedge clk)
        if (rst)     q <= 1'b0;    // 동기 reset: 다음 엣지에 0
        else if (en) q <= d;
endmodule

module dff_ar (
    input  wire clk, rst_n, d,
    output reg  q
);
    always @(posedge clk or negedge rst_n)
        if (!rst_n) q <= 1'b0;     // 비동기 reset: rst_n이 0이 되는 즉시 0
        else        q <= d;
endmodule
```
- 비동기 reset은 감지 목록에 `negedge rst_n`을 넣는다. rst_n이 0이 되는 순간 클록 없이 블록이 실행된다.
- 신호 이름 끝의 `_n`은 0일 때 동작(active-low)한다는 관례다.
- N비트 레지스터는 `output reg [N-1:0] q`로 폭만 늘리면 된다.

## FSM (finite state machine)

### 구성: 레지스터 하나 + 조합논리 두 덩어리

- **상태 레지스터**: 현재 상태 S를 k비트로 저장한다. clock edge마다 다음 상태 S′를 받아들인다. k비트면 상태를 최대 $2^k$개 구분한다.
- **다음 상태 논리**: 현재 상태와 입력으로 S′를 계산하는 조합논리.
- **출력 논리**: 출력을 계산하는 조합논리. 무엇을 보고 계산하느냐로 두 종류가 갈린다.
	- **Moore**: 출력 = f(현재 상태). 상태 전이도에서 출력을 동그라미 안에 적는다.
	- **Mealy**: 출력 = f(현재 상태, 입력). 출력을 화살표에 `입력/출력`으로 적는다.
- 상태는 "지금까지 들어온 입력 중 앞으로 필요한 부분의 요약"이다. 입력 이력을 통째로 저장하는 게 아니라, 이후 동작을 가르는 정보만 남긴다.

<figure style="overflow-x:auto">
<svg style="min-width:600px" viewBox="0 0 720 310" role="img" aria-label="Moore FSM과 Mealy FSM의 블록도. 둘 다 다음 상태 논리, 상태 레지스터, 출력 논리로 이루어지고, Mealy만 입력이 출력 논리로 바로 들어간다">
<defs><marker id="seqA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--sub)"/></marker><marker id="seqA2" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--accent)"/></marker></defs>
<text x="16" y="28" font-size="13" font-weight="700" fill="var(--fg)">Moore — 출력 = f(현재 상태)</text>
<text x="16" y="80" font-size="12" fill="var(--sub)">입력</text>
<path d="M16,85 H108" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<rect x="110" y="60" width="150" height="50" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="185" y="90" text-anchor="middle" font-size="13" fill="var(--fg)">다음 상태 논리</text>
<path d="M260,85 H308" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<text x="284" y="78" text-anchor="middle" font-size="12" fill="var(--sub)">S′</text>
<rect x="310" y="60" width="110" height="50" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="365" y="82" text-anchor="middle" font-size="13" fill="var(--fg)">상태 레지스터</text>
<text x="365" y="100" text-anchor="middle" font-size="11" fill="var(--sub)">k비트 · CLK</text>
<path d="M420,85 H478" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<circle cx="445" cy="85" r="3" fill="var(--sub)"/>
<rect x="480" y="60" width="130" height="50" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="545" y="90" text-anchor="middle" font-size="13" fill="var(--fg)">출력 논리</text>
<path d="M610,85 H658" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<text x="664" y="89" font-size="12" fill="var(--sub)">출력</text>
<path d="M445,85 V135 H185 V112" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<text x="315" y="152" text-anchor="middle" font-size="11" fill="var(--sub)">현재 상태 S</text>
<text x="16" y="182" font-size="13" font-weight="700" fill="var(--fg)">Mealy — 출력 = f(현재 상태, 입력)</text>
<text x="330" y="191" font-size="11" fill="var(--accent)">입력이 출력 논리로 바로 간다</text>
<text x="16" y="230" font-size="12" fill="var(--sub)">입력</text>
<path d="M16,235 H108" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<circle cx="80" cy="235" r="3" fill="var(--accent)"/>
<path d="M80,235 V198 H545 V208" fill="none" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#seqA2)"/>
<rect x="110" y="210" width="150" height="50" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="185" y="240" text-anchor="middle" font-size="13" fill="var(--fg)">다음 상태 논리</text>
<path d="M260,235 H308" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<text x="284" y="228" text-anchor="middle" font-size="12" fill="var(--sub)">S′</text>
<rect x="310" y="210" width="110" height="50" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="365" y="232" text-anchor="middle" font-size="13" fill="var(--fg)">상태 레지스터</text>
<text x="365" y="250" text-anchor="middle" font-size="11" fill="var(--sub)">k비트 · CLK</text>
<path d="M420,235 H478" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<circle cx="445" cy="235" r="3" fill="var(--sub)"/>
<rect x="480" y="210" width="130" height="50" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="545" y="240" text-anchor="middle" font-size="13" fill="var(--fg)">출력 논리</text>
<path d="M610,235 H658" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<text x="664" y="239" font-size="12" fill="var(--sub)">출력</text>
<path d="M445,235 V285 H185 V262" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqA)"/>
<text x="315" y="302" text-anchor="middle" font-size="11" fill="var(--sub)">현재 상태 S</text>
</svg>
<figcaption class="figcap">그림 — 두 FSM 모두 상태 레지스터 하나와 조합논리 두 덩어리로 되어 있다. 차이는 입력이 출력 논리로 바로 들어가느냐(아래 강조선) 하나뿐이다.</figcaption>
</figure>

**Moore와 Mealy의 차이가 회로에서 드러나는 곳**

- **반응 시점**: Moore 출력은 상태가 바뀌어야 바뀌므로 입력이 들어온 다음 clock edge 뒤에 나온다. Mealy는 입력이 바뀐 그 cycle 안에 출력이 바뀐다. 같은 일을 하면 Mealy가 한 cycle 빠르다.
- **상태 수**: Mealy는 "지금 들어온 입력"을 출력 계산에 쓸 수 있어서 그만큼 상태에 기억할 것이 줄어든다. 같은 일을 하는 Moore보다 상태가 같거나 적다.
- **타이밍**: Mealy는 입력에서 출력까지 조합 경로가 이어진다. Mealy 출력이 다른 Mealy의 입력으로 들어가면 조합 경로가 FSM 경계를 넘어 길어지고, 서로 물리면 조합 루프가 생길 수 있다. 입력의 glitch도 출력으로 그대로 새어 나간다. Moore 출력은 레지스터 뒤에서만 바뀌어 이런 문제가 없다.

### 설계 절차

1. 입력과 출력을 정한다.
2. 상태 전이도를 그린다.
3. 상태 전이표와 출력표를 쓴다. Moore는 둘을 따로, Mealy는 한 표로 합쳐 쓴다.
4. 상태 인코딩을 고른다.
5. 인코딩한 값으로 두 표를 다시 쓴다.
6. 다음 상태와 출력의 Boolean 식을 구한다.
7. 회로도를 그린다.

전이도가 올바르려면 상태마다 나가는 화살표가 두 조건을 만족해야 한다.

- **서로 겹치지 않는다**: 같은 입력에 화살표가 둘이면 다음 상태가 하나로 정해지지 않는다.
- **모든 입력을 덮는다**: 머무는 경우도 자기 자신으로 가는 화살표로 적는다.

### 예: "직전 두 입력이 11이면 1"

입력 A가 한 cycle에 한 비트씩 들어온다. 직전 두 입력이 모두 1이면 Y=1을 낸다.

<figure style="overflow-x:auto">
<svg style="min-width:600px" viewBox="0 0 760 240" role="img" aria-label="11 검출기의 상태 전이도. 왼쪽 Moore는 상태 세 개(S0, S1, S2)이고 S2에서만 출력 1. 오른쪽 Mealy는 상태 두 개이고 S1에서 1이 들어오는 화살표에서만 출력 1">
<defs><marker id="seqB" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--fg)"/></marker></defs>
<text x="16" y="20" font-size="13" font-weight="700" fill="var(--fg)">Moore — 상태 3개</text>
<text x="20" y="120" font-size="11" fill="var(--sub)">reset</text>
<path d="M20,130 H56" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#seqB)"/>
<circle cx="90" cy="130" r="32" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="90" y="127" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">S0</text>
<text x="90" y="146" text-anchor="middle" font-size="12" fill="var(--sub)">Y=0</text>
<circle cx="240" cy="130" r="32" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="240" y="127" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">S1</text>
<text x="240" y="146" text-anchor="middle" font-size="12" fill="var(--sub)">Y=0</text>
<circle cx="390" cy="130" r="32" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="2"/>
<text x="390" y="127" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">S2</text>
<text x="390" y="146" text-anchor="middle" font-size="12" font-weight="700" fill="var(--accent)">Y=1</text>
<path d="M112,108 Q165,70 216,106" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="165" y="82" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">1</text>
<path d="M262,108 Q315,70 366,106" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="315" y="82" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">1</text>
<path d="M218,152 Q165,190 114,154" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="165" y="186" text-anchor="middle" font-size="14" fill="var(--sub)">0</text>
<path d="M378,160 Q240,250 102,160" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="240" y="222" text-anchor="middle" font-size="14" fill="var(--sub)">0</text>
<path d="M80,100 C62,50 118,50 100,100" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="90" y="52" text-anchor="middle" font-size="14" fill="var(--sub)">0</text>
<path d="M380,100 C362,50 418,50 400,100" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="390" y="52" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">1</text>
<line x1="466" y1="30" x2="466" y2="230" stroke="var(--line-2)" stroke-dasharray="4 4"/>
<text x="486" y="20" font-size="13" font-weight="700" fill="var(--fg)">Mealy — 상태 2개</text>
<text x="490" y="120" font-size="11" fill="var(--sub)">reset</text>
<path d="M490,130 H526" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#seqB)"/>
<circle cx="560" cy="130" r="32" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="560" y="127" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">S0</text>
<text x="560" y="146" text-anchor="middle" font-size="11" fill="var(--sub)">직전 0</text>
<circle cx="690" cy="130" r="32" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="690" y="127" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">S1</text>
<text x="690" y="146" text-anchor="middle" font-size="11" fill="var(--sub)">직전 1</text>
<path d="M582,108 Q625,74 666,106" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="625" y="84" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">1/0</text>
<path d="M668,152 Q625,188 584,154" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="625" y="190" text-anchor="middle" font-size="13" fill="var(--sub)">0/0</text>
<path d="M550,100 C532,50 588,50 570,100" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#seqB)"/>
<text x="560" y="52" text-anchor="middle" font-size="13" fill="var(--sub)">0/0</text>
<path d="M680,100 C662,50 718,50 700,100" fill="none" stroke="var(--accent)" stroke-width="1.8" marker-end="url(#seqB)"/>
<text x="690" y="52" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent)">1/1</text>
</svg>
<figcaption class="figcap">그림 — Moore는 "11을 봤다"를 상태(S2)로 기억해야 해서 상태가 3개다. Mealy는 "직전이 1"인 상태에서 지금 1이 들어오는 화살표 위에서 바로 1을 내므로 상태 2개로 충분하다.</figcaption>
</figure>

**Moore 구현** (인코딩 S0=00, S1=01, S2=10)

| S1 S0 | A | S1′ S0′ | Y |
|---|---|---|---|
| 00 (S0) | 0 | 00 | 0 |
| 00 (S0) | 1 | 01 | 0 |
| 01 (S1) | 0 | 00 | 0 |
| 01 (S1) | 1 | 10 | 0 |
| 10 (S2) | 0 | 00 | 1 |
| 10 (S2) | 1 | 10 | 1 |
| 11 (안 씀) | X | XX | X |

$$S_1' = A\,(S_1 + S_0),\qquad S_0' = A\,\overline{S_1}\,\overline{S_0},\qquad Y = S_1$$

**Mealy 구현** (인코딩 S0=0, S1=1): 상태는 "직전 입력" 1비트다.

$$S' = A,\qquad Y = S\,A$$

플립플롭 하나와 AND 게이트 하나로 끝난다.

**SystemVerilog로 쓰면**: 블록도의 세 부품(상태 레지스터, 다음 상태 논리, 출력 논리)을 블록 하나씩으로 옮긴다.

```systemverilog
module detect11_moore (
    input  logic clk, reset,
    input  logic a,
    output logic y
);
    typedef enum logic [1:0] {S0 = 2'b00, S1 = 2'b01, S2 = 2'b10} state_t;
    state_t state, next;

    // 상태 레지스터
    always_ff @(posedge clk)
        if (reset) state <= S0;
        else       state <= next;

    // 다음 상태 논리 = 상태 전이도
    always_comb
        case (state)
            S0:      if (a) next = S1; else next = S0;
            S1:      if (a) next = S2; else next = S0;
            S2:      if (a) next = S2; else next = S0;
            default: next = S0;          // 안 쓰는 11은 S0로 보낸다
        endcase

    // 출력 논리: 상태만 본다 (Moore)
    assign y = (state == S2);
endmodule
```

```systemverilog
module detect11_mealy (
    input  logic clk, reset,
    input  logic a,
    output logic y
);
    logic prev;                          // 상태 = 직전 입력

    always_ff @(posedge clk)
        if (reset) prev <= 1'b0;
        else       prev <= a;

    assign y = prev & a;                 // 지금 입력 a를 직접 본다 (Mealy)
endmodule
```

- 두 모듈에 아래 표의 입력 `0 1 1 1 0 1 1 0`을 넣고 cycle마다 y를 확인하면, 표의 Moore Y와 Mealy Y가 그대로 나온다(Icarus Verilog 12 `-g2012`, Vivado xsim 2021.1).
- Moore 코드에는 Boolean 식이 없다. 인코딩과 식 정리는 합성 도구가 한다. 사람이 쓰는 것은 상태 전이도 자체다.
- `default`가 안 쓰는 상태의 동작을 정한다. 위 Boolean 식 구현(Y = S1)은 `11`에서 Y=1이 한 cycle 새지만, 이 코드는 `11`에서 `state == S2`가 거짓이라 Y=0이고 바로 S0로 간다. HDL로 쓰면 안 쓰는 상태를 명시적으로 처리할 수 있다.
- 다만 합성 도구는 FSM을 찾아 인코딩을 바꾸면서 도달할 수 없는 상태의 `default`를 지울 수 있다. 오류 복구가 꼭 필요하면 도구의 safe FSM 옵션을 켠다.
- 코딩 규칙(`always_comb`에서 모든 경로에 대입, `<=`와 `=` 구분)은 [[01-05_HDL]].

**같은 입력을 넣어 보면**

| cycle | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| A | 0 | 1 | 1 | 1 | 0 | 1 | 1 | – |
| Moore 상태 | S0 | S0 | S1 | S2 | S2 | S0 | S1 | S2 |
| Moore Y | 0 | 0 | 0 | **1** | **1** | 0 | 0 | **1** |
| Mealy Y | 0 | 0 | **1** | **1** | 0 | 0 | **1** | – |

- 두 번째 1이 들어온 cycle 2에서 Mealy는 바로 1을 내고, Moore는 그 1이 상태에 반영된 cycle 3에야 1을 낸다. 출력 열 전체가 정확히 한 cycle 밀려 있다.

### 상태 인코딩

| 방식 | 상태 n개에 필요한 플립플롭 | 특징 |
|---|---|---|
| binary | $\lceil \log_2 n \rceil$ | 플립플롭이 가장 적다. 다음 상태 논리가 상태 비트 여러 개를 디코딩해야 한다 |
| one-hot | n | 상태마다 비트 하나, 한 번에 하나만 1. 플립플롭은 많지만 식이 짧다 |

위 Moore 검출기를 one-hot(S0=001, S1=010, S2=100)으로 바꾸면 식이 이렇게 읽힌다.

$$S_0' = \overline{A},\qquad S_1' = S_0\,A,\qquad S_2' = (S_1 + S_2)\,A,\qquad Y = S_2$$

- 각 식이 상태 전이도의 "이 상태로 들어오는 화살표 목록"을 그대로 옮긴 모양이다. 상태로 들어오는 화살표마다 AND 항이 하나 생기고, 그 항들을 OR로 묶는다.
- FPGA처럼 플립플롭이 넉넉하고 논리 깊이가 비싼 곳에서 자주 쓴다.

**안 쓰는 상태도 설계 대상이다**

- binary 3상태는 `11`이 남는다. 정상 동작에서는 가지 않지만, 전원 투입 직후나 오류로 들어갈 수 있다.
- 위 식에서 `11`에 들어가면: A=0이면 다음 상태가 00(S0), A=1이면 10(S2)이다. 한 cycle 안에 정상 상태로 돌아온다.
- 그런데 Y = S1이라 `11`에 머무는 그 한 cycle 동안 Y=1이 나간다. 표에서 X(don't care)로 둔 칸이 실제 회로에서는 이런 값이 된다.
- 그래서 reset으로 시작 상태를 확정하고, 안 쓰는 상태가 어디로 가는지 식에서 확인한다.

### 상태 줄이기

**두 상태가 같다(equivalent)**는 다음 두 조건을 모두 만족한다는 뜻이다.

1. 출력이 같다.
2. 모든 입력에 대해 같은 상태(또는 서로 같은 상태)로 간다.

같은 상태끼리는 합쳐도 밖에서 보이는 입출력이 바뀌지 않는다.

- **예**: 11 검출기를 처음에 "직전 두 비트를 그대로 기억"하는 4상태(`00`, `01`, `10`, `11`)로 만들었다고 하자. 출력은 `11`에서만 1이다.
- `00`과 `10`을 비교하면 둘 다 출력 0이다. 0이 들어오면 둘 다 `00`, 1이 들어오면 둘 다 `01`로 간다. 따라서 같은 상태다.
- 이 둘을 합치면 "직전이 0"이라는 상태 하나가 되고, 위의 3상태 Moore가 나온다.
- 이 예는 4→3이라 binary 플립플롭 수(2개)는 그대로다. 그래도 남는 인코딩 `11`이 don't care가 되어 식이 짧아질 여지가 생긴다.
- 상태 수가 $2^k$ 경계를 넘어 줄면(예: 5→4) 플립플롭이 하나 줄어든다. 다음 상태 논리를 ROM 표로 구현한다면 표 크기가 절반이 된다.

### 큰 FSM 나누기 (factoring)

- 상태가 m개인 FSM과 n개인 FSM을 나란히 돌리면, 하나로 합친 FSM으로 볼 때 상태가 최대 m×n개다.
- 거꾸로, 복잡한 FSM은 서로 신호를 주고받는 작은 FSM 여러 개로 나누면 설계하고 검증하기 쉽다. 예를 들어 "모드" FSM이 출력 M을 내고, 본체 FSM은 M을 입력으로 받는다.
- 분기 예측 표(BHT)는 같은 2비트 FSM 수천 개를 나란히 둔 것이다. 분기마다 자기 FSM 하나만 읽고 갱신한다 → [[04-03_Branch_Prediction]].

### 어디에 쓰이나

- **제어 장치**: [[04-01_Datapath]]의 멀티사이클 제어는 명령어 단계(fetch, decode, execute 등)를 상태로 둔 FSM이다.
- **예측기**: 2비트 포화 카운터는 상태 4개짜리 Moore FSM이다. 출력(예측)은 상태의 최상위 비트다 → [[04-03_Branch_Prediction]].
- **프로토콜**: 버스 handshake, 캐시 일관성 프로토콜(MSI 등)의 줄 단위 상태가 FSM이다 → [[05-02_Cache_Coherence]].
- 계산이론에서는 같은 기계를 **유한 오토마타(DFA)**라 부른다. 수학 정의와 회로가 어떻게 일대일로 대응하는지는 [[03_Automata_To_Hardware_FSM]].

## setup·hold와 clock skew

launch clock보다 capture clock이 늦는 시간을 $t_{skew}>0$로 정의하자. jitter·uncertainty를 별도로 제외한 단순 register-to-register 경로는 다음 조건을 만족해야 한다.

$$T\ge t_{pcq}+t_{pd}+t_{setup}-t_{skew}$$
$$t_{ccq}+t_{cd}\ge t_{hold}+t_{skew}$$

<figure>
<svg viewBox="0 0 760 180" role="img" aria-label="레지스터 간 경로에서 clock-to-Q 지연, 조합 경로 지연, setup/hold 여유가 한 클럭 주기 안에 어떻게 배치되는지">
<text x="16" y="18" font-size="11" fill="var(--sub)">한 클럭 주기 T</text>
<path d="M16 26 H740" stroke="var(--sub)" stroke-width="1.1"/>
<line x1="16" y1="26" x2="16" y2="150" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<line x1="740" y1="26" x2="740" y2="150" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<rect x="16" y="50" width="130" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="81" y="71" text-anchor="middle" font-size="9.5" fill="var(--fg)">t_pcq (clk→Q)</text>
<rect x="146" y="50" width="400" height="34" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="346" y="71" text-anchor="middle" font-size="9.5" fill="var(--fg)">t_pd (조합 경로 지연)</text>
<rect x="546" y="50" width="110" height="34" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="601" y="71" text-anchor="middle" font-size="9.5" fill="var(--fg)">t_setup</text>
<rect x="656" y="50" width="84" height="34" fill="var(--sub)" fill-opacity="0.15" stroke="var(--sub)" stroke-dasharray="3 3"/>
<text x="698" y="71" text-anchor="middle" font-size="8.5" fill="var(--sub)">여유</text>
<text x="370" y="105" text-anchor="middle" font-size="10.5" fill="var(--fg)">T ≥ t_pcq + t_pd + t_setup (− skew)</text>
<rect x="16" y="130" width="60" height="26" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="46" y="148" text-anchor="middle" font-size="8.5" fill="var(--fg)">t_ccq</text>
<rect x="76" y="130" width="40" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="96" y="148" text-anchor="middle" font-size="8" fill="var(--fg)">t_cd</text>
<rect x="116" y="130" width="40" height="26" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="136" y="148" text-anchor="middle" font-size="8" fill="var(--fg)">hold</text>
<text x="200" y="148" font-size="9.5" fill="var(--sub)">짧은 경로는 최소 지연이 hold 여유를 먼저 넘겨야 함</text>
</svg>
<figcaption class="figcap">그림 — 긴 경로는 clk→Q·조합지연·setup이 한 주기 안에 들어가야 하고(위), 짧은 경로는 반대로 clk→Q·조합지연 최소값이 hold를 넘어야 한다(아래) — 둘은 서로 다른 제약이라 클럭을 늦춘다고 hold 위반이 풀리지 않는다</figcaption>
</figure>

$t_{pcq}/t_{ccq}$는 clock-to-Q의 최대/최소 지연, $t_{pd}/t_{cd}$는 조합 경로의 최대/최소 지연이다. positive skew는 setup을 돕지만 hold를 어렵게 한다. clock을 느리게 하면 setup 위반은 완화할 수 있지만 같은 edge의 hold 위반은 일반적으로 해결되지 않는다.

**계산 예시** (skew 0)
- setup: $t_{pcq}$ = 40 ps, 가장 긴 조합 경로 $t_{pd}$ = 350 ps, $t_{setup}$ = 30 ps → $T \ge 40 + 350 + 30 = 420$ ps. 최대 클록 주파수 = 1 / 420 ps ≈ 2.38 GHz.
- hold: $t_{ccq}$ = 30 ps, 가장 짧은 조합 경로 $t_{cd}$ = 25 ps, $t_{hold}$ = 70 ps → $30 + 25 = 55 < 70$. 15 ps 모자라서 hold 위반이다.
- hold 위반은 클록을 느리게 해도 고쳐지지 않는다(식에 T가 없다). 짧은 경로에 버퍼를 넣어 $t_{cd}$를 15 ps 이상 늘려야 한다. 칩이 나온 뒤 hold 위반이 발견되면 어떤 클록에서도 동작하지 않는다.

## 비동기 입력과 metastability

setup/hold 구간에 입력이 변하면 출력이 일정 시간 0/1로 정착하지 않을 수 있다. 2단 synchronizer는 단일 비트 제어 신호의 실패 확률을 낮추지만 0으로 만들지는 않는다. 여러 비트 데이터를 각각 2단으로 통과시키면 서로 다른 시점의 비트가 합쳐질 수 있다. 데이터 전달에는 handshake·Gray code·비동기 FIFO 등 적절한 CDC 방식이 필요하다.

[[04-02_Pipelining]]은 상태 경계로 긴 조합 경로를 나눠 주파수를 높이지만, 레지스터 비용과 단계 간 제어가 추가된다.

## 출처
- Harris & Harris, *Digital Design and Computer Architecture: RISC-V Edition* Ch.3(3.2 래치·플립플롭, 3.3 동기 설계, 3.4 FSM, 3.5 타이밍)
- Weste & Harris, *CMOS VLSI Design* 4판 10장(순차 회로)

## TODO(검증 필요)

- 부호를 명시한 skew 예제로 setup/hold 여유를 계산하고 실제 STA 보고서와 대조한다.
- synchronizer의 MTBF는 대상 셀·clock·입력 빈도 값을 확인한 뒤 계산한다.
