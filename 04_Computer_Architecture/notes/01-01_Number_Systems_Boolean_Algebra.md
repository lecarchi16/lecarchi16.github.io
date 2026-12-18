---
id: 01-01_Number_Systems_Boolean_Algebra
title: 수 체계 · 불 대수 — 디지털 회로의 출발점
type: concept
domain: [fundamentals]
status: draft
related: ["02-05_Computer_Arithmetic", "01-02_Combinational_Logic", "14-03_CMOS_Gates"]
source: ["DDCA RISC-V edition Ch.1 (From Zero to One)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch1.pdf"]
---

# 수 체계 · 불 대수 — 디지털 회로의 출발점

## 진법과 고정폭 표현

위치 표기법에서 $(b_{n-1}\cdots b_0)_2=\sum_i b_i2^i$다. 16진수 한 자리는 4비트에 대응한다. 예를 들어 $45_{10}=00101101_2=2D_{16}$다. 소수점 아래 비트는 $2^{-1},2^{-2},\ldots$의 가중치를 갖는다. 0.1 같은 십진 소수가 유한한 이진수로 표현되지 않을 수 있다. *DDCA RISC-V Ch.1 강의자료*

unsigned $n$비트 범위는 $0$부터 $2^n-1$이다. 2의 보수는 최상위 비트의 가중치를 $-2^{n-1}$로 해석한다. 따라서 8비트 `11111101`은 unsigned로 253, signed로 -3이다. 음수 만들기는 비트 반전 후 1을 더한다. signed 확장은 부호 비트를 복제하고 unsigned 확장은 0을 채운다.

고정폭에서는 최상위 바깥 비트가 잘려 정보가 사라질 수 있다. 이 노트는 표현 자체를 다루며 overflow 검출·곱셈·부동소수점은 [[02-05_Computer_Arithmetic]]에서 이어진다.

### 진법 변환 — 계산 과정
- **10진 → 2진 (정수)**: 2로 계속 나누고 나머지를 아래에서 위로 읽는다.
	- 45 ÷ 2 = 22 … 1, 22 ÷ 2 = 11 … 0, 11 ÷ 2 = 5 … 1, 5 ÷ 2 = 2 … 1, 2 ÷ 2 = 1 … 0, 1 ÷ 2 = 0 … 1
	- 아래에서 위로 읽으면 101101₂ = 45
- **2진 → 10진**: 자리 가중치를 더한다. 101101₂ = 32 + 8 + 4 + 1 = 45
- **2진 ↔ 16진**: 오른쪽부터 4비트씩 묶는다. 0010 1101₂ = 2D₁₆. 8진수는 3비트씩 묶는다(101 101₂ = 55₈).
- **10진 소수 → 2진**: 2를 계속 곱하고 정수 부분을 위에서 아래로 읽는다.
	- 0.625 × 2 = 1.25 → 1, 0.25 × 2 = 0.5 → 0, 0.5 × 2 = 1.0 → 1 → 0.101₂
	- 0.1 × 2 = 0.2 → 0, 0.4 → 0, 0.8 → 0, 1.6 → 1, 1.2 → 1, 0.4 → 0, … → 0.000110011001…₂ (0011이 끝없이 반복)
	- 그래서 0.1은 유한한 비트로 정확히 표현되지 않는다. 부동소수점에서 `0.1 + 0.2 ≠ 0.3`인 이유다.
- **단위**: 1 KB = 10³바이트(SI), 1 KiB = 2¹⁰ = 1024바이트(IEC). 메모리 용량은 2의 거듭제곱, 저장장치·전송률은 10의 거듭제곱으로 표기하는 경우가 많다.

### 부호 있는 수의 세 가지 표현 (4비트)
| 비트 | 부호-크기 | 1의 보수 | 2의 보수 |
|---|---|---|---|
| 0111 | +7 | +7 | +7 |
| 0000 | +0 | +0 | 0 |
| 1000 | −0 | −7 | −8 |
| 1010 | −2 | −5 | −6 |
| 1111 | −7 | −0 | −1 |
| 범위 | −7 ~ +7 | −7 ~ +7 | −8 ~ +7 |

- 부호-크기와 1의 보수는 0이 두 개이고, 덧셈에 보정이 필요하다. 2의 보수는 0이 하나이고, 부호 없는 수와 **같은 가산기**로 더하면 맞는 결과가 나온다. 그래서 모든 현대 CPU가 2의 보수를 쓴다.
- **2의 보수로 −6 만들기**: +6 = 0110 → 반전 1001 → 1 더하기 1010.
- **부호 확장**: 4비트 1010(−6)을 8비트로 늘리면 부호 비트를 복사해 1111 1010(여전히 −6). 0을 채우면 0000 1010 = +10이 되어 값이 바뀐다.
- **바이트 순서(endianness)**: 0x12345678을 주소 0부터 저장하면 little-endian은 78 56 34 12, big-endian은 12 34 56 78 순서다. RISC-V·x86·대부분의 ARM 설정은 little-endian이다.

## 불 대수

