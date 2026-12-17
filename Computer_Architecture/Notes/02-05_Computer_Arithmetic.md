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

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 고정폭 정수 연산

$n$비트 unsigned 범위는 $0\ldots2^n-1$, 2의 보수 signed 범위는 $-2^{n-1}\ldots2^{n-1}-1$이다. 같은 가산기 결과를 signed/unsigned로 다르게 해석한다. 뺄셈은 $A-B=A+\overline B+1$로 구현한다. *COD 2e §3.2* (PDF p.261)

- unsigned 덧셈의 carry-out은 표현 범위 초과를 뜻한다.
- signed 덧셈은 같은 부호 두 입력에서 결과 부호가 바뀌면 overflow다. carry-out과 같지 않다.
- 8비트 `01111111 + 00000001 = 10000000`은 unsigned로 128이지만 signed로는 127+1의 overflow다.

RISC-V 기본 정수 덧셈은 하위 XLEN비트를 남기며 산술 overflow 예외를 발생시키지 않는다. 언어의 signed overflow 규칙은 별도다. C의 연산을 하드웨어의 모듈러 연산으로 무조건 해석하면 안 된다.

## 곱셈·나눗셈 하드웨어

이진 곱셈은 부분곱의 shift-and-add다. $n\times n$비트의 정확한 곱에는 최대 $2n$비트가 필요하다. 순차 구현은 가산기를 재사용하고, 병렬 구현은 부분곱을 여러 단계에서 줄여 면적과 지연을 교환한다. 나눗셈은 피제수에서 제수를 정렬해 빼고 몫 비트를 정하는 반복으로 이해할 수 있다. 실제 구현은 Booth 부호화·곱셈 트리·고기수 나눗셈 등으로 달라진다. 명령의 지연시간과 매 사이클 새 연산을 받는 처리율은 구분한다. *COD §3.3–3.4* (PDF p.264)

## IEEE 754 이진 부동소수점

정규수는 $(-1)^s(1.f)_2\,2^{E-bias}$로 표현한다. binary32는 부호/지수/분수부가 1/8/23비트이며, 숨은 선행 1까지 유효 정밀도는 24비트다. binary64는 1/11/52비트다.

지수 필드가 0이면 0 또는 subnormal, 모두 1이면 무한대 또는 NaN이다. subnormal은 선행 1을 쓰지 않으며 0 근처를 점진적으로 표현한다. 연산은 정렬→계산→정규화→반올림을 거친다. 기본적인 최근접·동률 짝수 반올림도 실수를 모두 정확하게 만들지는 않는다. 그래서 덧셈의 결합법칙이 일반적으로 성립하지 않는다. *COD §3.5* (PDF p.279)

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

## TODO(검증 필요)

- subnormal·NaN·overflow가 목표 CPU/GPU에서 처리되는 방식과 flush-to-zero 설정을 대조한다.
- 동일 입력을 FP32·저정밀 곱셈/누산으로 계산해 반올림·overflow 사례를 직접 확인한다.
