---
id: 01-04_Digital_Building_Blocks
title: 디지털 빌딩 블록 — 가산기 · ALU · 메모리 어레이
type: concept
domain: [fundamentals]
status: draft
related: ["01-02_Combinational_Logic", "01-03_Sequential_Logic", "04-01_Datapath"]
source: ["DDCA RISC-V edition Ch.5 (Digital Building Blocks)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch5.pdf"]
---

# 디지털 빌딩 블록 — 가산기 · ALU · 메모리 어레이

## 가산기에서 ALU까지

ripple-carry는 각 비트가 이전 carry를 기다린다. generate $g_i=a_ib_i$, propagate $p_i=a_i\oplus b_i$라 두면 $c_{i+1}=g_i+p_ic_i$다. carry-lookahead는 이를 전개해 carry를 앞서 계산하고, prefix adder는 그룹 연산을 트리로 구성한다. 단순 모델에서 깊이를 줄여도 배선·fanout·면적 비용이 늘 수 있다. *DDCA RISC-V Ch.5 강의자료*

ALU는 덧셈·뺄셈·AND·OR·비교 등의 결과 중 제어 신호로 하나를 선택한다. 뺄셈은 B를 반전하고 carry-in을 1로 해 가산기를 공유할 수 있다. signed less-than을 단순한 뺄셈 결과의 부호만으로 판단하면 overflow에서 틀린다. 필요하다면 `negative XOR overflow`로 보정한다. unsigned 비교는 carry/borrow의 정의를 따라야 한다.

### ALU 설계 — 1비트 조각에서 32비트까지
비트 하나를 처리하는 조각을 만들고 32개를 carry로 잇는다. 각 조각은 AND·OR·전가산기 결과를 모두 계산하고, 결과 MUX가 제어 신호에 따라 하나를 고른다.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="ALU 1비트 조각의 B 반전·AND·OR·전가산기·결과 MUX 구성과, 32개를 이은 32비트 ALU의 플래그 식">
<defs><marker id="alu1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="454" height="268" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="490" y="16" width="294" height="268" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)"><text x="28" y="36">1비트 조각 (i번째 비트)</text><text x="502" y="36">32비트 ALU</text></g>
<g font-size="10" fill="var(--fg)"><text x="28" y="92">a_i</text><text x="28" y="182">b_i</text></g>
<g fill="none" stroke="var(--sub)">
  <path d="M50 88 H206 M206 68 V172 M206 68 H222 M206 112 H222 M206 172 H222"/>
  <path d="M50 178 H66"/>
  <path d="M180 178 H196 M196 84 V216 M196 84 H222 M196 128 H222 M196 216 H222"/>
  <path d="M316 75 H376" marker-end="url(#alu1)"/>
  <path d="M316 119 H376" marker-end="url(#alu1)"/>
  <path d="M346 186 H376" marker-end="url(#alu1)"/>
  <path d="M356 150 H376" marker-end="url(#alu1)"/>
  <path d="M286 252 V234" marker-end="url(#alu1)"/>
  <path d="M346 220 H362 V244" marker-end="url(#alu1)"/>
  <path d="M432 147 H460" marker-end="url(#alu1)"/>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="70" y="160" width="110" height="36" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="125" y="175">B 반전</text><text x="125" y="189" font-size="9" fill="var(--sub)">sub = 1이면 ~b</text>
  <rect x="226" y="58" width="90" height="34" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="271" y="79">AND</text>
  <rect x="226" y="102" width="90" height="34" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="271" y="123">OR</text>
  <rect x="226" y="160" width="120" height="70" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="286" y="190">전가산기</text><text x="286" y="206" font-size="9">s_i, c_i+1</text>
  <rect x="380" y="58" width="52" height="178" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="406" y="144">결과</text><text x="406" y="158">MUX</text>
</g>
<g font-size="9" fill="var(--sub)">
  <text x="406" y="52" text-anchor="middle">ALUControl</text>
  <text x="352" y="146" text-anchor="end">less</text>
  <text x="232" y="266">c_i (아래 비트)</text>
  <text x="340" y="266">c_i+1 → 위 비트</text>
  <text x="438" y="140">r_i</text>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="502" y="52" width="50" height="36" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="527" y="74">비트 31</text>
  <rect x="560" y="52" width="50" height="36" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="585" y="74">비트 30</text>
  <text x="637" y="74" fill="var(--sub)">⋯</text>
  <rect x="664" y="52" width="50" height="36" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="689" y="74">비트 1</text>
  <rect x="722" y="52" width="50" height="36" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="747" y="74">비트 0</text>