논리값은 0/1이며 AND($AB$), OR($A+B$), NOT($\overline A$)으로 함수를 만든다. 여기서 +는 정수 덧셈이 아니다. $A+A=A$이며 $A+\overline A=1$이다. AND/OR는 교환·결합법칙과 서로에 대한 분배법칙을 만족한다.

$$\overline{AB}=\overline A+\overline B,\qquad
\overline{A+B}=\overline A\,\overline B$$

드모르간 법칙은 NAND/NOR 기반 회로 변환의 토대다. $AB+A\overline B=A(B+\overline B)=A$처럼 식을 줄일 수 있다. 비트별 AND/OR와 논리 연산, XOR($A\oplus B$)도 구별한다. XOR는 입력이 다를 때만 1이다.

### 불 대수 정리
| 이름 | 식 | 쌍대(AND·OR와 0·1을 바꾼 것) |
|---|---|---|
| 항등 | $A \cdot 1 = A$ | $A + 0 = A$ |
| 소거(null) | $A \cdot 0 = 0$ | $A + 1 = 1$ |
| 멱등 | $A \cdot A = A$ | $A + A = A$ |
| 이중 부정 | $\overline{\overline{A}} = A$ | |
| 보수 | $A \cdot \overline{A} = 0$ | $A + \overline{A} = 1$ |
| 교환 | $AB = BA$ | $A + B = B + A$ |
| 결합 | $(AB)C = A(BC)$ | $(A+B)+C = A+(B+C)$ |
| 분배 | $A(B+C) = AB + AC$ | $A + BC = (A+B)(A+C)$ |
| 흡수 | $A(A+B) = A$ | $A + AB = A$ |
| 결합(combining) | $AB + A\overline{B} = A$ | $(A+B)(A+\overline{B}) = A$ |
| 합의(consensus) | $AB + \overline{A}C + BC = AB + \overline{A}C$ | $(A+B)(\overline{A}+C)(B+C) = (A+B)(\overline{A}+C)$ |
| 드모르간 | $\overline{AB} = \overline{A} + \overline{B}$ | $\overline{A+B} = \overline{A}\,\overline{B}$ |

- 두 번째 분배법칙 $A + BC = (A+B)(A+C)$는 정수 산수에는 없는 규칙이다.
- **정리로 줄이기 예시**: $\overline{A}\,\overline{B}\,\overline{C} + A\overline{B}\,\overline{C} + A\overline{B}C$
	- 앞 두 항을 묶으면 $(\overline{A} + A)\overline{B}\,\overline{C} = \overline{B}\,\overline{C}$
	- 뒤 두 항을 묶으면 $A\overline{B}(\overline{C} + C) = A\overline{B}$ (멱등으로 가운데 항을 두 번 써도 된다)
	- 결과: $\overline{B}\,\overline{C} + A\overline{B}$

### 정규형 — SOP와 POS
- **minterm**: 모든 변수가 한 번씩 들어간 AND 항. 출력이 1인 행마다 하나. $F = \Sigma m(\ldots)$로 적는다.
- **maxterm**: 모든 변수가 들어간 OR 항. 출력이 0인 행마다 하나. $F = \Pi M(\ldots)$로 적는다.
- 예: $F(A,B,C)$가 행 1·3·5·7(즉 C = 1인 행)에서 1이면
	- SOP: $F = \Sigma m(1,3,5,7) = \overline{A}\,\overline{B}C + \overline{A}BC + A\overline{B}C + ABC = C$
	- POS: $F = \Pi M(0,2,4,6) = (A+B+C)(A+\overline{B}+C)(\overline{A}+B+C)(\overline{A}+\overline{B}+C) = C$
	- maxterm은 행의 변수가 0이면 그대로, 1이면 반전해 OR한다(행 2 = 010 → $A + \overline{B} + C$).

## 논리 게이트
| 게이트 | 식 | 00 | 01 | 10 | 11 |
|---|---|---|---|---|---|
| AND | $AB$ | 0 | 0 | 0 | 1 |
| OR | $A+B$ | 0 | 1 | 1 | 1 |
| XOR | $A\oplus B$ | 0 | 1 | 1 | 0 |
| NAND | $\overline{AB}$ | 1 | 1 | 1 | 0 |
| NOR | $\overline{A+B}$ | 1 | 0 | 0 | 0 |
| XNOR | $\overline{A\oplus B}$ | 1 | 0 | 0 | 1 |

- NOT은 $\overline{A}$, BUF는 $A$를 그대로 내보낸다(구동력·지연 조정용).
- **NAND 만능성**: NAND만으로 모든 함수를 만든다. NOT A = NAND(A, A), AND = NAND 뒤에 NOT, OR = $\overline{\overline{A}\cdot\overline{B}}$ = NAND(NOT A, NOT B). NOR도 같다.
- CMOS에서는 NAND·NOR가 AND·OR보다 작고 빠르다. AND는 NAND + 인버터라서 트랜지스터가 2개 더 든다([[14-03_CMOS_Gates]]).
- 다입력 XOR는 입력 중 1의 개수가 홀수일 때 1이다(패리티).

