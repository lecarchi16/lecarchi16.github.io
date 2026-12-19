---
id: 14-03_CMOS_Gates
title: CMOS 게이트 회로 — NAND/NOR가 실제로 어떤 회로인가
type: concept
domain: [fabrication]
status: draft
---

# CMOS 게이트 회로 — NAND/NOR가 실제로 어떤 회로인가
MOSFET 스위치 두 개(NMOS+PMOS)를 어떻게 배선하면 인버터·NAND·NOR가 되는지, 그리고 RTL 코드 한 줄이 정확히 어떤 게이트로 바뀌는지.

## CMOS 인버터 — 가장 작은 논리
<figure>
<svg viewBox="0 0 360 260" role="img" aria-label="CMOS 인버터 회로도" style="max-width:320px;display:block;margin:0 auto">
<line x1="90" y1="20" x2="270" y2="20" stroke="var(--fg)" stroke-width="2"/>
<text x="280" y="24" font-size="12" font-weight="700" fill="var(--fg)">VDD</text>
<line x1="180" y1="20" x2="180" y2="45" stroke="var(--fg)" stroke-width="1.5"/>
<rect x="120" y="45" width="120" height="55" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="180" y="68" text-anchor="middle" font-size="12" font-weight="700" fill="var(--accent)">PMOS</text>
<text x="180" y="86" text-anchor="middle" font-size="9" fill="var(--sub)">입력 0 → ON (풀업)</text>
<line x1="180" y1="100" x2="180" y2="130" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="70" y1="130" x2="290" y2="130" stroke="var(--fg)" stroke-width="2"/>
<text x="300" y="134" font-size="12" font-weight="700" fill="var(--fg)">OUT</text>
<line x1="180" y1="130" x2="180" y2="160" stroke="var(--fg)" stroke-width="1.5"/>
<rect x="120" y="160" width="120" height="55" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="180" y="183" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NMOS</text>
<text x="180" y="201" text-anchor="middle" font-size="9" fill="var(--sub)">입력 1 → ON (풀다운)</text>
<line x1="180" y1="215" x2="180" y2="240" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="90" y1="240" x2="270" y2="240" stroke="var(--fg)" stroke-width="2"/>
<text x="280" y="244" font-size="12" font-weight="700" fill="var(--fg)">GND</text>
<line x1="40" y1="72" x2="120" y2="72" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 2"/>
<line x1="40" y1="188" x2="120" y2="188" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 2"/>
<line x1="40" y1="72" x2="40" y2="188" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 2"/>
<text x="10" y="134" font-size="12" font-weight="700" fill="var(--sub)">IN</text>
</svg>
</figure>

- PMOS(풀업, VDD 쪽)와 NMOS(풀다운, GND 쪽)를 출력 노드에서 직렬로 묶고, 게이트를 공통 입력에 묶는다.
- 입력 0 → PMOS ON·NMOS OFF → 출력이 VDD로 풀업(1). 입력 1 → 반대로 출력이 GND로 풀다운(0). 그래서 인버터.
- 모든 정적 CMOS 게이트(NAND·NOR·AOI 등)는 이 "상보적 풀업망/풀다운망" 원칙의 확장이다. 망 안의 트랜지스터를 어떻게 직렬·병렬로 배선하느냐만 다를 뿐이다.

