---
id: 04-02_Pipelining
title: 파이프라이닝 — 명령어 파이프라인 기초
type: concept
domain: [fundamentals]
status: reviewed
related: [기초_ISA_명령어집합, 00_CPU_마이크로아키텍처, 기초_인터럽트_예외, 02_GPU_아키텍처, 01_DSA_도메인특화아키텍처]
---

# 파이프라이닝 — 명령어 파이프라인 기초

## 왜 파이프라인인가
[[02-01_ISA]]의 5단계(Fetch-Decode-Execute-Memory-Writeback)를 한 명령어가 끝난 뒤 다음 명령어를
시작하면(단일 사이클/멀티 사이클 설계) 하드웨어 유닛 대부분이 매 순간 놀고 있다. 파이프라이닝은 세탁기
여러 대를 동시에 돌리듯 서로 다른 명령어가 서로 다른 단계에 동시에 머물게 해 처리량(throughput)을 올린다.

## 5-stage 파이프라인 구조
```
사이클:   1    2    3    4    5    6    7
명령1:   IF   ID   EX   MEM  WB
명령2:        IF   ID   EX   MEM  WB
명령3:             IF   ID   EX   MEM  WB
```
이상적으로는 클럭당 명령어 1개 완료(CPI=1)에 근접 — 실제로는 아래 해저드 때문에 못 미친다.

<figure>
<svg viewBox="0 0 800 270" role="img" aria-label="5-stage 파이프라인 데이터패스와 forwarding 경로">
<defs>
  <marker id="pl1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
  <marker id="pl2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<path d="M156 155 H174" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl1)"/>
<path d="M312 155 H330" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl1)"/>
<path d="M468 155 H486" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl1)"/>
<path d="M624 155 H642" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl1)"/>
<path d="M632 112 C632 40 340 40 340 112" fill="none" stroke="var(--accent)" stroke-width="1.7" stroke-dasharray="5 4" marker-end="url(#pl2)"/>
<text x="492" y="28" text-anchor="middle" font-size="10" fill="var(--accent)">MEM/WB → EX</text>
<path d="M476 112 C476 68 348 68 348 112" fill="none" stroke="var(--accent)" stroke-width="1.7" stroke-dasharray="5 4" marker-end="url(#pl2)"/>
<text x="412" y="58" text-anchor="middle" font-size="10" fill="var(--accent)">EX/MEM → EX</text>
<path d="M632 112 C632 96 540 96 540 112" fill="none" stroke="var(--accent)" stroke-width="1.7" stroke-dasharray="5 4" marker-end="url(#pl2)"/>
<text x="586" y="100" text-anchor="middle" font-size="9" fill="var(--accent)">store data forwarding(MEM/WB→MEM)</text>
<rect x="20" y="112" width="136" height="86" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="88" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">IF</text>
<text x="88" y="163" text-anchor="middle" font-size="10.5" fill="var(--sub)">명령어 메모리</text>
<rect x="176" y="112" width="136" height="86" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="244" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">ID</text>
<text x="244" y="158" text-anchor="middle" font-size="10" fill="var(--sub)">레지스터파일</text>
<text x="244" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">즉치추출</text>
<rect x="332" y="112" width="136" height="86" rx="7" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="400" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">EX</text>
<text x="400" y="163" text-anchor="middle" font-size="10.5" fill="var(--sub)">ALU</text>
<rect x="488" y="112" width="136" height="86" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="556" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">MEM</text>
<text x="556" y="163" text-anchor="middle" font-size="10.5" fill="var(--sub)">데이터메모리</text>
<rect x="644" y="112" width="136" height="86" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="712" y="139" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">WB</text>
<text x="712" y="158" text-anchor="middle" font-size="10" fill="var(--sub)">레지스터파일</text>
<text x="712" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">쓰기</text>
<line x1="20" y1="258" x2="52" y2="258" stroke="var(--sub)" stroke-width="1.5"/>
<text x="60" y="262" font-size="9.5" fill="var(--sub)">실선: 단계 진행</text>
<line x1="190" y1="258" x2="222" y2="258" stroke="var(--accent)" stroke-width="1.7" stroke-dasharray="5 4"/>
<text x="230" y="262" font-size="9.5" fill="var(--sub)">점선: forwarding</text>
</svg>
<figcaption class="figcap">그림 — 5-stage 파이프라인 데이터패스: IF·ID·EX·MEM·WB의 주요 자원과 세 가지 forwarding 경로</figcaption>
</figure>

