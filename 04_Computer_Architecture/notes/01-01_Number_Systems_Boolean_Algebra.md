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

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 진법과 고정폭 표현

위치 표기법에서 $(b_{n-1}\cdots b_0)_2=\sum_i b_i2^i$다. 16진수 한 자리는 4비트에 대응한다. 예를 들어 $45_{10}=00101101_2=2D_{16}$다. 소수점 아래 비트는 $2^{-1},2^{-2},\ldots$의 가중치를 갖는다. 0.1 같은 십진 소수가 유한한 이진수로 표현되지 않을 수 있다. *DDCA RISC-V Ch.1 강의자료*

unsigned $n$비트 범위는 $0$부터 $2^n-1$이다. 2의 보수는 최상위 비트의 가중치를 $-2^{n-1}$로 해석한다. 따라서 8비트 `11111101`은 unsigned로 253, signed로 -3이다. 음수 만들기는 비트 반전 후 1을 더한다. signed 확장은 부호 비트를 복제하고 unsigned 확장은 0을 채운다.

고정폭에서는 최상위 바깥 비트가 잘려 정보가 사라질 수 있다. 이 노트는 표현 자체를 다루며 overflow 검출·곱셈·부동소수점은 [[02-05_Computer_Arithmetic]]에서 이어진다.

## 불 대수

논리값은 0/1이며 AND($AB$), OR($A+B$), NOT($\overline A$)으로 함수를 만든다. 여기서 +는 정수 덧셈이 아니다. $A+A=A$이며 $A+\overline A=1$이다. AND/OR는 교환·결합법칙과 서로에 대한 분배법칙을 만족한다.

$$\overline{AB}=\overline A+\overline B,\qquad
\overline{A+B}=\overline A\,\overline B$$

드모르간 법칙은 NAND/NOR 기반 회로 변환의 토대다. $AB+A\overline B=A(B+\overline B)=A$처럼 식을 줄일 수 있다. 비트별 AND/OR와 논리 연산, XOR($A\oplus B$)도 구별한다. XOR는 입력이 다를 때만 1이다.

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

## 자료 배치

현재 Coursework에 COSE221 폴더가 없음을 확인했다. 이 노트는 주제별 자습의 기본 정의를 담당하며, 향후 과목별 실습·풀이가 생겨도 같은 본문을 복제하지 않는다.

## TODO(검증 필요)

- 음수·소수·폭 축소 예제를 직접 변환하고, 수의 값과 비트 패턴을 구별해 설명한다.