## NAND2 vs NOR2 — 직렬·병렬이 뒤집힌 거울상

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="NAND2와 NOR2 회로 비교">
<text x="200" y="18" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NAND2</text>
<line x1="60" y1="30" x2="340" y2="30" stroke="var(--fg)" stroke-width="2"/>
<text x="350" y="34" font-size="10" font-weight="700" fill="var(--fg)">VDD</text>
<rect x="40" y="40" width="320" height="65" rx="6" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<text x="200" y="52" text-anchor="middle" font-size="9" fill="var(--accent)">풀업망 — PMOS 병렬</text>
<rect x="60"  y="60" width="120" height="38" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="120" y="83" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">PMOS A</text>
<rect x="200" y="60" width="120" height="38" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="260" y="83" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">PMOS B</text>
<line x1="120" y1="98" x2="120" y2="120" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="260" y1="98" x2="260" y2="120" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="70" y1="120" x2="330" y2="120" stroke="var(--fg)" stroke-width="2"/>
<text x="340" y="124" font-size="10" font-weight="700" fill="var(--fg)">OUT</text>
<rect x="110" y="135" width="180" height="115" rx="6" fill="none" stroke="var(--line-2)" stroke-dasharray="4 3"/>
<text x="206" y="149" font-size="9" fill="var(--sub)">풀다운망 — NMOS 직렬</text>
<line x1="200" y1="120" x2="200" y2="158" stroke="var(--fg)" stroke-width="1.5"/>
<rect x="130" y="158" width="140" height="35" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="200" y="180" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">NMOS A</text>
<line x1="200" y1="193" x2="200" y2="205" stroke="var(--fg)" stroke-width="1.5"/>
<rect x="130" y="205" width="140" height="35" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="200" y="227" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">NMOS B</text>
<line x1="200" y1="240" x2="200" y2="265" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="60" y1="265" x2="340" y2="265" stroke="var(--fg)" stroke-width="2"/>
<text x="350" y="269" font-size="10" font-weight="700" fill="var(--fg)">GND</text>
<line x1="400" y1="0" x2="400" y2="300" stroke="var(--line-2)"/>
<text x="600" y="18" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NOR2</text>
<line x1="460" y1="30" x2="740" y2="30" stroke="var(--fg)" stroke-width="2"/>
<text x="750" y="34" font-size="10" font-weight="700" fill="var(--fg)">VDD</text>
<rect x="510" y="40" width="180" height="115" rx="6" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<text x="606" y="54" font-size="9" fill="var(--accent)">풀업망 — PMOS 직렬</text>
<line x1="600" y1="30" x2="600" y2="63" stroke="var(--fg)" stroke-width="1.5"/>
<rect x="530" y="63" width="140" height="35" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="600" y="85" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">PMOS A</text>
<line x1="600" y1="98" x2="600" y2="110" stroke="var(--fg)" stroke-width="1.5"/>
<rect x="530" y="110" width="140" height="35" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="600" y="132" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">PMOS B</text>
<line x1="600" y1="145" x2="600" y2="175" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="470" y1="175" x2="730" y2="175" stroke="var(--fg)" stroke-width="2"/>
<text x="740" y="179" font-size="10" font-weight="700" fill="var(--fg)">OUT</text>
<rect x="440" y="190" width="320" height="60" rx="6" fill="none" stroke="var(--line-2)" stroke-dasharray="4 3"/>
<text x="600" y="202" text-anchor="middle" font-size="9" fill="var(--sub)">풀다운망 — NMOS 병렬</text>
<rect x="460" y="208" width="120" height="35" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="520" y="230" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">NMOS A</text>
<rect x="600" y="208" width="120" height="35" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="660" y="230" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">NMOS B</text>
<line x1="520" y1="243" x2="520" y2="265" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="660" y1="243" x2="660" y2="265" stroke="var(--fg)" stroke-width="1.5"/>
<line x1="460" y1="265" x2="740" y2="265" stroke="var(--fg)" stroke-width="2"/>
<text x="750" y="269" font-size="10" font-weight="700" fill="var(--fg)">GND</text>
</svg>
</figure>