## 해저드(Hazard) 3종
### 1. 구조적 해저드 (Structural Hazard)
같은 하드웨어 자원(예: 메모리 포트 하나를 IF와 MEM 단계가 동시에 쓰려 함)을 두 단계가 동시에 요구.
해법: 명령어 메모리/데이터 메모리 분리(하버드 구조), 또는 스톨.

### 2. 데이터 해저드 (Data Hazard)
뒤 명령어가 앞 명령어의 결과를 아직 안 나온 시점에 필요로 함.
- **Forwarding(bypassing)**: 결과를 레지스터 파일 기록 전에 필요한 단계로 직접 우회. 거리 1(바로 다음
  명령어, EX/MEM→EX)뿐 아니라 **거리 2 해저드(두 명령어 뒤, MEM/WB→EX)**도 forwarding으로 처리하고,
  **store 명령어가 쓸 데이터 자체**도 forwarding 대상이다 — store가 MEM 단계에 있을 때 그 직전
  선행 명령어는 반드시 **WB 단계(MEM/WB 레지스터)**에 있으므로(같은 파이프라인에서 두 명령어가
  동시에 MEM과 EX/MEM에 있는 건 물리적으로 불가능), 이 경로의 출발지는 **MEM/WB(WB 직전) 레지스터**다
  — 이 세 경로가 다 있어야 forwarding 유닛이 완성된다 (*DDCA 7.5.3, 그림 C.6 "Forwarding of operand
  required by stores during MEM"*).
- **Stall(bubble)**: forwarding으로도 못 메우는 경우(load-use 해저드 — load 결과가 MEM 단계 끝에야
  나오는데 바로 다음 명령어가 EX에서 그걸 써야 하면 forwarding으로도 한 클럭은 못 피함) 파이프라인을
  한 클럭 멈춤.

<figure>
<svg viewBox="0 0 860 350" role="img" aria-label="사이클 1부터 8까지 네 명령어의 파이프라인 겹침과 load-use stall">
<defs>
  <marker id="pl3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<text x="150" y="16" font-size="10" fill="var(--sub)">단위: 사이클</text>
<text x="810" y="16" text-anchor="end" font-size="10" fill="var(--sub)">진행 방향: 왼→오</text>
<path d="M150 25 H810" fill="none" stroke="var(--sub)" stroke-width="1.2" marker-end="url(#pl3)"/>
<rect x="150" y="48" width="630" height="216" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="780" y="48" width="70" height="216" rx="5" fill="var(--inset)" stroke="var(--line-2)" stroke-dasharray="4 3"/>
<text x="185" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">1</text>
<text x="255" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">2</text>
<text x="325" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">3</text>
<text x="395" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">4</text>
<text x="465" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">5</text>
<text x="535" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">6</text>
<text x="605" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">7</text>
<text x="675" y="40" text-anchor="middle" font-size="10" fill="var(--fg)">8</text>
<text x="815" y="40" text-anchor="middle" font-size="10" fill="var(--sub)">9*</text>
<text x="136" y="80" text-anchor="end" font-size="10.5" font-weight="700" fill="var(--fg)">I1: lw</text>
<text x="136" y="128" text-anchor="end" font-size="10.5" font-weight="700" fill="var(--fg)">I2: add</text>
<text x="136" y="176" text-anchor="end" font-size="10.5" font-weight="700" fill="var(--fg)">I3: sub</text>
<text x="136" y="224" text-anchor="end" font-size="10.5" font-weight="700" fill="var(--fg)">I4: and</text>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="153" y="58" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="185" y="81">IF</text>
  <rect x="223" y="58" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="255" y="81">ID</text>
  <rect x="293" y="58" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="325" y="81">EX</text>
  <rect x="363" y="58" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="395" y="81">MEM</text>
  <rect x="433" y="58" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="465" y="81">WB</text>
  <rect x="223" y="106" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="255" y="129">IF</text>
  <rect x="293" y="106" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="325" y="129">ID</text>
  <rect x="363" y="106" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)" stroke-dasharray="4 3"/><text x="395" y="119" font-size="8">ID</text><text x="395" y="130" font-size="6.5">정지(freeze)</text><text x="395" y="139" font-size="6.5" fill="var(--mem)">↳nop가 EX로</text>
  <rect x="433" y="106" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="465" y="129">EX</text>
  <rect x="503" y="106" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="535" y="129">MEM</text>
  <rect x="573" y="106" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="605" y="129">WB</text>
  <rect x="293" y="154" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="325" y="177">IF</text>
  <rect x="363" y="154" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="395" y="177">IF</text>
  <rect x="433" y="154" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="465" y="177">ID</text>
  <rect x="503" y="154" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="535" y="177">EX</text>
  <rect x="573" y="154" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="605" y="177">MEM</text>
  <rect x="643" y="154" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="675" y="177">WB</text>
  <rect x="433" y="202" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="465" y="225">IF</text>
  <rect x="503" y="202" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="535" y="225">ID</text>
  <rect x="573" y="202" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="605" y="225">EX</text>
  <rect x="643" y="202" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="675" y="225">MEM</text>
  <rect x="783" y="202" width="64" height="38" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="815" y="225">WB</text>