</g>
<text x="502" y="108" font-size="9" fill="var(--sub)">carry는 비트 0 → 31 방향, c0 = sub</text>
<path d="M637 112 V130" fill="none" stroke="var(--sub)" marker-end="url(#alu1)"/>
<rect x="502" y="134" width="270" height="138" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<g font-size="10" fill="var(--fg)">
  <text x="514" y="154">N = r31</text>
  <text x="514" y="174">Z = NOR(r31 … r0)</text>
  <text x="514" y="194">C = c32 (덧셈·뺄셈일 때만)</text>
  <text x="514" y="214">V = (a31 = b'31) AND (s31 ≠ a31)</text>
  <text x="514" y="234">SLT = s31 XOR V → 비트 0의 less로</text>
  <text x="514" y="254">SLTU = NOT c32 (A − B에서)</text>
</g>
</svg>
<figcaption class="figcap">그림 — 1비트 조각은 AND·OR·덧셈을 모두 계산하고 결과 MUX가 고른다(b'는 B 반전을 거친 b). 32개를 carry로 이으면 32비트 ALU가 되고, 플래그는 맨 위 비트와 carry에서 나온다</figcaption>
</figure>

**제어 코드 예시** (3비트, 교재마다 번호는 다르다)

| ALUControl | 연산 | sub (B 반전·c0) | 결과 MUX가 고르는 것 |
|---|---|---|---|
| 000 | 더하기 | 0 | 합 |
| 001 | 빼기 | 1 | 합 |
| 010 | AND | 0 | AND |
| 011 | OR | 0 | OR |
| 101 | SLT | 1 | less (비트 0만 SLT 값, 나머지 0) |

**플래그 식**
- **N**(음수): 결과 맨 위 비트.
- **Z**(0): 결과 32비트를 모두 NOR. 분기 `beq`는 A − B의 Z를 본다.
- **C**(carry): 맨 위 carry $c_{32}$. 뺄셈에서 $c_{32}$ = 1이면 빌림이 없었다는 뜻, 즉 부호 없이 A ≥ B다.
- **V**(부호 오버플로): 더하는 두 수(뺄셈이면 A와 반전된 B)의 부호가 같은데 결과 부호가 다를 때다.
- **SLT**(부호 있는 A < B): A − B의 부호 비트만 보면 오버플로 때 틀린다. 그래서 $s_{31} \oplus V$다.
- **SLTU**(부호 없는 A < B): A − B에서 빌림이 생겼는가, 즉 $\overline{c_{32}}$다.

**계산 예시 (4비트로 축소)**
- **5 − 3**: 0101 + 1100 + 1 = 1 0010 → 결과 0010(2), C = 1 → 부호 없이 5 ≥ 3.
- **7 + 1**: 0111 + 0001 = 1000 → 결과 부호 1, 두 입력 부호 0 → V = 1. 4비트 부호 있는 범위(−8~7)를 넘었다.
- **7 < −8 인가 (SLT)**: B = 1000. 7 − (−8) = 0111 + 0111 + 1 = 1111. 부호 비트만 보면 음수라 "작다"로 틀리게 나온다. V = 1이라서 SLT = 1 XOR 1 = **0**(작지 않음)으로 맞게 나온다.
- **같은 비트를 부호 없이 (SLTU)**: B = 1000은 부호 없이 8이다. 위 계산의 $c_4$ = 0이라 SLTU = 1, 즉 7 < 8이다.

**Verilog** — 위 제어 코드 표와 플래그 식을 그대로 옮긴 것이다. 모든 코드는 Icarus Verilog 12로 확인했다. 문법은 [[01-05_HDL]].
```verilog
module alu #(parameter N = 32) (
    input  wire [N-1:0] a, b,
    input  wire [2:0]   op,
    output reg  [N-1:0] y,
    output wire         zero, neg, carry, ovf
);
    wire         sub = (op == 3'b001) || (op == 3'b101);
    wire [N-1:0] bb  = sub ? ~b : b;                     // B 반전
    wire [N:0]   sum = {1'b0, a} + {1'b0, bb} + sub;     // c0 = sub
    assign carry = sum[N];
    assign ovf   = (a[N-1] == bb[N-1]) && (sum[N-1] != a[N-1]);
    always @(*) begin
        case (op)
            3'b000, 3'b001: y = sum[N-1:0];
            3'b010:         y = a & b;
            3'b011:         y = a | b;
            3'b101:         y = {{(N-1){1'b0}}, sum[N-1] ^ ovf};   // SLT
            default:        y = {N{1'bx}};
        endcase
    end
    assign zero = (y == 0);
    assign neg  = y[N-1];
endmodule
```

### 곱셈기 — 부분곱을 더한다
- $n \times n$비트 곱셈은 부분곱 $n$개를 만든다. 부분곱 $i$ = A AND $b_i$를 $i$비트 왼쪽으로 민 것이다. AND 게이트 $n^2$개가 필요하다.
- 배열 곱셈기는 부분곱을 가산기 $n-1$줄로 차례로 더한다. 결과는 $2n$비트다.
- 예: 1011(11) × 0110(6)
	- $b_0$ = 0 → 0000
	- $b_1$ = 1 → 1011을 1비트 민 10110
	- $b_2$ = 1 → 1011을 2비트 민 101100
	- $b_3$ = 0 → 0
	- 합: 10110 + 101100 = 1000010 → 8비트 결과 0100 0010 = 66
- 빠른 곱셈기는 부분곱을 Wallace·Dadda 트리(carry-save 가산기)로 줄인 뒤 마지막에 한 번만 빠른 가산기를 쓴다. 부호 있는 곱셈은 Booth 인코딩으로 부분곱 수를 줄인다.

```verilog
module mul4 (
    input  wire [3:0] a, b,
    output wire [7:0] p
);
    wire [7:0] pp0 = b[0] ? {4'b0, a}       : 8'b0;   // 부분곱: a를 i비트 민 것
    wire [7:0] pp1 = b[1] ? {3'b0, a, 1'b0} : 8'b0;
    wire [7:0] pp2 = b[2] ? {2'b0, a, 2'b0} : 8'b0;
    wire [7:0] pp3 = b[3] ? {1'b0, a, 3'b0} : 8'b0;
    assign p = pp0 + pp1 + pp2 + pp3;
endmodule
```
- 4비트 × 4비트 256가지를 모두 `a * b`와 비교해 맞는 것을 확인했다. 실제 설계에서는 `assign p = a * b;` 한 줄로 쓰고, 합성 도구가 곱셈기 구조를 고른다.

## 시프터·MUX 트리

산술 오른쪽 shift는 부호 비트를 채우고, 논리 오른쪽 shift는 0을 채운다. barrel shifter는 1·2·4·8…비트 이동을 단계별 MUX로 조합한다. $n$비트에서 대략 $\log_2n$단계 선택으로 가변 shift를 구현하지만 면적은 단순 1비트 shifter보다 크다. rotate는 밀려난 비트를 반대쪽으로 되돌린다.

<figure>
<svg viewBox="0 0 760 180" role="img" aria-label="ALU가 가산기·AND·OR 등 여러 연산 결과 중 제어신호로 하나를 고르는 구성과 barrel shifter의 log2(n)단 MUX 구조">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">ALU — 여러 연산 결과 중 선택</text>
<rect x="20" y="28" width="120" height="100" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="80" y="48" text-anchor="middle" font-size="9" fill="var(--fg)">가산기(+/-)</text>
<text x="80" y="66" text-anchor="middle" font-size="9" fill="var(--fg)">AND / OR</text>
<text x="80" y="84" text-anchor="middle" font-size="9" fill="var(--fg)">비교(SLT)</text>
<path d="M140 48 H180 M140 66 H180 M140 84 H180" stroke="var(--sub)" stroke-width="1"/>
<rect x="180" y="40" width="50" height="70" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="205" y="80" text-anchor="middle" font-size="10" fill="var(--fg)">MUX</text>
<text x="205" y="125" text-anchor="middle" font-size="8" fill="var(--sub)">제어신호(op)가 선택</text>
<text x="320" y="18" font-size="11" font-weight="700" fill="var(--fg)">barrel shifter — log2(n)단 MUX로 가변 shift</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="320" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="365" y="47">±1비트?</text>
  <rect x="430" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="475" y="47">±2비트?</text>
  <rect x="540" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="585" y="47">±4비트?</text>
  <rect x="650" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="695" y="47">±8비트?</text>
</g>
<path d="M410 43 H430 M520 43 H540 M630 43 H650" stroke="var(--sub)" stroke-width="1.1"/>
<text x="500" y="75" text-anchor="middle" font-size="9" fill="var(--sub)">각 단은 "이 비트만큼 밀까?"를 1비트 제어로 결정 — n비트면 log2(n)단</text>
</svg>
<figcaption class="figcap">그림 — ALU는 여러 연산을 다 계산해두고 제어신호로 결과만 고른다(왼쪽). barrel shifter는 2의 거듭제곱 단위 shift를 단계별 MUX로 이어 임의 shift량을 만든다(오른쪽)</figcaption>
</figure>

MUX는 결과 선택 외에 bypass·주소·입력 선택에도 쓰인다. 기능 유닛을 공유하면 면적을 줄일 수 있지만 선택 경로가 늘어 임계경로가 길어질 수 있다.

**계산 예시 — 8비트 barrel shifter로 10110011을 왼쪽으로 5비트**
- 시프트량 5 = 101₂ → 4비트 단 켜짐, 2비트 단 꺼짐, 1비트 단 켜짐.
- 4비트 단: 10110011 → 00110000
- 2비트 단: 그대로 00110000
- 1비트 단: 00110000 → 01100000
- 단마다 비트당 2:1 MUX 하나라서 8비트 × 3단 = MUX 24개다.
- 같은 입력을 산술 오른쪽으로 2비트 밀면 부호 비트 1을 채워 11101100, 논리 오른쪽이면 0을 채워 00101100이다.

```verilog
module barrel8 (
    input  wire [7:0] x,
    input  wire [2:0] sh,
    output wire [7:0] y
);
    wire [7:0] s1 = sh[0] ? {x[6:0],  1'b0} : x;     // 1비트 단
    wire [7:0] s2 = sh[1] ? {s1[5:0], 2'b0} : s1;    // 2비트 단
    assign     y  = sh[2] ? {s2[3:0], 4'b0} : s2;    // 4비트 단
endmodule
```
- 오른쪽 시프트는 단마다 `{1'b0, s[7:1]}`처럼 반대로 밀면 되고, 산술 오른쪽은 0 대신 부호 비트를 채운다. 연산자로는 `x >> sh`, `$signed(x) >>> sh`다.

## 순차 빌딩 블록 — 카운터·시프트 레지스터
**카운터**
- N비트 카운터 = N비트 레지스터 + 1을 더하는 가산기. 매 클록 $Q \leftarrow Q + 1$, reset이면 0이다.
- enable을 넣으면 $Q \leftarrow EN\,?\,Q+1 : Q$, 아래로 세는 카운터는 1을 빼는 대신 모든 비트가 1인 값(−1)을 더한다.
- 4비트 카운터는 0000 → 0001 → … → 1111 → 0000으로 돈다(2⁴ = 16개 상태).
- 플립플롭 출력을 다음 플립플롭의 클록으로 쓰는 ripple 카운터는 작지만 비트마다 지연이 쌓여 출력이 동시에 바뀌지 않는다. 동기 설계에서는 모든 비트가 같은 클록을 쓰는 위 구조를 쓴다.

```verilog
module counter #(parameter N = 4) (
    input  wire         clk, rst, en,
    output reg  [N-1:0] q
);
    always @(posedge clk)
        if (rst)     q <= 0;
        else if (en) q <= q + 1'b1;
endmodule
```

**시프트 레지스터**
- **직렬 입력 → 병렬 출력(SIPO)**: 플립플롭 $i$의 D에 플립플롭 $i-1$의 Q를 연결한다. 매 클록 한 비트씩 밀려 들어오고, N클록 뒤 N비트가 병렬로 나온다.
- **병렬 입력 → 직렬 출력(PISO)**: 각 플립플롭 앞에 2:1 MUX를 두고, load = 1이면 병렬 데이터를, 0이면 옆 플립플롭의 값을 받는다.
- 쓰이는 곳: SPI·UART 같은 직렬 통신, 칩 테스트용 scan chain(모든 플립플롭을 한 줄 시프트 레지스터로 이어 값을 넣고 뺀다).

```verilog
module sipo #(parameter N = 8) (
    input  wire         clk, sin,
    output reg  [N-1:0] q
);
    always @(posedge clk)
        q <= {q[N-2:0], sin};
endmodule

module piso #(parameter N = 8) (
    input  wire         clk, load,
    input  wire [N-1:0] d,
    output wire         sout
);
    reg [N-1:0] q;
    always @(posedge clk)
        if (load) q <= d;                  // 병렬로 한 번에 넣고
        else      q <= {q[N-2:0], 1'b0};   // 한 비트씩 밀어 낸다
    assign sout = q[N-1];
endmodule
```
- 10110010을 MSB부터 SIPO에 넣으면 8클록 뒤 그대로 나오고, PISO에 11001010을 넣고 8번 밀면 같은 순서로 나오는 것을 확인했다.

**LFSR — 선형 되먹임 시프트 레지스터**
- 시프트 레지스터의 몇 비트를 XOR해서 다시 맨 앞에 넣는다.
- 4비트, 되먹임 = $Q_3 \oplus Q_2$, 왼쪽으로 밀기, 시작 0001:
	- 0001 → 0010 → 0100 → 1001 → 0011 → 0110 → 1101 → 1010 → 0101 → 1011 → 0111 → 1111 → 1110 → 1100 → 1000 → 0001
	- 0000을 뺀 15개 상태를 모두 돈 뒤 처음으로 돌아온다(최대 주기 $2^4 - 1$).
- 쓰이는 곳: 의사 난수, CRC 계산, 칩 자체 테스트(BIST)의 입력 생성.

```verilog
module lfsr4 (
    input  wire       clk, rst,
    output reg  [3:0] q
);
    always @(posedge clk)
        if (rst) q <= 4'b0001;
        else     q <= {q[2:0], q[3] ^ q[2]};      // 왼쪽으로 밀고 Q3 XOR Q2를 맨 뒤에
endmodule
```

## 레지스터파일과 메모리 어레이

레지스터파일은 주소로 지정한 여러 word를 읽고 쓴다. 2-read/1-write 구조는 명령 하나의 두 피연산자를 읽고 결과 하나를 기록하기에 맞는다. 읽기 포트가 늘면 단순 저장 비트 수 이상으로 선택·배선 비용이 커진다. 같은 주소를 읽고 쓰는 경우의 old/new data 동작도 정해야 한다. RISC-V의 x0 읽기=0·쓰기 무시는 ISA를 지키도록 별도 제어한다.

### 레지스터 파일 설계 — 32개 × 32비트, 읽기 2·쓰기 1
<figure>
<svg viewBox="0 0 800 250" role="img" aria-label="레지스터 파일: 쓰기 주소를 디코더로 풀어 WE와 AND한 enable로 레지스터 하나만 쓰고, 읽기는 32:1 MUX 두 개가 고른다">
<defs><marker id="rf2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<g font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)"><text x="20" y="22">쓰기 포트</text><text x="500" y="22">읽기 포트 2개</text></g>
<g font-size="10" fill="var(--fg)"><text x="20" y="69">WA[4:0]</text><text x="20" y="124">WE</text></g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="74" y="44" width="96" height="44" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="122" y="63">5→32</text><text x="122" y="78">디코더</text>
  <rect x="200" y="44" width="70" height="136" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="235" y="106">AND</text><text x="235" y="121" font-size="9">× 32</text>
  <rect x="300" y="32" width="128" height="24" rx="4" fill="var(--inset)" stroke="var(--line-2)" stroke-dasharray="4 3"/><text x="364" y="48" font-size="9.5">x0 = 0 (쓰기 무시)</text>
  <rect x="300" y="62" width="128" height="24" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="364" y="78">x1</text>
  <rect x="300" y="92" width="128" height="24" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="364" y="108">x2</text>
  <text x="364" y="136" fill="var(--sub)">⋮</text>
  <rect x="300" y="152" width="128" height="24" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="364" y="168">x31</text>
  <rect x="500" y="34" width="70" height="66" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="535" y="62">32:1 MUX</text><text x="535" y="78" font-size="9">RA1이 선택</text>
  <rect x="500" y="122" width="70" height="66" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="535" y="150">32:1 MUX</text><text x="535" y="166" font-size="9">RA2가 선택</text>
</g>
<g fill="none" stroke="var(--sub)">
  <path d="M68 66 H72" marker-end="url(#rf2)"/>
  <path d="M170 66 H196" marker-end="url(#rf2)"/>
  <path d="M44 120 H196" marker-end="url(#rf2)"/>
  <path d="M270 74 H296" marker-end="url(#rf2)"/>
  <path d="M270 104 H296" marker-end="url(#rf2)"/>
  <path d="M270 164 H296" marker-end="url(#rf2)"/>
  <path d="M428 44 H460 M428 74 H460 M428 104 H460 M428 164 H460 M460 44 V164"/>
  <path d="M460 67 H496" marker-end="url(#rf2)"/>
  <path d="M460 155 H496" marker-end="url(#rf2)"/>
  <path d="M570 67 H606" marker-end="url(#rf2)"/>
  <path d="M570 155 H606" marker-end="url(#rf2)"/>
  <path d="M364 214 V180" marker-end="url(#rf2)"/>
</g>
<g font-size="10" fill="var(--fg)"><text x="612" y="71">RD1</text><text x="612" y="159">RD2</text></g>
<text x="300" y="228" font-size="9" fill="var(--sub)">WD[31:0] — 모든 레지스터 입력에 연결, enable 켜진 하나만 클록 엣지에 저장</text>
</svg>
<figcaption class="figcap">그림 — 쓰기는 주소를 디코더로 풀고 WE와 AND해 레지스터 하나의 enable만 켠다. 읽기는 레지스터 32개 출력 중 하나를 32:1 MUX 두 개가 각각 고른다</figcaption>
</figure>

- **저장**: 레지스터 하나 = enable 달린 플립플롭 32개. 전체 1,024개다.
- **쓰기**: 쓰기 주소 WA를 5→32 디코더로 풀어 one-hot을 만들고, 쓰기 허용 WE와 AND해 레지스터 하나의 enable만 켠다. 데이터 WD는 모든 레지스터에 연결돼 있고, enable이 켜진 하나만 클록 엣지에 값을 받는다.
- **읽기**: 32비트짜리 32:1 MUX 두 개가 각각 RA1·RA2로 레지스터 하나를 고른다. 읽기는 조합 회로라 주소가 바뀌면 바로 출력이 바뀐다.
- **x0**: 저장 소자 없이 0에 묶고, 쓰기 enable을 만들지 않는다.
- **같은 사이클에 같은 레지스터를 쓰고 읽으면**: 쓰기는 클록 엣지에 일어나므로 그 사이클의 읽기는 옛 값을 본다. 5단계 파이프라인은 레지스터 파일을 반 사이클 앞에서 쓰고 뒤에서 읽게 만들거나, forwarding으로 새 값을 넘긴다.
- **포트 비용**: 읽기 포트 하나는 MUX 한 벌이다. 슈퍼스칼라처럼 포트가 늘면 MUX와 배선이 포트 수에 비례해 늘어서, 큰 레지스터 파일은 플립플롭 대신 다중 포트 SRAM 셀로 만든다.

```verilog
module regfile (
    input  wire        clk, we,
    input  wire [4:0]  ra1, ra2, wa,
    input  wire [31:0] wd,
    output wire [31:0] rd1, rd2
);
    reg [31:0] r [0:31];
    always @(posedge clk)
        if (we && wa != 5'd0) r[wa] <= wd;        // 쓰기: 클록 엣지, x0 제외
    assign rd1 = (ra1 == 5'd0) ? 32'd0 : r[ra1];  // 읽기: 조합, x0은 항상 0
    assign rd2 = (ra2 == 5'd0) ? 32'd0 : r[ra2];
endmodule
```

### 메모리 셀 — SRAM과 DRAM
- SRAM: 전원이 있는 동안 상태를 유지하는 셀·wordline·bitline·sense amplifier로 구성하며 refresh가 필요 없다.
- DRAM: 전하로 정보를 저장하고 refresh·sense/restore가 필요하다. SRAM과 접근·밀도 특성이 다르다.
- flip-flop 배열: 작은 구조를 만들기 쉽지만 큰 메모리에서는 전용 array보다 비용이 클 수 있다.

주소 decoder가 wordline을 고르고 bitline이 데이터를 전달한다. SRAM/DRAM을 구분하는 것은 저장 방식이며, 포트 수·읽기 지연·bus 폭은 별도의 인터페이스 조건이다. FPGA에서 추론된 메모리가 실제로 BRAM인지 분산 RAM인지도 확인해야 한다.

<figure>
<svg viewBox="0 0 800 262" role="img" aria-label="SRAM 6T 셀(교차 연결 인버터 2개와 접근 트랜지스터 2개)과 DRAM 1T1C 셀(접근 트랜지스터 1개와 저장 커패시터, 센스 앰프)">
<defs><marker id="mc1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="376" height="232" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="408" y="16" width="376" height="232" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)"><text x="28" y="36">SRAM 6T 셀</text><text x="420" y="36">DRAM 1T1C 셀</text></g>
<g fill="none" stroke="var(--fg)" stroke-width="1.4">
  <path d="M60 55 V214 M340 55 V214"/>
  <path d="M80 66 H320"/>
  <path d="M60 125 H80 M124 125 H140 M140 108 V166 M140 108 H150 M140 166 H150 M250 108 H260 M250 166 H260 M260 108 V166 M260 125 H276 M320 125 H340"/>
  <path d="M102 66 V110 M298 66 V110"/>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <text x="60" y="51">BL</text><text x="340" y="51">BL̄</text><text x="200" y="60">WL (워드라인)</text>
  <rect x="80" y="110" width="44" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="102" y="129">M5</text>
  <rect x="276" y="110" width="44" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="298" y="129">M6</text>
  <rect x="150" y="94" width="100" height="28" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="200" y="112">인버터 → </text>
  <rect x="150" y="152" width="100" height="28" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="200" y="170">← 인버터</text>
  <text x="140" y="192">Q</text><text x="260" y="192">Q̄</text>
</g>
<text x="28" y="226" font-size="9" fill="var(--sub)">인버터 2개가 서로를 붙잡아 1비트 유지 · 트랜지스터 6개</text>
<g fill="none" stroke="var(--fg)" stroke-width="1.4">
  <path d="M470 55 V196"/>
  <path d="M490 72 H760"/>
  <path d="M470 111 H490 M540 111 H580 V130 M566 130 H594 M566 138 H594 M580 138 V156 M570 156 H590 M574 160 H586 M578 164 H582"/>
  <path d="M515 72 V96"/>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <text x="470" y="51">BL</text><text x="640" y="66">WL</text>
  <rect x="490" y="96" width="50" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="515" y="115">M</text>
  <rect x="430" y="196" width="80" height="28" rx="4" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/><text x="470" y="214">센스 앰프</text>
</g>
<g font-size="9" fill="var(--sub)"><text x="604" y="138">Cs — 전하로 1비트 저장</text><text x="520" y="214">BL을 VDD/2로 프리차지한 뒤 차이를 증폭</text></g>
<text x="420" y="240" font-size="9" fill="var(--sub)">읽으면 전하가 퍼져 지워지므로 센스 앰프가 다시 써 넣는다 · 트랜지스터 1개</text>
</svg>
<figcaption class="figcap">그림 — SRAM 셀은 인버터 2개(트랜지스터 4개)가 값을 서로 붙잡고, 워드라인이 켜지면 M5·M6가 비트라인 쌍과 연결한다. DRAM 셀은 트랜지스터 1개와 커패시터 1개뿐이라 작지만, 전하가 새고 읽으면 지워진다</figcaption>
</figure>

### SRAM 6T 셀 설계
- **구성**: 인버터 2개를 고리로 연결(M1–M4)해 Q와 Q̄에 서로 반대 값을 붙잡아 둔다. 접근 트랜지스터 M5·M6가 워드라인(WL)이 켜졌을 때만 Q·Q̄를 비트라인 쌍 BL·BL̄에 연결한다.
- **읽기**:
	1. BL·BL̄를 둘 다 VDD로 충전해 둔다(precharge).
	2. WL을 켠다.
	3. 0을 저장한 쪽이 자기 비트라인을 조금 끌어내린다.
	4. 센스 앰프가 두 비트라인의 작은 차이를 0/1로 증폭한다. 셀 값은 그대로 남는다.
- **쓰기**: 쓰기 드라이버가 BL·BL̄를 새 값(한쪽 VDD, 한쪽 0)으로 세게 몰고 WL을 켠다. 접근 트랜지스터가 인버터를 이겨서 값이 뒤집힌다.
- **크기 조건**: 읽을 때 값이 뒤집히지 않으려면 풀다운(M1·M2)이 접근 트랜지스터보다 강해야 하고, 쓸 때 뒤집히려면 접근 트랜지스터가 풀업(M3·M4)보다 강해야 한다.
- 전원이 있는 한 값이 유지돼 refresh가 필요 없다. 캐시와 레지스터 파일(다중 포트 셀)에 쓴다.

### DRAM 1T1C 셀 설계
- **구성**: 접근 트랜지스터 1개와 저장 커패시터 $C_s$ 1개. 커패시터에 전하가 있으면 1, 없으면 0이다.
- **읽기**:
	1. 비트라인을 $V_{DD}/2$로 충전해 둔다.
	2. WL을 켜면 셀 커패시터와 비트라인 커패시턴스 $C_b$가 전하를 나눈다(charge sharing). 비트라인 전압이 조금 변한다.
	$$\Delta V = \left(V_{cell} - \tfrac{V_{DD}}{2}\right)\frac{C_s}{C_s + C_b}$$
	3. $C_b$가 $C_s$보다 훨씬 커서 $\Delta V$는 작다. 센스 앰프가 기준($V_{DD}/2$)과 비교해 0/1로 증폭한다.
	4. 읽는 순간 셀 전하가 퍼져 값이 지워진다(파괴적 읽기). 증폭된 값이 비트라인에 남아 있는 동안 셀에 다시 써 넣는다(restore).
- **쓰기**: 비트라인을 새 값으로 몰고 WL을 켜서 커패시터를 충전·방전한다.
- **refresh**: 커패시터 전하는 새어 나간다. 모든 행을 정해진 주기(DDR4 기본 64 ms) 안에 한 번씩 읽고 다시 써야 한다.
- **행 단위 동작**: WL 하나가 한 행 전체 셀을 한꺼번에 연다. 그 행의 센스 앰프들이 곧 row buffer다. 칩·뱅크·row buffer 단위 조직과 ACT·READ·PRE 명령 흐름은 DRAM 구조 노트에서 이어진다.

| | SRAM | DRAM |
|---|---|---|
| 셀당 소자 | 트랜지스터 6개 | 트랜지스터 1개 + 커패시터 1개 |
| 저장 방식 | 인버터 고리가 붙잡음 | 커패시터 전하 |
| 읽기 | 값 유지 | 값이 지워져서 다시 써야 함 |
| refresh | 필요 없음 | 주기적으로 필요 |
| 밀도·비트당 비용 | 낮음·비쌈 | 높음·쌈 |
| 접근 시간 | 짧음 | 김 |
| 쓰이는 곳 | 캐시, 레지스터 파일 | 주메모리(DDR·LPDDR·HBM) |

## 논리 어레이 — ROM·PLA·FPGA
**ROM으로 논리 함수 만들기**
- 주소 = 입력, 저장된 데이터 = 출력이면 ROM 하나가 진리표 그 자체다. $k$입력·$m$출력 함수는 $2^k 	imes m$비트 ROM이다.
- 예: 2입력 XOR는 4 × 1비트 ROM에 주소 00·01·10·11 순서로 0·1·1·0을 저장한다.

```verilog
module rom_xor (
    input  wire [1:0] addr,
    output wire       y
);
    reg rom [0:3];
    initial begin rom[0] = 1'b0; rom[1] = 1'b1; rom[2] = 1'b1; rom[3] = 1'b0; end
    assign y = rom[addr];
endmodule
```
- `initial`로 넣은 내용은 FPGA에서는 비트스트림에 들어가 ROM 초깃값이 된다. 큰 ROM은 `$readmemh("file.hex", rom);`로 파일에서 읽는다.
- 입력이 늘면 ROM 크기가 $2^k$로 커진다.

**PLA**
- AND 평면 + OR 평면. AND 평면에서 필요한 곱항만 만들고, OR 평면에서 출력마다 그 곱항을 골라 더한다.
- SOP 식을 그대로 옮긴다. 여러 출력이 곱항을 나눠 쓸 수 있어 ROM보다 작다.

**FPGA**
- **LUT**: $k$입력 LUT = $2^k$비트 SRAM + MUX. 입력이 MUX의 선택 신호가 되어 SRAM에 저장된 진리표 한 칸을 고른다. 6입력 LUT는 64비트를 저장한다.
- **논리 블록**: LUT + 플립플롭 + carry 체인. 플립플롭을 쓸지 건너뛸지도 설정 비트로 정한다.
- **배선**: 블록 사이 스위치도 설정 비트로 연결한다. 전원을 켤 때 비트스트림을 읽어 LUT·배선 SRAM을 채운다.
- 같은 로직을 ASIC으로 만들 때보다 크고 느리지만, 다시 설정할 수 있다. 구조와 활용은 FPGA 노트에서 이어진다.

## 데이터패스와 연결

[[01-02_Combinational_Logic]]의 선택·덧셈과 [[01-03_Sequential_Logic]]의 상태를 결합한 블록들이 [[04-01_Datapath]]을 만든다.

- 같은 ALU·곱셈기를 레인 여러 개로 복제하면 GPU의 CUDA 코어가 된다([[07-05_CUDA_Core_Design]]).
- 곱셈기를 저정밀로 줄이고 내적 트리로 묶으면 텐서코어가 된다([[07-06_Tensor_Core_Design]]).

## 출처
- Harris & Harris, *Digital Design and Computer Architecture: RISC-V Edition* Ch.5(가산기·ALU·시프터·곱셈기·메모리 어레이·레지스터 파일)
- Patterson & Hennessy, *Computer Organization and Design RISC-V Edition* 부록 A(ALU 1비트 조각과 플래그), 3.3(곱셈)
- Weste & Harris, *CMOS VLSI Design* 4판 11장(데이터패스), 12장(SRAM·DRAM 셀과 어레이, PLA)
- Harris & Harris, DDCA RISC-V Edition 5.4(카운터·시프트 레지스터), 5.5(메모리 어레이·ROM), 5.6(논리 어레이 — PLA·FPGA)
- JEDEC DDR4 SDRAM 표준(JESD79-4) — refresh 주기

## TODO(검증 필요)

- 같은 폭의 ripple/prefix adder를 동일 라이브러리·제약으로 합성해 면적·지연을 비교한다.
- 레지스터파일의 read-during-write 의미와 포트 증가 비용을 실제 구현으로 확인한다.