- **NAND2**: 풀다운(NMOS) 두 개를 **직렬**로 놓아 A·B 둘 다 1이어야만 GND로 통로가 열려 출력 0. 풀업(PMOS) 두 개는 **병렬**이라 둘 중 하나만 0이어도 출력이 1로 풀업된다. 이것이 NAND 진리표(둘 다 1일 때만 0) 그 자체다.
- **NOR2**: 완전히 뒤집힌 거울상. 풀다운(NMOS)이 **병렬**(하나만 1이어도 출력 0), 풀업(PMOS)이 **직렬**(둘 다 0이어야 출력 1).
- **업계가 NAND를 표준으로 쓰는 이유**: NMOS의 전자 이동도가 PMOS의 정공 이동도보다 약 2~3배 높다. NOR의 풀업망은 이미 느린 PMOS를 두 개 직렬로 쌓아 저항이 배가되므로 상승 지연이 크게 불리해진다. 반대로 NAND는 느린 쪽(PMOS)을 병렬로 두고 빠른 쪽(NMOS)을 직렬로 둬 손해가 작다. 그래서 표준 셀 라이브러리와 논리 합성 툴은 기본적으로 NAND 중심으로 최적화한다(Weste·Harris *CMOS VLSI Design* 4판 9장, P/N 비율 논의).

## RTL이 게이트가 되고, 게이트가 속도를 정하는 법

**RTL 한 줄이 정확히 이 회로가 된다.** Verilog로 `assign y = ~(a & b);`라고 쓰면, 논리 합성 툴이 이걸 라이브러리에 있는 NAND2 셀 인스턴스 하나로 그대로 매핑한다. `&`+`~`는 NAND, `|`+`~`는 NOR로, 이미 그 모양의 셀이 준비돼 있으니 사실상 "갖다 붙이기"다. `assign sum = a ^ b ^ cin;` 같은 전가산기 식은 XOR·AND 게이트 여러 개가 체인으로 이어진 넷리스트가 된다. RTL의 연산자 하나하나가 게이트 하나씩으로 매핑되면서, 식 전체가 게이트들의 그래프로 펼쳐지는 것뿐이다. 이게 [[14-01_Design_To_Product]]의 "논리 합성" 단계가 기계적으로 하는 일이다.

**칩이 몇 GHz로 도는지는 이 게이트 체인의 길이가 정한다.** 클록 한 주기 동안 신호가 한 플립플롭에서 다음 플립플롭까지 게이트를 몇 개 거쳐 도달해야 하는데, 이 경로들 중 가장 느린 것을 **임계 경로(critical path)**라 부른다. 예컨대 임계 경로가 게이트 15개를 지나고 게이트 하나당 지연이 20ps면 최소 클록 주기는 300ps(≈3.3GHz)가 상한이다. P&R 단계의 STA(정적 타이밍 분석)가 하는 일이 바로 모든 경로의 지연을 계산해 목표 클록을 만족하는지 확인하는 것이다. 파이프라인을 더 깊게 쪼갤수록 단(stage)당 게이트 수가 줄어 임계 경로가 짧아지고 클록을 올릴 여지가 생긴다(대신 단 수가 늘어 분기 예측 실패 손해 등이 커지는 게 컴아키 파이프라이닝의 트레이드오프).

## 지연 계산 — 트랜지스터를 저항으로, 게이트를 RC로
- **RC 모델**: 켜진 트랜지스터를 저항, 게이트·확산 영역을 정전용량으로 본다. 폭 1인 nMOS의 유효 저항을 $R$이라 하면, 같은 폭 pMOS는 이동도가 낮아 약 $2R$이다. 폭을 $k$배로 키우면 저항은 $R/k$, 정전용량은 $k$배다.
- **크기 맞추기**: 인버터를 nMOS 폭 1, pMOS 폭 2로 만들면 풀업·풀다운 저항이 둘 다 $R$로 같아져 상승·하강 지연이 같다. 이때 입력 정전용량은 $3C$다.
- **NAND2**: nMOS 두 개가 직렬이라 각각 폭 2로 키워야 직렬 저항이 $R$이 된다. pMOS는 병렬이라 폭 2 그대로다. 입력 하나의 정전용량 = 2 + 2 = 4C.
- **NOR2**: pMOS 두 개가 직렬이라 각각 폭 4, nMOS는 폭 1. 입력 하나의 정전용량 = 4 + 1 = 5C. NOR가 같은 구동력을 내는 데 더 크고 느린 이유다.