</g>
<path d="M395 102 V94" fill="none" stroke="var(--mem)" stroke-width="1.2" stroke-dasharray="3 3"/>
<text x="395" y="286" text-anchor="middle" font-size="9.5" fill="var(--sub)">load-use: 하드웨어가 PC·IF/ID를 얼리고(I2는 ID를 1사이클 더 점유) EX에 nop을 넣는다(★antigravity 검증 반영)</text>
<text x="815" y="286" text-anchor="middle" font-size="9" fill="var(--sub)">* stall 반영</text>
<rect x="150" y="305" width="14" height="14" rx="2" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="172" y="316" font-size="9.5" fill="var(--sub)">단계 점유</text>
<rect x="250" y="305" width="14" height="14" rx="2" fill="var(--accent-soft)" stroke="var(--accent)" stroke-dasharray="3 2"/>
<text x="272" y="316" font-size="9.5" fill="var(--sub)">점선 테두리: ID 정지(frozen) — nop은 EX로</text>
</svg>
<figcaption class="figcap">그림 — 사이클별 명령어 겹침과 load-use 해저드: 1~8사이클 격자에 1사이클 bubble을 넣고, 지연된 I4의 WB는 9사이클로 이어진다</figcaption>
</figure>

### 3. 제어 해저드 (Control Hazard)
분기(branch) 명령어의 결과(branch taken/not-taken, target)가 정해지는 시점은 설계에 따라 다르다 —
간단한 5단계 설계는 ID 단계에서 조기 판정하기도 하고, 더 복잡한 조건이면 EX까지 가기도 한다. 어느
쪽이든 그 판정 전까지 IF는 다음 명령어를 순차로 계속 가져와야 하는 게 문제.
표준 발전 순서(★정정, antigravity 검증 2026-09-08 — DDCA RISC-V edition·COD 4.8 기준)는 다음과 같다:
1. **Stall**: 판정될 때까지 IF를 멈춤 — 가장 단순하지만 매 분기마다 페널티.
2. **정적 분기 예측(static prediction)**: predicted-not-taken 등 — 예측이 맞으면 페널티 없이 진행.
3. **동적 분기 예측(dynamic prediction)**: branch history table(BHT/BTB) 등으로 실행 이력 기반 예측.
- 예측 실패(misprediction) 시 파이프라인 플러시(fetch한 명령어 무효화) — 파이프라인이 깊을수록 페널티 큼.

(참고: **지연 분기(delayed branch)**는 초기 MIPS/SPARC 같은 ISA가 분기 다음 슬롯 1개를 항상 실행하는
것으로 정의해 컴파일러가 채우게 한 임시방편이었으나, 슈퍼스칼라·깊은 파이프라인에서 복잡도가 폭발해
현대 ISA(RISC-V, ARMv8)에서는 쓰지 않는다 — 이 노트가 근거로 삼는 DDCA RISC-V edition에는 해법으로
나오지 않는다. "기본 해법"이 아니라 역사적 참고 사항으로만 알아둘 것.)

<figure>
<svg viewBox="0 0 900 270" role="img" aria-label="제어 해저드에서 분기 예측 성공과 실패의 페널티 비교">
<defs>
  <marker id="pl4" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
  <pattern id="pl5" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <line x1="0" y1="0" x2="0" y2="8" stroke="var(--sub)" stroke-width="2" stroke-opacity="0.55"/>
  </pattern>
