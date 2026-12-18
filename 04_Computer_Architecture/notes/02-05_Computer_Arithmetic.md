---
id: 02-05_Computer_Arithmetic
title: 컴퓨터 산술 — 정수·부동소수점
type: concept
domain: [fundamentals]
status: draft
related: ["02-01_ISA", "10-03_Low_Precision_Formats"]
source: ["COD RISC-V 2e Ch.3", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf"]
---

# 컴퓨터 산술 — 정수·부동소수점

## 고정폭 정수 연산

$n$비트 unsigned 범위는 $0\ldots2^n-1$, 2의 보수 signed 범위는 $-2^{n-1}\ldots2^{n-1}-1$이다. 같은 가산기 결과를 signed/unsigned로 다르게 해석한다. 뺄셈은 $A-B=A+\overline B+1$로 구현한다. *COD 2e §3.2* (PDF p.261)

- unsigned 덧셈의 carry-out은 표현 범위 초과를 뜻한다.
- signed 덧셈은 같은 부호 두 입력에서 결과 부호가 바뀌면 overflow다. carry-out과 같지 않다.
- 8비트 `01111111 + 00000001 = 10000000`은 unsigned로 128이지만 signed로는 127+1의 overflow다.

RISC-V 기본 정수 덧셈은 하위 XLEN비트를 남기며 산술 overflow 예외를 발생시키지 않는다. 언어의 signed overflow 규칙은 별도다. C의 연산을 하드웨어의 모듈러 연산으로 무조건 해석하면 안 된다.

## 곱셈·나눗셈 하드웨어

이진 곱셈은 부분곱의 shift-and-add다. $n\times n$비트의 정확한 곱에는 최대 $2n$비트가 필요하다. 순차 구현은 가산기를 재사용하고, 병렬 구현은 부분곱을 여러 단계에서 줄여 면적과 지연을 교환한다. 나눗셈은 피제수에서 제수를 정렬해 빼고 몫 비트를 정하는 반복으로 이해할 수 있다. 실제 구현은 Booth 부호화·곱셈 트리·고기수 나눗셈 등으로 달라진다. 명령의 지연시간과 매 사이클 새 연산을 받는 처리율은 구분한다. *COD §3.3–3.4* (PDF p.264)

### 순차 곱셈기 단계표 — 0010(2) × 0011(3)
가산기 하나를 반복해서 쓴다. 매 단계: 승수의 맨 아래 비트가 1이면 곱 += 피승수, 그다음 피승수를 왼쪽으로 1비트, 승수를 오른쪽으로 1비트 민다.

| 단계 | 승수 맨 아래 비트 | 동작 | 피승수 | 승수 | 곱 |
|---|---|---|---|---|---|
| 처음 | | | 0000 0010 | 0011 | 0000 0000 |
| 1 | 1 | 곱 += 피승수 | 0000 0100 | 0001 | 0000 0010 |
| 2 | 1 | 곱 += 피승수 | 0000 1000 | 0000 | 0000 0110 |
| 3 | 0 | 더하지 않음 | 0001 0000 | 0000 | 0000 0110 |
| 4 | 0 | 더하지 않음 | 0010 0000 | 0000 | 0000 0110 |

- 결과 0000 0110 = 6. 4비트 곱셈에 4단계(덧셈·시프트)가 걸린다. 32비트면 32단계라서, 실제 CPU는 부분곱을 한꺼번에 더하는 병렬 곱셈기([[01-04_Digital_Building_Blocks]]의 곱셈기)를 쓴다.

### 나눗셈 단계표 — 0111(7) ÷ 0010(2), restoring 방식
제수를 8비트 레지스터 왼쪽 절반에 두고 시작한다(0010 0000). 매 단계: 나머지 −= 제수. 결과가 0 이상이면 몫에 1을 넣고, 음수면 제수를 다시 더해 되돌리고 몫에 0을 넣는다. 그다음 제수를 오른쪽으로 1비트 민다. n비트 나눗셈은 n + 1단계다.

| 단계 | 시도 | 결과 | 몫 | 제수(민 뒤) | 나머지 |
|---|---|---|---|---|---|
| 처음 | | | 0000 | 0010 0000 | 0000 0111 |
| 1 | 7 − 32 | 음수 → 되돌림, 몫 비트 0 | 0000 | 0001 0000 | 0000 0111 |
| 2 | 7 − 16 | 음수 → 되돌림, 몫 비트 0 | 0000 | 0000 1000 | 0000 0111 |
| 3 | 7 − 8 | 음수 → 되돌림, 몫 비트 0 | 0000 | 0000 0100 | 0000 0111 |
| 4 | 7 − 4 | 3 → 몫 비트 1 | 0001 | 0000 0010 | 0000 0011 |
| 5 | 3 − 2 | 1 → 몫 비트 1 | 0011 | 0000 0001 | 0000 0001 |

- 결과: 몫 0011 = 3, 나머지 0001 = 1. 되돌리는 덧셈을 생략하는 non-restoring 방식, 한 번에 몫 비트 여러 개를 정하는 SRT 나눗셈이 실제 구현에 쓰인다.

## IEEE 754 이진 부동소수점

정규수는 $(-1)^s(1.f)_2\,2^{E-bias}$로 표현한다. binary32는 부호/지수/분수부가 1/8/23비트이며, 숨은 선행 1까지 유효 정밀도는 24비트다. binary64는 1/11/52비트다.

지수 필드가 0이면 0 또는 subnormal, 모두 1이면 무한대 또는 NaN이다. subnormal은 선행 1을 쓰지 않으며 0 근처를 점진적으로 표현한다. 연산은 정렬→계산→정규화→반올림을 거친다. 기본적인 최근접·동률 짝수 반올림도 실수를 모두 정확하게 만들지는 않는다. 그래서 덧셈의 결합법칙이 일반적으로 성립하지 않는다. *COD §3.5* (PDF p.279)

### binary32 인코딩·디코딩 계산
**−0.75를 binary32로**
1. 이진수: 0.75 = 0.11₂ → 정규화하면 $1.1_2 \times 2^{-1}$
2. 부호 s = 1
3. 지수 필드 = −1 + 127 = 126 = 0111 1110
4. 분수 필드 = 선행 1을 뺀 .1 → 100 0000 … 0 (23비트)
5. 1 01111110 10000000000000000000000 = **0xBF400000**

**5.75를 binary32로**
- 5.75 = 101.11₂ = $1.0111_2 \times 2^{2}$ → s = 0, 지수 = 2 + 127 = 129 = 1000 0001, 분수 = 0111 0…0
- 0 10000001 01110000000000000000000 = **0x40B80000**

**0x41C80000을 읽기**
- 0100 0001 1100 1000 0…0 → s = 0, 지수 필드 1000 0011 = 131 → 131 − 127 = 4, 분수 .1001
- $1.1001_2 \times 2^4 = 11001_2$ = **25**

**0.1은 정확히 저장되지 않는다**
- 0.1 = 0.000110011…₂(0011 반복)라서 23비트에서 반올림된다. binary32로 0x3DCCCCCD이고, 실제 값은 0.100000001490116…이다.
- 그래서 binary64에서 `0.1 + 0.2`는 0.30000000000000004이고, `(1e16 + 1) − 1e16`은 1이 아니라 0이다(1e16 근처에서 1은 반올림으로 사라진다).

### 특수값 (binary32)
| 지수 필드 | 분수 필드 | 값 |
|---|---|---|
| 0 | 0 | ±0 |
| 0 | 0 아님 | subnormal: $(-1)^s \times 0.f \times 2^{-126}$ |
| 1 ~ 254 | 아무 값 | 정규수: $(-1)^s \times 1.f \times 2^{E-127}$ |
| 255 | 0 | ±∞ |
| 255 | 0 아님 | NaN |

- 가장 작은 정규수 $2^{-126} \approx 1.18 \times 10^{-38}$, 가장 큰 수 $(2 - 2^{-23}) \times 2^{127} \approx 3.40 \times 10^{38}$, 가장 작은 subnormal $2^{-149} \approx 1.4 \times 10^{-45}$.
- 0 ÷ 0, ∞ − ∞는 NaN, 1 ÷ 0은 +∞다. NaN은 자기 자신과도 같지 않다(`x != x`가 참).

### 반올림
- 모드 4가지: 가장 가까운 값(동률이면 짝수, 기본값), 0 쪽, +∞ 쪽, −∞ 쪽.
- 하드웨어는 결과 오른쪽에 guard·round 비트와 sticky 비트(그 아래에 1이 하나라도 있었는지)를 더 두고 계산해서, 마지막에 한 번만 정확히 반올림한다.

### 부동소수점 덧셈 단계 — 0.5 + (−0.4375), 유효숫자 4비트
1. **이진수로**: $0.5 = 1.000_2 \times 2^{-1}$, $-0.4375 = -1.110_2 \times 2^{-2}$
2. **지수 맞추기**: 작은 쪽을 오른쪽으로 민다 → $-0.111_2 \times 2^{-1}$
3. **유효숫자 더하기**: $1.000 - 0.111 = 0.001_2$ → $0.001_2 \times 2^{-1}$
4. **정규화**: 선행 1이 앞에 오도록 왼쪽으로 3비트 → $1.000_2 \times 2^{-4}$. 지수가 범위를 벗어나지 않았는지 확인한다.
5. **반올림**: 4비트 안에 들어가서 그대로다.
6. 결과 $2^{-4}$ = 0.0625

## 고정소수점
- 정수 비트와 소수 비트 수를 미리 정한 표현이다. Q4.4 형식은 8비트 중 정수 4비트, 소수 4비트다.
- 6.75 = 0110.1100₂(가중치 4 + 2 + 0.5 + 0.25). 저장된 정수로 보면 6.75 × 2⁴ = 108이다.
- −6.75는 2의 보수로 1001.0100₂다.
- 덧셈은 정수 가산기 그대로 쓰고, 곱셈은 결과의 소수 비트가 두 배가 되므로 다시 오른쪽으로 민다. 부동소수점 하드웨어가 없는 DSP·마이크로컨트롤러와 저정밀 추론(INT8 양자화)에서 쓴다.

<figure>
<svg viewBox="0 0 760 170" role="img" aria-label="binary32 비트필드 구성과 128비트 레지스터를 4개 lane으로 나눈 subword SIMD 비교">
<text x="20" y="20" font-size="12" fill="var(--sub)">binary32 (32비트)</text>
<rect x="20" y="30" width="30" height="30" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="35" y="50" text-anchor="middle" font-size="10" fill="var(--fg)">S</text>
<text x="35" y="72" text-anchor="middle" font-size="8.5" fill="var(--sub)">1비트</text>
<rect x="50" y="30" width="150" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="125" y="50" text-anchor="middle" font-size="10" fill="var(--fg)">지수(Exponent) 8비트</text>
<rect x="200" y="30" width="330" height="30" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="365" y="50" text-anchor="middle" font-size="10" fill="var(--fg)">가수(Fraction) 23비트</text>
<text x="365" y="72" text-anchor="middle" font-size="8.5" fill="var(--sub)">숨은 선행 1 포함 유효정밀도 24비트</text>
<text x="20" y="108" font-size="12" fill="var(--sub)">128비트 레지스터를 32비트 lane 4개로(subword SIMD)</text>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="118" width="120" height="34" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/><text x="80" y="139">lane0</text>
  <rect x="144" y="118" width="120" height="34" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/><text x="204" y="139">lane1</text>
  <rect x="268" y="118" width="120" height="34" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/><text x="328" y="139">lane2</text>
  <rect x="392" y="118" width="120" height="34" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/><text x="452" y="139">lane3</text>
</g>
<text x="266" y="162" text-anchor="middle" font-size="9" fill="var(--sub)">같은 연산 1개가 4개 lane에 동시 적용 — lane 사이 carry는 전달 안 됨(packed add)</text>
</svg>
<figcaption class="figcap">그림 — binary32의 1/8/23비트 필드 분할(위)과 128비트 레지스터를 32비트 lane 4개로 나눈 subword SIMD 배치(아래)</figcaption>
</figure>

## Subword SIMD와 저정밀

128비트 저장 공간을 4개의 32비트 lane 또는 8개의 16비트 lane으로 나눠 같은 연산을 적용할 수 있다. 일반 packed add는 lane 사이 carry를 전달하지 않는다. saturation·widening·reduction은 각각 별도 의미를 갖는다. SSE/AVX의 폭과 지원 형식은 명령별로 다르다.

[[10-03_Low_Precision_Formats]]에서 FP16·BF16·FP8을 볼 때는 전체 비트 수 외에 지수 범위·유효 정밀도·누산 형식을 따로 본다. BF16이 FP16보다 비트 수가 적은 형식은 아니며, FP8도 하나의 지수/가수 배치만 뜻하지 않는다.

## 출처
- Patterson & Hennessy, *Computer Organization and Design RISC-V Edition* 3.2(덧셈·뺄셈), 3.3(곱셈, 순차 곱셈기), 3.4(나눗셈, restoring), 3.5(부동소수점 — 인코딩·덧셈·반올림)
- IEEE Std 754-2019 — 이진 부동소수점 형식·특수값·반올림 모드
- Harris & Harris, DDCA RISC-V Edition 5.3(고정소수점·부동소수점)

## TODO(검증 필요)

- subnormal·NaN·overflow가 목표 CPU/GPU에서 처리되는 방식과 flush-to-zero 설정을 대조한다.
- 동일 입력을 FP32·저정밀 곱셈/누산으로 계산해 반올림·overflow 사례를 직접 확인한다.