### Elmore 지연
RC 사다리에서 출력까지의 지연을 근사한다. **각 정전용량 × (전원 쪽에서 그 노드까지 지나는 저항의 합)**을 모두 더한다.
$$t_{pd} \approx \sum_i R_{i,\text{to source}}\, C_i$$
- 예: 저항 1 kΩ — 노드1(10 fF) — 저항 1 kΩ — 노드2(10 fF)
	- 노드1: 1 kΩ × 10 fF = 10 ps, 노드2: (1 + 1) kΩ × 10 fF = 20 ps → $t_{pd}$ ≈ 30 ps
- 직렬 트랜지스터 사이의 중간 노드 정전용량도 이 식에 들어간다. 그래서 같은 NAND3라도 입력 순서에 따라 지연이 다르다(출력에서 가까운 트랜지스터에 늦게 오는 신호를 연결하면 빠르다).

### 논리적 노력 (logical effort)
게이트 지연을 인버터 지연 단위 $\tau$(= $3RC$)로 나타내는 방법이다.
$$d = g\,h + p$$
- $h$(전기적 노력) = 출력 부하 정전용량 / 입력 정전용량. 팬아웃과 같다.
- $g$(논리적 노력) = 같은 출력 전류를 낼 때 그 게이트의 입력 정전용량이 인버터의 몇 배인가.
- $p$(기생 지연) = 자기 출력의 확산 정전용량 때문에 생기는 지연. 인버터를 1로 둔다.

| 게이트 | $g$ | $p$ |
|---|---|---|
| 인버터 | 1 | 1 |
| NAND2 · NAND3 | 4/3 · 5/3 | 2 · 3 |
| NOR2 · NOR3 | 5/3 · 7/3 | 2 · 3 |

- 인버터가 자기와 같은 인버터 4개를 구동하면(FO4) $d = 1 \times 4 + 1 = 5\tau$. 공정 속도를 비교하는 기준 단위로 쓴다.
- 같은 부하 $h$ = 4에서 NAND2는 $\frac{4}{3} \times 4 + 2 \approx 7.3\tau$, NOR2는 $\frac{5}{3} \times 4 + 2 \approx 8.7\tau$다.

**경로 전체 최적화**
- 경로 노력 $F = G\,B\,H$ ($G$ = 각 단 $g$의 곱, $B$ = 분기로 늘어난 부하 배수, $H$ = 마지막 부하 / 첫 입력).
- 단 수 $N$을 정하면 지연이 최소가 되는 것은 단마다 노력이 같을 때다: $\hat f = F^{1/N}$, $D = N F^{1/N} + P$.
- 단당 노력이 4 근처일 때 최적이라서, 최적 단 수는 $\hat N \approx \log_4 F$다.
- **예**: 크기 1인 인버터로 입력 정전용량 64배 부하를 구동
	- 인버터 하나로: $D = 64 + 1 = 65\tau$
	- 인버터 3개(크기 1 → 4 → 16 → 부하 64): $F$ = 64, $\hat f$ = 4, $D = 3 \times 4 + 3 = 15\tau$
	- 큰 부하(클록 선, 칩 밖 출력)를 구동할 때 점점 커지는 버퍼 사슬을 두는 이유다.

## 전력 — 어디서 에너지가 나가나
- **동적 전력**: $P_{dyn} = \alpha\,C\,V_{DD}^2\,f$ ($\alpha$ = 클록당 0→1로 바뀌는 비율). 출력을 한 번 0 → 1로 올릴 때 전원에서 $C V_{DD}^2$을 꺼내고, 절반은 pMOS에서 열로, 절반은 커패시터에 저장했다가 1 → 0일 때 nMOS에서 열로 나간다.
	- 예: $\alpha$ = 0.1, 전체 $C$ = 10 nF, $V_{DD}$ = 1.0 V, $f$ = 2 GHz → $0.1 \times 10^{-8} \times 1 \times 2\times10^9$ = 2 W