</defs>
<rect x="18" y="18" width="414" height="224" rx="9" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="468" y="18" width="414" height="224" rx="9" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="225" y="46" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">① 예측 성공</text>
<text x="675" y="46" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">② 예측 실패</text>
<text x="225" y="64" text-anchor="middle" font-size="9.5" fill="var(--sub)">예측 경로 = 실제 경로</text>
<text x="675" y="64" text-anchor="middle" font-size="9.5" fill="var(--sub)">잘못 가져온 명령어를 플러시</text>
<rect x="42" y="98" width="92" height="52" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="88" y="121" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">분기 B</text>
<text x="88" y="138" text-anchor="middle" font-size="9" fill="var(--sub)">판정</text>
<path d="M140 124 H158" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl4)"/>
<rect x="164" y="98" width="92" height="52" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="210" y="121" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">T1</text>
<text x="210" y="138" text-anchor="middle" font-size="9" fill="var(--sub)">예측 target</text>
<path d="M262 124 H280" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl4)"/>
<rect x="286" y="98" width="92" height="52" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="332" y="121" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">T2</text>
<text x="332" y="138" text-anchor="middle" font-size="9" fill="var(--sub)">정상 진행</text>
<text x="225" y="195" text-anchor="middle" font-size="12" font-weight="700" fill="var(--accent)">페널티 0</text>
<text x="225" y="216" text-anchor="middle" font-size="9.5" fill="var(--sub)">플러시 없음 · 다음 명령어 계속 fetch</text>
<rect x="486" y="98" width="78" height="52" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="525" y="121" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">분기 B</text>
<text x="525" y="138" text-anchor="middle" font-size="9" fill="var(--sub)">판정</text>
<path d="M570 124 H580" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl4)"/>
<rect x="586" y="98" width="78" height="52" rx="6" fill="var(--sub)" fill-opacity="0.18" stroke="var(--sub)" stroke-opacity="0.7"/>
<rect x="586" y="98" width="78" height="52" rx="6" fill="url(#pl5)"/>
<text x="625" y="119" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--sub)">W1</text>
<text x="625" y="136" text-anchor="middle" font-size="8.5" fill="var(--sub)">무효화</text>
<path d="M670 124 H680" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pl4)"/>
<rect x="686" y="98" width="78" height="52" rx="6" fill="var(--sub)" fill-opacity="0.18" stroke="var(--sub)" stroke-opacity="0.7"/>
<rect x="686" y="98" width="78" height="52" rx="6" fill="url(#pl5)"/>
<text x="725" y="119" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--sub)">W2</text>
<text x="725" y="136" text-anchor="middle" font-size="8.5" fill="var(--sub)">무효화</text>
<path d="M770 124 H780" fill="none" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#pl4)"/>
<rect x="786" y="98" width="78" height="52" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="825" y="119" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">T1</text>
<text x="825" y="136" text-anchor="middle" font-size="8.5" fill="var(--sub)">정답 target</text>
<path d="M598 108 L652 140 M652 108 L598 140 M698 108 L752 140 M752 108 L698 140" fill="none" stroke="var(--sub)" stroke-width="1.4"/>
<text x="675" y="195" text-anchor="middle" font-size="12" font-weight="700" fill="var(--accent)">페널티 = 플러시된 명령어 수</text>
<text x="675" y="216" text-anchor="middle" font-size="9.5" fill="var(--sub)">예시: W1·W2 두 개 → 2사이클 손실</text>
</svg>
<figcaption class="figcap">그림 — 제어 해저드 페널티: 예측 성공은 0, 실패는 잘못 fetch한 명령어를 무효화한 수만큼 진행이 지연된다</figcaption>
</figure>

## 해저드 예시 모음
가정: RISC-V 5단계(IF·ID·EX·MEM·WB), 레지스터 파일은 앞 반 사이클에 쓰고 뒤 반 사이클에 읽는다. 분기는 따로 적지 않으면 EX에서 판정하고, not-taken으로 예측한다.

