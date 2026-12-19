---
id: 01-02_Combinational_Logic
title: 조합 논리 회로 — Combinational Logic
type: concept
domain: [fundamentals]
status: draft
related: ["01-01_Number_Systems_Boolean_Algebra", "14-03_CMOS_Gates", "01-04_Digital_Building_Blocks"]
source: ["DDCA RISC-V edition Ch.2 (Combinational Logic Design)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch2.pdf"]
---

# 조합 논리 회로 — Combinational Logic

## 현재 입력으로 결정되는 출력

조합회로는 저장된 과거 상태 없이 현재 입력의 논리함수를 계산한다. 실제 출력은 즉시 바뀌지 않고 게이트·배선 지연 후 안정된다. 피드백으로 상태를 저장하는 회로는 이 모델 밖이다. *DDCA RISC-V Ch.2 강의자료*

## 최소화와 카르노맵

진리표의 1인 행을 AND 항으로 만들면 sum-of-products를 얻는다. 카르노맵은 인접 칸이 한 비트만 다르도록 Gray code 순서로 배치하고, $1,2,4,8,\ldots$개 칸을 직사각형으로 묶어 변하는 변수를 제거한다. 가장자리도 서로 인접한다. don't-care는 실제로 발생하지 않거나 결과가 무관하다는 근거가 있을 때만 0/1 중 유리하게 사용한다.

예를 들어 $F(A,B,C)=\Sigma m(1,3,5,7)$은 네 행 모두 C=1이므로 $F=C$다. 최소화 뒤에는 모든 가능한 입력에서 원래 진리표와 같은지 확인한다. 식의 항 수가 작아도 물리 배선과 fanout 때문에 더 느릴 수 있다.

### 4변수 카르노맵 풀이
**예 1 — $F(A,B,C,D) = \Sigma m(0,2,5,7,8,10,13,15)$**

| AB \ CD | 00 | 01 | 11 | 10 |
|---|---|---|---|---|
| **00** | 1 (m0) | 0 | 0 | 1 (m2) |
| **01** | 0 | 1 (m5) | 1 (m7) | 0 |
| **11** | 0 | 1 (m13) | 1 (m15) | 0 |
| **10** | 1 (m8) | 0 | 0 | 1 (m10) |

- 행·열 순서가 00, 01, 11, 10인 이유: 이웃한 칸끼리 한 비트만 다르게 하려고(Gray code).
- 네 모서리 m0·m2·m8·m10은 가장자리가 이어져 있어서 한 묶음이다. 네 칸 모두 B = 0, D = 0 → $\overline{B}\,\overline{D}$
- 가운데 m5·m7·m13·m15는 B = 1, D = 1 → $BD$
- 결과: $F = \overline{B}\,\overline{D} + BD = \overline{B \oplus D}$. minterm 8개짜리 식이 XNOR 하나가 됐다.