- **단락 전력**: 입력이 바뀌는 짧은 순간 pMOS·nMOS가 둘 다 켜져 전원에서 접지로 바로 흐르는 전류. 입력 전환이 느릴수록 커진다. 보통 동적 전력의 일부다.
- **정적(누설) 전력**: $V_{DD} \times I_{leak}$. 동작하지 않아도 나간다([[14-02_MOSFET]]의 누설).
- **줄이는 방법**

| 방법 | 줄이는 항 | 방식 |
|---|---|---|
| 클록 게이팅 | $\alpha$ | 일 없는 블록의 클록을 끈다 |
| DVFS | $V$, $f$ | 일이 적으면 전압·주파수를 함께 낮춘다(동적 전력이 대략 세제곱으로 준다) |
| 다중 $V_t$ 셀 | 누설 | 임계 경로에만 낮은 $V_t$(빠르지만 새는) 셀, 나머지는 높은 $V_t$ 셀 |
| 파워 게이팅 | 누설 | 쓰지 않는 블록의 전원을 슬립 트랜지스터로 끊는다. 다시 켤 때 상태 복원이 필요하다 |
| 다중 전압 영역 | $V$ | 블록마다 다른 전원 전압. 경계에 레벨 시프터가 필요하다 |

## 회로 방식 — static CMOS 말고
| 방식 | 구조 | 장점 | 단점 |
|---|---|---|---|
| static CMOS | pMOS 풀업망 + nMOS 풀다운망 (지금까지 본 것) | 튼튼하고 정적 전력이 거의 없다 | pMOS가 커서 입력 정전용량이 크다 |
| pseudo-nMOS (ratioed) | 풀업을 항상 켜진 약한 pMOS 하나로 | 입력 정전용량이 작다 | 출력이 0일 때 전류가 계속 흐른다. 크기 비율을 맞춰야 0이 제대로 내려간다 |
| 전달 게이트 (transmission gate) | nMOS와 pMOS를 병렬로 둔 스위치 | MUX·XOR를 트랜지스터 몇 개로 만든다 | 구동력이 없어 여러 단을 이으면 느려진다. 버퍼를 사이에 둔다 |
| 동적(dynamic) 논리 | 클록이 0일 때 출력을 1로 미리 충전(precharge), 1일 때 nMOS 망이 조건에 따라 방전(evaluate) | pMOS 망이 없어 빠르고 작다 | 전하 공유·누설로 값이 깨질 수 있어 keeper가 필요하다. 동적 게이트끼리 바로 이으면 틀린 방전이 생긴다 |
| domino 논리 | 동적 게이트 뒤에 정적 인버터 | 출력이 평가 동안 0 → 1로만 바뀌어 다음 단을 안전하게 이을 수 있다 | 반전 논리를 직접 못 만든다 |

- nMOS 하나만으로 된 스위치는 0은 잘 전달하지만 1은 $V_{DD} - V_t$까지만 올린다. pMOS는 반대다. 전달 게이트가 둘을 병렬로 쓰는 이유다.
- 고성능 CPU의 일부 데이터패스가 domino 논리를 썼고, 지금 대부분의 설계는 표준 셀 static CMOS로 합성한다.

## 참고 자료
- [[14-02_MOSFET]] — 여기 쓰인 NMOS·PMOS 스위치 자체의 동작 원리.
- Weste & Harris, *CMOS VLSI Design* 4판 4장(지연 — RC 지연 모델, Elmore 지연, 논리적 노력), 5장(전력 — 동적·정적 전력, 저전력 설계), 9장(조합 회로 설계 — 회로 방식)
- Sutherland, Sproull & Harris, *Logical Effort: Designing Fast CMOS Circuits*(1999)
- [[14-04_Layout_Masks]] — 이 회로가 실리콘 위에 어떤 도형이 되는지.
- [[14-06_EDA_Synthesis_PnR]] — "논리 합성"·"배치·배선"이 이 매핑을 수백만 개 규모로 자동화하는 법.
- Weste·Harris, CMOS VLSI Design 4판 9장 — NAND/NOR 회로, P/N 비율, 논리적 노력(logical effort).