| 경우 | 예 | 해결 | stall (forwarding 있음) | stall (forwarding 없음) |
|---|---|---|---|---|
| RAW 거리 1 | `add x1` → `sub ..,x1` | EX/MEM → EX | 0 | 2 |
| RAW 거리 2 | `add x1` → 1개 → `or ..,x1` | MEM/WB → EX | 0 | 1 |
| RAW 거리 3 | `add x1` → 2개 → `xor ..,x1` | 레지스터 파일 쓰기·읽기 반 사이클 분리 | 0 | 0 |
| load-use | `lw x1` → `add ..,x1` | MEM/WB → EX + 1사이클 대기 | 1 | 2 |
| load → store 데이터 | `lw x1` → `sw x1,..` | MEM/WB → MEM | 0 (이 경로가 없으면 1) | 2 |
| 구조: 메모리 포트 하나 | `lw`의 MEM과 뒤 명령의 IF | 명령·데이터 캐시 분리 | 1 | 1 |
| 구조: 파이프라인 없는 연산기 | `div` → `div` (L사이클 점유) | 연산기를 파이프라인화·복제 | L − 1 | L − 1 |
| 제어: 분기 EX 판정 | `beq` taken | 예측 + 플러시 | 2 | 2 |
| 제어: 분기 ID 판정 | `beq` taken | 비교기를 ID로 당김 | 1 | 1 |
| 분기 ID 판정 + 바로 앞 ALU 결과 | `add x1` → `beq x1,..` | ID로 forwarding | 1 | 2 |
| 분기 ID 판정 + 바로 앞 load | `lw x1` → `beq x1,..` | ID로 forwarding | 2 | 2 |

### 데이터 해저드
**① RAW 거리 1 — forwarding으로 0사이클**
```
                  1    2    3    4    5    6
add x1,x2,x3      IF   ID   EX   MEM  WB
sub x4,x1,x5           IF   ID   EX   MEM  WB
```
- add의 결과는 3사이클 끝에 EX/MEM 레지스터에 있다. sub의 EX(4사이클)가 그 값을 바로 받는다.
- forwarding이 없으면 sub는 add가 WB하는 5사이클에 ID에서 읽어야 한다 → ID를 3사이클에서 5사이클로 미룬다 → stall 2.

**② RAW 거리 2 — MEM/WB에서 가져온다**
```
                  1    2    3    4    5    6    7
add x1,x2,x3      IF   ID   EX   MEM  WB
and x6,x7,x8           IF   ID   EX   MEM  WB
or  x9,x1,x10               IF   ID   EX   MEM  WB
```
- or의 EX(5사이클)에서 add 결과는 MEM/WB 레지스터에 있다 → forwarding, stall 0.
- forwarding이 없으면 or의 ID를 5사이클로 한 칸 미룬다 → stall 1.

**③ RAW 거리 3 — 레지스터 파일만으로 해결**
- 3개 뒤 명령의 ID가 앞 명령의 WB와 같은 사이클이다. 앞 반에 쓰고 뒤 반에 읽으므로 forwarding 없이도 stall 0.

**④ load-use — forwarding이 있어도 1사이클**
```
                  1    2    3    4    5    6    7
lw  x1,0(x2)      IF   ID   EX   MEM  WB
add x3,x1,x4           IF   ID   ID*  EX   MEM  WB      * 같은 ID에 한 번 더 머묾(bubble)
```
- 읽은 값은 4사이클(MEM) 끝에야 나온다. add의 EX가 4사이클이면 같은 사이클이라 받을 수 없다 → EX를 5사이클로 미루고 MEM/WB → EX로 받는다.
- 감지 조건: ID/EX의 명령이 load이고, 그 목적 레지스터가 ID에 있는 명령의 rs1 또는 rs2와 같을 때.

**⑤ load → store 데이터**
```
                  1    2    3    4    5    6
lw  x1,0(x2)      IF   ID   EX   MEM  WB
sw  x1,4(x3)           IF   ID   EX   MEM  WB
```
- sw는 저장할 값을 MEM(5사이클)에서야 쓴다. 그때 lw 결과는 MEM/WB에 있다 → MEM/WB → MEM 경로가 있으면 stall 0.
- 교과서의 기본 hazard detection unit은 rs2까지 load-use로 검사해서 이 경우에도 1사이클 멈춘다.