**예 2 — don't care 쓰기: $F = \Sigma m(1,3,7,11,15) + d(0,2,5)$**
- m3·m7·m11·m15는 C = 1, D = 1 → $CD$
- m1을 덮으려면 m0·m2(don't care)를 1로 쳐서 m0·m1·m2·m3 네 칸을 묶는다 → $\overline{A}\,\overline{B}$
- m5(don't care)는 묶어도 이득이 없으니 0으로 둔다.
- 결과: $F = CD + \overline{A}\,\overline{B}$. don't care를 쓰지 않으면 m1을 $\overline{A}\,\overline{B}D$(두 칸 묶음)로 덮어야 해서 항이 커진다.

### X와 Z, 3상태 버퍼
- **X**: 값을 모름. 두 출력이 같은 선을 반대 값으로 동시에 몰 때(contention), 초기화되지 않은 플립플롭, 시뮬레이션에서 don't care를 뜻한다. 실제 회로의 contention은 큰 전류가 흘러 위험하다.
- **Z**: 높은 임피던스. 아무도 선을 몰지 않아 떠 있는 상태다.
- **3상태 버퍼**: enable E = 1이면 Y = A, E = 0이면 Y = Z.
- **공유 버스**: 여러 장치의 출력을 3상태 버퍼로 한 선에 묶고, 한 번에 하나의 enable만 켠다. 둘 이상 켜면 contention(X)이다. 칩 안에서는 3상태 버스 대신 MUX를 주로 쓴다.

```verilog
module tristate (
    input  wire a, en,
    output wire y
);
    assign y = en ? a : 1'bz;
endmodule
```
- `1'bz`가 Z 값이다.

## 선택·해독·부호화

- 2:1 MUX: $Y=\overline SD_0+SD_1$. select가 데이터 경로를 고른다.
- $n$→$2^n$ decoder: 이진 입력을 one-hot 출력으로 바꾼다. enable·출력 극성은 구현 조건이다.
- encoder: one-hot 입력의 번호를 만든다. 여러 입력이 동시에 켜질 수 있으면 priority encoder 등 우선순위 규칙이 필요하다.

MUX를 직렬로 길게 연결하는 것과 균형 트리로 만드는 것은 논리는 같아도 지연이 다르다. decoder+OR 또는 MUX로 임의의 작은 진리표를 구현할 수 있다.

### 게이트로 설계하기

코드는 모두 Verilog-2001이고, Icarus Verilog 12에서 모든 입력 조합을 기준 식과 비교해 확인했다. 문법은 [[01-05_HDL]].
**2:1 MUX** — NOT 1개, AND 2개, OR 1개.
$$Y = \overline{S}\,D_0 + S\,D_1$$

```verilog
module mux2 (
    input  wire d0, d1, s,
    output wire y
);
    assign y = (~s & d0) | (s & d1);       // = s ? d1 : d0
endmodule

module mux2_gates (
    input  wire d0, d1, s,
    output wire y
);
    wire sn, a0, a1;
    not g0 (sn, s);
    and g1 (a0, sn, d0);
    and g2 (a1, s,  d1);
    or  g3 (y,  a0, a1);
endmodule
```
- `not`·`and`·`or`는 Verilog에 내장된 게이트(primitive)다. 첫 칸이 출력이다. 게이트 하나하나를 손으로 잇는 구조적 기술이고, 위의 `assign` 한 줄과 같은 회로다.

**4:1 MUX** — 선택 비트 2개($S_1S_0$).
- 식으로 쓰면 $Y = \overline{S_1}\,\overline{S_0}D_0 + \overline{S_1}S_0D_1 + S_1\overline{S_0}D_2 + S_1S_0D_3$이다. 2→4 디코더 + AND 4개 + OR 1개다.
- 2:1 MUX 3개로 트리를 만들어도 된다. 1단은 $S_0$로 $(D_0,D_1)$·$(D_2,D_3)$에서 하나씩 고르고, 2단은 $S_1$으로 둘 중 하나를 고른다. $2^n$:1 MUX는 2:1 MUX $2^n-1$개, $n$단이다.

```verilog
module mux4 #(parameter W = 1) (
    input  wire [W-1:0] d0, d1, d2, d3,
    input  wire [1:0]   s,
    output reg  [W-1:0] y
);
    always @(*)
        case (s)
            2'd0:    y = d0;
            2'd1:    y = d1;
            2'd2:    y = d2;
            default: y = d3;
        endcase
endmodule

module mux4_tree (
    input  wire       d0, d1, d2, d3,
    input  wire [1:0] s,
    output wire       y
);
    wire lo, hi;
    mux2 m0 (.d0(d0), .d1(d1), .s(s[0]), .y(lo));
    mux2 m1 (.d0(d2), .d1(d3), .s(s[0]), .y(hi));
    mux2 m2 (.d0(lo), .d1(hi), .s(s[1]), .y(y));
endmodule
```
- `case`로 쓴 `mux4`와 2:1 MUX 3개를 이은 `mux4_tree`는 같은 진리표를 만든다. 합성 도구는 `case`를 보고 MUX 트리를 스스로 만든다.

**2→4 디코더**
| $A_1$ | $A_0$ | $Y_3$ | $Y_2$ | $Y_1$ | $Y_0$ |
|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 1 |
| 0 | 1 | 0 | 0 | 1 | 0 |
| 1 | 0 | 0 | 1 | 0 | 0 |
| 1 | 1 | 1 | 0 | 0 | 0 |

- $Y_0=\overline{A_1}\,\overline{A_0}$, $Y_1=\overline{A_1}A_0$, $Y_2=A_1\overline{A_0}$, $Y_3=A_1A_0$. 출력 하나가 최소항 하나다.
- enable을 넣으면 네 AND에 입력이 하나씩 더 붙는다. 레지스터 파일의 쓰기 주소 해독이 이 구조다.

```verilog
module dec2to4 (
    input  wire [1:0] a,
    input  wire       en,
    output wire [3:0] y
);
    assign y[0] = en & ~a[1] & ~a[0];
    assign y[1] = en & ~a[1] &  a[0];
    assign y[2] = en &  a[1] & ~a[0];
    assign y[3] = en &  a[1] &  a[0];
endmodule
```
- 한 줄로 `assign y = en ? (4'b0001 << a) : 4'b0000;`라고 써도 같은 회로가 된다.

**4→2 우선순위 인코더** (입력 $I_3$가 가장 높음, $V$ = 입력이 하나라도 있음)
- $Y_1 = I_3 + I_2$
- $Y_0 = I_3 + \overline{I_2}\,I_1$
- $V = I_3 + I_2 + I_1 + I_0$

```verilog
module prio_enc4 (
    input  wire [3:0] i,
    output wire [1:0] y,
    output wire       v
);
    assign y[1] = i[3] | i[2];
    assign y[0] = i[3] | (~i[2] & i[1]);
    assign v    = |i;
endmodule
```
- `|i`는 축약 OR(모든 비트를 OR)다.

**비교기**
- **같은지 비교**: 비트마다 XNOR로 같은지 보고 전부 AND한다. $EQ = \prod_i \overline{A_i \oplus B_i}$
- **크기 비교**: $A - B$를 계산해 부호(부호 있는 수)나 carry(부호 없는 수)를 본다. ALU의 SLT·SLTU가 이 방식이다([[01-04_Digital_Building_Blocks]]).

```verilog
module cmp #(parameter N = 4) (
    input  wire [N-1:0] a, b,
    output wire         eq, lt_u, lt_s
);
    assign eq   = &(~(a ^ b));               // 비트마다 XNOR → 전부 AND
    assign lt_u = a < b;                     // 부호 없는 비교
    assign lt_s = $signed(a) < $signed(b);   // 2의 보수 비교
endmodule
```
- `$signed()`는 같은 비트를 2의 보수로 해석하게 한다. 4비트 1000은 부호 없이 8, 부호 있게 −8이다.

## 가산기

half adder는 $S=A\oplus B$, $C=AB$다. full adder는 carry-in까지 더한다.

$$S=A\oplus B\oplus C_{in}$$
$$C_{out}=AB+AC_{in}+BC_{in}$$

<figure>
<svg viewBox="0 0 760 170" role="img" aria-label="full adder 1개의 내부 게이트 구성과 이를 비트별로 이어붙인 ripple-carry 가산기의 carry 전파 지연">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">full adder 1개</text>
<rect x="20" y="28" width="140" height="80" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="90" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">A, B, Cin →</text>
<text x="90" y="70" text-anchor="middle" font-size="9.5" fill="var(--fg)">S = A⊕B⊕Cin</text>
<text x="90" y="88" text-anchor="middle" font-size="9.5" fill="var(--fg)">Cout = AB+ACin+BCin</text>
<text x="220" y="18" font-size="11" font-weight="700" fill="var(--fg)">4비트 ripple-carry — carry가 순서대로 전파</text>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="220" y="28" width="100" height="60" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="270" y="62">FA0</text>
  <rect x="340" y="28" width="100" height="60" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="390" y="62">FA1</text>
  <rect x="460" y="28" width="100" height="60" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="510" y="62">FA2</text>
  <rect x="580" y="28" width="100" height="60" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="630" y="62">FA3</text>
</g>
<path d="M320 58 H340 M440 58 H460 M560 58 H580" stroke="var(--mem)" stroke-width="1.6"/>
<text x="330" y="48" text-anchor="middle" font-size="8" fill="var(--mem)">c1</text>
<text x="450" y="48" text-anchor="middle" font-size="8" fill="var(--mem)">c2</text>
<text x="570" y="48" text-anchor="middle" font-size="8" fill="var(--mem)">c3</text>
<text x="450" y="130" text-anchor="middle" font-size="9" fill="var(--sub)">FA3의 S·Cout은 FA0의 carry가 끝까지 전파된 뒤에야 확정 — 폭이 늘수록 임계경로가 길어진다</text>
</svg>
<figcaption class="figcap">그림 — full adder 1개(왼쪽)와 이를 4개 이어붙인 ripple-carry(오른쪽). 각 단은 바로 앞 단의 carry를 기다려야 해서 전체 지연이 비트 수에 비례해 늘어난다</figcaption>
</figure>

full adder를 비트별로 이어 붙인 ripple-carry는 하위 carry를 기다려야 한다. 더 빠른 carry 구조와 ALU 결합은 [[01-04_Digital_Building_Blocks]]에서 다룬다.

### full adder를 게이트로
generate $g = AB$, propagate $p = A \oplus B$를 먼저 만들면 게이트를 나눠 쓸 수 있다.
$$S = p \oplus C_{in}, \qquad C_{out} = g + p\,C_{in}$$
- XOR 2개, AND 2개, OR 1개다. carry 경로는 AND → OR, 2단이다.

```verilog
module half_adder (
    input  wire a, b,
    output wire s, c
);
    assign s = a ^ b;
    assign c = a & b;
endmodule

module full_adder (
    input  wire a, b, cin,
    output wire s, cout
);
    wire p = a ^ b;
    wire g = a & b;
    assign s    = p ^ cin;
    assign cout = g | (p & cin);
endmodule
```
- **뺄셈기**: 2의 보수로 $A - B = A + \overline{B} + 1$이다. B 쪽에 XOR를 하나씩 두고(sub = 1이면 B를 반전), 맨 아래 $C_{in}$에 sub를 넣으면 가산기 하나로 덧셈·뺄셈을 다 한다.

```verilog
module ripple_adder #(parameter N = 4) (
    input  wire [N-1:0] a, b,
    input  wire         cin,
    output wire [N-1:0] s,
    output wire         cout
);
    wire [N:0] c;
    assign c[0] = cin;
    genvar i;
    generate
        for (i = 0; i < N; i = i + 1) begin : fa
            full_adder u (.a(a[i]), .b(b[i]), .cin(c[i]), .s(s[i]), .cout(c[i+1]));
        end
    endgenerate
    assign cout = c[N];
endmodule

module add_sub #(parameter N = 4) (
    input  wire [N-1:0] a, b,
    input  wire         sub,
    output wire [N-1:0] y,
    output wire         cout
);
    wire [N-1:0] bx = b ^ {N{sub}};          // sub = 1이면 B를 반전
    ripple_adder #(.N(N)) u (.a(a), .b(bx), .cin(sub), .s(y), .cout(cout));
endmodule
```
- `{N{sub}}`는 sub를 N번 반복한 것이다. B와 XOR하면 sub = 1일 때 B 전체가 반전된다.

### carry를 빨리 구하기 — carry-lookahead
$c_{i+1} = g_i + p_i c_i$를 아래로 계속 풀면, 모든 carry를 $g$·$p$·$c_0$만으로 쓸 수 있다.
$$c_1 = g_0 + p_0c_0$$
$$c_2 = g_1 + p_1g_0 + p_1p_0c_0$$
$$c_3 = g_2 + p_2g_1 + p_2p_1g_0 + p_2p_1p_0c_0$$
$$c_4 = g_3 + p_3g_2 + p_3p_2g_1 + p_3p_2p_1g_0 + p_3p_2p_1p_0c_0$$
- 각 carry가 AND-OR 2단으로 바로 나온다. 대신 비트가 늘수록 AND 입력 수와 항 수가 커진다.
- 그래서 4비트씩 묶는다. 묶음 전체의 generate $G = g_3 + p_3g_2 + p_3p_2g_1 + p_3p_2p_1g_0$, propagate $P = p_3p_2p_1p_0$를 만들면, 묶음 사이 carry는 $C_{out} = G + P\,C_{in}$ 한 단으로 넘어간다.

```verilog
module cla4 (
    input  wire [3:0] a, b,
    input  wire       c0,
    output wire [3:0] s,
    output wire       c4, G, P
);
    wire [3:0] g = a & b;
    wire [3:0] p = a ^ b;
    wire c1 = g[0] | (p[0] & c0);
    wire c2 = g[1] | (p[1] & g[0]) | (p[1] & p[0] & c0);
    wire c3 = g[2] | (p[2] & g[1]) | (p[2] & p[1] & g[0]) | (p[2] & p[1] & p[0] & c0);
    assign G  = g[3] | (p[3] & g[2]) | (p[3] & p[2] & g[1]) | (p[3] & p[2] & p[1] & g[0]);
    assign P  = &p;
    assign c4 = G | (P & c0);
    assign s  = p ^ {c3, c2, c1, c0};
endmodule
```
- 모든 carry가 위 식 그대로 $g$·$p$·$c_0$에서 바로 나온다. `G`·`P`는 이 4비트 묶음을 다음 단계 lookahead에 넘기는 출력이다.

**계산 예시 — A = 1011(11), B = 0110(6), $c_0$ = 0**

| 비트 $i$ | 3 | 2 | 1 | 0 |
|---|---|---|---|---|
| $g_i = a_ib_i$ | 0 | 0 | 1 | 0 |
| $p_i = a_i \oplus b_i$ | 1 | 1 | 0 | 1 |
| $c_i$ | 1 | 1 | 0 | 0 |
| $s_i = p_i \oplus c_i$ | 0 | 0 | 0 | 1 |

- $c_1 = g_0 + p_0c_0 = 0$, $c_2 = g_1 + p_1c_1 = 1$, $c_3 = g_2 + p_2c_2 = 1$, $c_4 = g_3 + p_3c_3 = 1$.
- 펼친 식으로도 $c_4 = 0 + 1\cdot0 + 1\cdot1\cdot1 + \cdots = 1$로 같다.
- 결과: $c_4$ = 1, S = 0001 → 10001 = 17.

### 가산기 구조별 지연
| 구조 | 지연 (N비트) | 특징 |
|---|---|---|
| ripple-carry | $N\,t_{FA}$ | 면적 최소, carry가 한 비트씩 넘어간다 |
| carry-lookahead (k비트 묶음) | $t_{pg} + t_{pg\_block} + (N/k - 1)\,t_{AND\_OR} + k\,t_{FA}$ | 묶음 사이를 $G$·$P$로 건너뛴다 |
| carry-select | 묶음마다 $c_{in}$ = 0·1 두 경우를 미리 더해 두고 MUX로 고름 | 면적 약 2배 |
| prefix (Kogge-Stone 등) | $t_{pg} + \log_2 N\cdot t_{pg\_prefix} + t_{XOR}$ | $\log_2N$단 트리, 배선·면적이 크다 |

- 식은 DDCA 5.2.1의 지연 모델이다. 실제 합성 결과는 배선·fanout까지 들어가서 표의 순서와 다를 수 있다.

**carry-select 8비트** — 위 `cla4` 세 개로 만든다.
```verilog
module csel8 (
    input  wire [7:0] a, b,
    input  wire       cin,
    output wire [7:0] s,
    output wire       cout
);
    wire       c4, co0, co1;
    wire [3:0] s0, s1;
    cla4 lo (.a(a[3:0]), .b(b[3:0]), .c0(cin),  .s(s[3:0]), .c4(c4),  .G(), .P());
    cla4 h0 (.a(a[7:4]), .b(b[7:4]), .c0(1'b0), .s(s0),     .c4(co0), .G(), .P());
    cla4 h1 (.a(a[7:4]), .b(b[7:4]), .c0(1'b1), .s(s1),     .c4(co1), .G(), .P());
    assign s[7:4] = c4 ? s1  : s0;           // 아래 carry가 오면 미리 더해 둔 둘 중 하나를 고른다
    assign cout   = c4 ? co1 : co0;
endmodule
```
- 위 4비트를 carry-in 0과 1 두 경우로 미리 더해 두고, 아래 4비트의 carry가 나오면 MUX로 고른다. 위쪽 덧셈이 아래 carry를 기다리지 않는다.
- `.G()`처럼 괄호를 비워 두면 그 출력은 연결하지 않는다.

## 지연과 hazard

propagation delay는 출력이 안정되기까지의 상한, contamination delay는 출력이 변하기 시작할 수 있는 하한이다. 입력 변화가 서로 다른 경로를 지나면 순간적인 glitch가 생길 수 있다. 안정 상태의 진리표가 맞는 것과 순간적으로 항상 안전한 것은 다르다. clock·비동기 reset·비동기 제어에 조합 출력을 바로 쓰면 특히 문제가 된다.

**glitch 예시 — $Y = \overline{A}\,\overline{B} + BC$**
- A = 0, C = 1로 두고 B가 1 → 0으로 바뀌면, 안정 상태에서는 앞뒤 모두 Y = 1이다.
- 그런데 $BC$ 항은 B가 내려가자마자 꺼지고, $\overline{A}\,\overline{B}$ 항은 B의 인버터 지연만큼 늦게 켜진다. 그 사이 두 항이 모두 0이라 Y가 잠깐 0으로 떨어진다.
- 카르노맵에서 두 묶음이 맞닿기만 하고 겹치지 않는 경계를 건널 때 생긴다. 경계를 덮는 합의 항 $\overline{A}C$를 더하면($Y = \overline{A}\,\overline{B} + BC + \overline{A}C$) 그 구간에서 Y가 계속 1로 유지된다.
- 동기 회로에서는 다음 클록 엣지 전에 출력이 안정되기만 하면 glitch가 문제되지 않는다. 클록·비동기 reset처럼 순간값이 바로 쓰이는 신호에서만 문제다.

[[14-03_CMOS_Gates]]는 게이트의 트랜지스터 구현, 이 노트는 게이트를 조합한 기능·논리·지연을 다룬다.

## 출처
- Harris & Harris, *Digital Design and Computer Architecture: RISC-V Edition* Ch.2(조합 논리), 5.2(가산기·지연 모델)
- Weste & Harris, *CMOS VLSI Design* 4판 11장(데이터패스 서브시스템 — 가산기 구조)

## TODO(검증 필요)

- MUX·full adder의 진리표를 전수 확인하고, reconvergent 경로의 glitch를 지연 시뮬레이션으로 관찰한다.
