---
id: 03_CMOS_게이트회로
title: CMOS 게이트 회로 — NAND/NOR가 실제로 어떤 회로인가
type: concept
domain: [fabrication]
status: draft
---

# CMOS 게이트 회로 — NAND/NOR가 실제로 어떤 회로인가
> `02_MOSFET_트랜지스터.md`의 스위치 두 개(NMOS+PMOS)를 어떻게 배선하면 인버터·NAND·NOR가 되는지, 그리고 RTL 코드 한 줄이 정확히 어떤 게이트로 바뀌는지.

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
<text x="200" y="149" text-anchor="middle" font-size="9" fill="var(--sub)">풀다운망 — NMOS 직렬</text>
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
<text x="600" y="54" text-anchor="middle" font-size="9" fill="var(--accent)">풀업망 — PMOS 직렬</text>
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

**RTL 한 줄이 정확히 이 회로가 된다.** Verilog로 `assign y = ~(a & b);`라고 쓰면, 논리 합성 툴이 이걸 라이브러리에 있는 NAND2 셀 인스턴스 하나로 그대로 매핑한다. `&`+`~`는 NAND, `|`+`~`는 NOR로, 이미 그 모양의 셀이 준비돼 있으니 사실상 "갖다 붙이기"다. `assign sum = a ^ b ^ cin;` 같은 전가산기 식은 XOR·AND 게이트 여러 개가 체인으로 이어진 넷리스트가 된다. RTL의 연산자 하나하나가 게이트 하나씩으로 매핑되면서, 식 전체가 게이트들의 그래프로 펼쳐지는 것뿐이다. 이게 `01_설계_파이프라인.md`의 "논리 합성" 단계가 기계적으로 하는 일이다.

**칩이 몇 GHz로 도는지는 이 게이트 체인의 길이가 정한다.** 클록 한 주기 동안 신호가 한 플립플롭에서 다음 플립플롭까지 게이트를 몇 개 거쳐 도달해야 하는데, 이 경로들 중 가장 느린 것을 **임계 경로(critical path)**라 부른다. 예컨대 임계 경로가 게이트 15개를 지나고 게이트 하나당 지연이 20ps면 최소 클록 주기는 300ps(≈3.3GHz)가 상한이다. P&R 단계의 STA(정적 타이밍 분석)가 하는 일이 바로 모든 경로의 지연을 계산해 목표 클록을 만족하는지 확인하는 것이다. 파이프라인을 더 깊게 쪼갤수록 단(stage)당 게이트 수가 줄어 임계 경로가 짧아지고 클록을 올릴 여지가 생긴다(대신 단 수가 늘어 분기 예측 실패 손해 등이 커지는 게 컴아키 파이프라이닝의 트레이드오프).

## 참고 자료
- `02_MOSFET_트랜지스터.md` — 여기 쓰인 NMOS·PMOS 스위치 자체의 동작 원리.
- `04_레이아웃_마스크.md` — 이 회로가 실리콘 위에 어떤 도형이 되는지.
- `06_EDA_합성_PR.md` — "논리 합성"·"배치·배선"이 이 매핑을 수백만 개 규모로 자동화하는 법.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/09_조합회로설계.md` — NAND/NOR 회로, P/N 비율, 논리적 노력(logical effort).