**⑥ 컴파일러가 순서를 바꿔 load-use 없애기**
`a = b + e; c = b + f;` (x31 = 베이스 주소)
```
원래 순서 (load-use 2번 → 13사이클)      바꾼 순서 (0번 → 11사이클)
lw  x1,0(x31)                            lw  x1,0(x31)
lw  x2,8(x31)                            lw  x2,8(x31)
add x3,x1,x2    ← x2 load-use            lw  x4,16(x31)
sw  x3,24(x31)                           add x3,x1,x2
lw  x4,16(x31)                           sw  x3,24(x31)
add x5,x1,x4    ← x4 load-use            add x5,x1,x4
sw  x5,32(x31)                           sw  x5,32(x31)
```
- 명령 7개의 이상적 사이클 = 5 + (7 − 1) = 11. 원래 순서는 stall 2번이 더해져 13.

**⑦ WAR·WAW는 이 파이프라인에서 생기지 않는다**
- 5단계 in-order에서는 읽기는 항상 ID, 쓰기는 항상 WB이고 순서대로 진행한다. 뒤 명령이 앞 명령보다 먼저 쓸 수 없다.
- 지연이 다른 연산기(긴 FP 연산 등)를 섞거나 비순차로 실행하면 생긴다. 이때는 리네이밍으로 없앤다([[04-08_CPU_Microarchitecture_OoO]]).

### 구조적 해저드
**⑧ 메모리 포트가 하나뿐일 때**
```
                  1    2    3    4    5
lw  x1,0(x2)      IF   ID   EX   MEM  WB
I2                     IF   ID   EX   MEM
I3                          IF   ID   EX
I4                               --   IF        4사이클: lw의 MEM과 I4의 IF가 같은 메모리를 원함
```
- I4의 IF를 한 사이클 미룬다 → stall 1. 명령 캐시와 데이터 캐시를 나누면 사라진다.

**⑨ 파이프라인이 없는 연산기**
- 나눗셈기가 EX를 L사이클 동안 붙잡으면, 바로 뒤의 나눗셈은 L − 1사이클 기다린다. 예: L = 4면 stall 3.

### 제어 해저드
**⑩ 분기를 EX에서 판정 — taken이면 2사이클**
```
                  1    2    3    4    5    6
beq x1,x2,L       IF   ID   EX   MEM  WB
(다음 명령 1)          IF   ID   ✗                  잘못 가져온 명령 → 플러시
(다음 명령 2)               IF   ✗
L: (목표)                        IF   ID   EX
```
- 판정은 3사이클 끝, 목표 명령의 IF는 4사이클 → 버린 명령 2개 = 페널티 2.
- 비교기와 목표 주소 계산을 ID로 당기면 페널티 1.

**⑪ 분기를 ID에서 판정할 때 바로 앞 명령에 의존**
- `add x1,...` 바로 뒤 `beq x1,...`: add의 결과는 EX 끝에야 나오는데 beq는 ID에서 비교해야 한다 → stall 1.
- `lw x1,...` 바로 뒤 `beq x1,...`: 값이 MEM 끝에 나온다 → stall 2.

**⑫ 점프**
- `jal`: 목표 = PC + 즉시값이라 ID에서 안다. BTB가 없으면 순서대로 가져온 다음 명령 1개를 버린다.
- `jalr`: 목표가 레지스터 값이라 분기처럼 EX까지 가야 안다.

### 해저드를 CPI로 합치기
- 예: load가 명령의 25%, 그중 40%가 바로 다음 명령에서 사용된다. 분기가 15%, 그중 60%가 taken이고, not-taken 예측에 페널티는 2다.
$$CPI = 1 + \underbrace{0.25 \times 0.4 \times 1}_{\text{load-use}} + \underbrace{0.15 \times 0.6 \times 2}_{\text{분기}} = 1 + 0.10 + 0.18 = 1.28$$

## 성능 모델
```
Speedup(이상적) = 파이프라인 단계 수
실제 CPI = 1 + stall_cycles_per_instruction
```
깊은 파이프라인(superpipelining)은 클럭을 올릴 수 있지만 해저드 페널티(특히 분기 미스예측)도 커진다 —
설계는 이 트레이드오프를 클럭 목표·워크로드 분기 빈도에 맞춰 정한다.