## 0과 1을 전압으로 — 잡음 여유
- 출력은 0을 $V_{OL}$ 이하, 1을 $V_{OH}$ 이상으로 내보낸다. 입력은 $V_{IL}$ 이하를 0, $V_{IH}$ 이상을 1로 읽는다.
- 잡음 여유: $NM_L = V_{IL} - V_{OL}$, $NM_H = V_{OH} - V_{IH}$. 선에 이만큼 잡음이 섞여도 다음 게이트가 맞게 읽는다.
- $V_{IL}$과 $V_{IH}$ 사이는 금지 구간이다. 이 구간의 입력은 0으로도 1로도 보장되지 않는다.
- 전력: 동적 전력 $\alpha C V^2 f$ + 누설 전력 $V I_{leak}$([[03-01_Performance_Amdahls_Law]]의 전력 식).

## 진리표에서 게이트까지

2입력 XOR의 진리표는 `00→0, 01→1, 10→1, 11→0`이다. 출력이 1인 행마다 minterm을 만들어 OR하면 $\overline AB+A\overline B$를 얻는다. 이를 AND 두 개·OR 하나·NOT으로 구현하거나 XOR 셀로 구현할 수 있다.

<figure>
<svg viewBox="0 0 700 180" role="img" aria-label="2입력 XOR의 진리표에서 minterm을 뽑아 AND-OR-NOT 게이트로 구현하는 과정">
<text x="20" y="20" font-size="11" font-weight="700" fill="var(--fg)">진리표</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="30" width="130" height="100" fill="var(--inset)" stroke="var(--line-2)"/>
  <text x="50" y="46">A</text><text x="85" y="46">B</text><text x="120" y="46">XOR</text>
  <line x1="20" y1="52" x2="150" y2="52" stroke="var(--line-2)"/>
  <text x="50" y="68">0</text><text x="85" y="68">0</text><text x="120" y="68">0</text>
  <text x="50" y="86">0</text><text x="85" y="86">1</text><text x="120" y="86" fill="var(--accent)" font-weight="700">1</text>
  <text x="50" y="104">1</text><text x="85" y="104">0</text><text x="120" y="104" fill="var(--accent)" font-weight="700">1</text>
  <text x="50" y="122">1</text><text x="85" y="122">1</text><text x="120" y="122">0</text>
</g>
<path d="M150 86 H200" stroke="var(--sub)" stroke-width="1.3" marker-end="url(#xo1)"/>
<text x="175" y="78" text-anchor="middle" font-size="8" fill="var(--sub)">출력1인 행</text>
<defs><marker id="xo1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="210" y="50" width="200" height="70" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="310" y="75" text-anchor="middle" font-size="11" fill="var(--fg)">minterm 합(SOP)</text>
<text x="310" y="95" text-anchor="middle" font-size="11" fill="var(--fg)">A·B̄ + Ā·B</text>
<path d="M410 85 H460" stroke="var(--sub)" stroke-width="1.3" marker-end="url(#xo1)"/>
<rect x="470" y="30" width="200" height="110" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="570" y="50" text-anchor="middle" font-size="10" fill="var(--fg)">AND·OR·NOT 2단</text>
<rect x="485" y="60" width="60" height="22" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="515" y="75" text-anchor="middle" font-size="8.5">AND</text>
<rect x="485" y="90" width="60" height="22" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="515" y="105" text-anchor="middle" font-size="8.5">AND</text>
<rect x="580" y="75" width="60" height="22" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="610" y="90" text-anchor="middle" font-size="8.5">OR</text>
<path d="M545 71 H580 M545 101 H580" stroke="var(--sub)" stroke-width="1.1"/>
</svg>
<figcaption class="figcap">그림 — 출력이 1인 행마다 minterm을 뽑아 OR로 묶으면(SOP) AND·OR·NOT 2단 게이트로 바로 구현된다. 같은 함수를 XOR 셀 1개로 구현할 수도 있어 게이트 구성은 유일하지 않다</figcaption>
</figure>

같은 논리함수도 게이트 수·깊이·fanout·배선이 다르다. 논리식의 최소 항 수가 반드시 실제 칩에서 최소 지연·최소 면적을 뜻하지 않는다. 전기적 noise margin과 전압을 0/1로 추상화하는 조건은 실제 게이트 구현의 문제다. [[01-02_Combinational_Logic]], [[14-03_CMOS_Gates]]로 연결한다.

## 출처
- Harris & Harris, *Digital Design and Computer Architecture: RISC-V Edition* Ch.1(수 체계·게이트·논리 전압·CMOS·전력), Ch.2.2–2.3(불 대수·정규형)
- Patterson & Hennessy, *Computer Organization and Design RISC-V Edition* 2.4(부호 있는 수), 3.5(부동소수점)

## TODO(검증 필요)

- 음수·소수·폭 축소 예제를 직접 변환하고, 수의 값과 비트 패턴을 구별해 설명한다.
