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

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 현재 입력으로 결정되는 출력

조합회로는 저장된 과거 상태 없이 현재 입력의 논리함수를 계산한다. 실제 출력은 즉시 바뀌지 않고 게이트·배선 지연 후 안정된다. 피드백으로 상태를 저장하는 회로는 이 모델 밖이다. *DDCA RISC-V Ch.2 강의자료*

## 최소화와 카르노맵

진리표의 1인 행을 AND 항으로 만들면 sum-of-products를 얻는다. 카르노맵은 인접 칸이 한 비트만 다르도록 Gray code 순서로 배치하고, $1,2,4,8,\ldots$개 칸을 직사각형으로 묶어 변하는 변수를 제거한다. 가장자리도 서로 인접한다. don't-care는 실제로 발생하지 않거나 결과가 무관하다는 근거가 있을 때만 0/1 중 유리하게 사용한다.

예를 들어 $F(A,B,C)=\Sigma m(1,3,5,7)$은 네 행 모두 C=1이므로 $F=C$다. 최소화 뒤에는 모든 가능한 입력에서 원래 진리표와 같은지 확인한다. 식의 항 수가 작아도 물리 배선과 fanout 때문에 더 느릴 수 있다.

## 선택·해독·부호화

- 2:1 MUX: $Y=\overline SD_0+SD_1$. select가 데이터 경로를 고른다.
- $n$→$2^n$ decoder: 이진 입력을 one-hot 출력으로 바꾼다. enable·출력 극성은 구현 조건이다.
- encoder: one-hot 입력의 번호를 만든다. 여러 입력이 동시에 켜질 수 있으면 priority encoder 등 우선순위 규칙이 필요하다.

MUX를 직렬로 길게 연결하는 것과 균형 트리로 만드는 것은 논리는 같아도 지연이 다르다. decoder+OR 또는 MUX로 임의의 작은 진리표를 구현할 수 있다.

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

## 지연과 hazard

propagation delay는 출력이 안정되기까지의 상한, contamination delay는 출력이 변하기 시작할 수 있는 하한이다. 입력 변화가 서로 다른 경로를 지나면 순간적인 glitch가 생길 수 있다. 안정 상태의 진리표가 맞는 것과 순간적으로 항상 안전한 것은 다르다. clock·비동기 reset·비동기 제어에 조합 출력을 바로 쓰면 특히 문제가 된다.

[[14-03_CMOS_Gates]]는 게이트의 트랜지스터 구현, 이 노트는 게이트를 조합한 기능·논리·지연을 다룬다. COSE221 폴더는 현재 없으며 과목 자료를 복제하지 않았다.

## TODO(검증 필요)

- MUX·full adder의 진리표를 전수 확인하고, reconvergent 경로의 glitch를 지연 시뮬레이션으로 관찰한다.