## 예외/인터럽트와 파이프라인
**정밀 예외(precise exception)**: 예외를 일으킨 명령어(당해 명령어) 이전 것은 전부 완료된 것처럼,
그 명령어와 이후 것은 아직 전혀 실행 안 된 것처럼 아키텍처 상태(레지스터·메모리)가 보이게 만드는 것.
★정정(antigravity 검증, 2026-09-08): "이전 것은 완료, 이후는 전부 무효"는 **Trap과 Fault 둘 다에
공통인 정밀 예외의 불변식**이다(Smith & Pleszkun 1988, *Computer Architecture: A Quantitative
Approach* 3.3) — 이후 명령어가 전부 무효화되는 건 어느 쪽이든 똑같다. 둘의 진짜 차이는 **당해
명령어 자체의 처리 방식과 복귀 주소(EPC)**다:
- **Trap**(시스템콜처럼 소프트웨어가 의도한 것): 당해 명령어까지 완료하고 **다음 명령어(PC+4)**로 복귀.
- **Fault**(0으로 나누기·page fault처럼 실행 중 감지된 문제): 당해 명령어를 **미완료 상태로 취소**하고
  **그 명령어 자체(PC)**로 복귀해 문제 해결 후 재시작.
In-order 파이프라인이라고 이게 저절로 쉬운 것도 아니다 — 서로 다른 단계(예: 앞선 명령어의 EX 단계
오버플로 vs 뒤 명령어의 MEM 단계 page fault)에서 예외가 **프로그램 순서와 다른 타이밍**에 감지될 수
있어서, 하드웨어가 "감지된 순서"가 아니라 "프로그램 순서"대로 예외를 보고하도록 별도로 신경 써야
한다(*COD 4.9 / Computer Architecture: A Quantitative Approach 3.3 · Smith & Pleszkun 1988*).
비순차실행(OoO, [[04-08_CPU_Microarchitecture_OoO]])에서는 이 문제가 훨씬 커져 재정렬 버퍼(ROB) 같은 별도
장치가 필요하다. 이게 [[06-01_Interrupts_Exceptions]]·운영체제(DCSS301)의 "인터럽트 핸들러가 정확한 지점에서
재개해야 한다"는 요구의 하드웨어 쪽 절반이다.

## 더 깊이 — 이 위에 쌓이는 심화 노트
여기서 다룬 5단계 in-order 파이프라인은 "명령어 1개씩, 순서대로"가 전제다. 실제 논문·현대 CPU는 이걸 넘어선다:
- [[04-08_CPU_Microarchitecture_OoO]] — 비순차실행(OoO): 이 노트가 "정밀 예외가 어렵다"고만 적어둔 그 문제를 재정렬 버퍼(ROB)로 실제로 푸는 구현. in-order 5단계에서 OoO로 가는 게 곧 이 노트의 다음 장.
- [[07-01_GPU_Architecture]] — SIMT(Single Instruction Multiple Thread)는 파이프라인을 "명령어 1개"가 아니라 "워프(warp) 단위"로 확장한 것. 이 노트의 해저드 개념(특히 제어 해저드)이 워프 분기(branch divergence)로 다시 등장.
- [[08-01_DSA]] — 범용 파이프라인 대신 특정 연산(행렬곱 등)에 맞춘 파이프라인을 아예 새로 설계하는 접근 — 이 노트가 다룬 "일반 5단계"가 왜 AI 가속기엔 안 맞는지의 출발점.

## 여기서 겹치는 과목
- COSE222(컴퓨터구조) — 이 챕터가 사실상 과목의 핵심 챕터
- DCSS301(운영체제) — 인터럽트/컨텍스트 스위치가 파이프라인 상태를 어떻게 저장·복원하는지의 배경
- COSE321(컴퓨터시스템설계) — ARM Cortex-A 코어의 실제 파이프라인 깊이·구현체 사례

## TODO(검증 필요)
- Load-use 해저드가 forwarding만으로 안 풀리는 이유(타이밍 다이어그램)
- 실제 RISC-V 5단계 데이터패스에서 forwarding 유닛 위치(EX 입력 mux)

## 신뢰 가능한 출처와 검증 상태
- 본문 근거: DDCA(Harris & Harris, RISC-V edition) Ch.7, COD 4.7–4.9에 연결된 교육용 정리.
- 2026-09-08 antigravity 반증 검증 2라운드 완료. 2차 라운드는 실제 Hennessy&Patterson *Computer
  Architecture: A Quantitative Approach* 부록 C(Pipelining Basic and Intermediate Concepts)의
  그림 C.6·C.8·C.9·C.10을 직접 대조해 정정 — 사이클 수·해저드 배치는
  여전히 교육용 단순화지만 메커니즘(forwarding 출발지·Fault/Trap 정의·stall 하드웨어 동작)은
  원서 근거로 확인됨.
