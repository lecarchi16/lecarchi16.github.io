---
id: 05-04_DRAM_Organization
title: DRAM 내부 구조와 명령 흐름 (기초)
type: mechanism
domain: [fundamentals]
status: draft
source: ['표준 교과서 지식 — 타이밍 수치는 자릿수 예시, 세대별 검증 필요', 'Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/메모리_DDR4/Micron_DDR4_8Gb.pdf (Figure 14 Simplified State Diagram, p.36)']
related: [04_DDR_LPDDR, 04_HBM, 04_PIM, 기초_캐시_메모리계층]
last_verified: '2026-09-09'
---

# DRAM 내부 구조와 명령 흐름 (기초)

## 1. 한 문장 정의

DRAM은 한 번에 셀 하나를 바로 읽는 메모리가 아니라, bank에서 한 행(row)을 row buffer(sense amplifier)에 먼저 열어 둔 뒤 필요한 열(column)을 읽거나 쓰는 메모리다.

## 2. 이 개념이 필요한 이유

PIM 논문은 bank 안팎에 연산을 붙이고 ACTIVATE·READ/WRITE와 어떻게 겹치는지 다룬다. HBM 논문은 적층과 넓은 인터페이스 위에서 같은 bank·row 동작을 얼마나 병렬화하는지 다룬다. CXL 논문은 메모리를 확장하거나 풀링해도 실제 요청 지연이 channel·rank·bank의 DRAM 명령 흐름에 걸려 있음을 다룬다.

그래서 논문에서 보이는 **뱅크 충돌**과 **row buffer 상태**는 단순한 구현 세부사항이 아니다. 어느 요청이 어느 bank로 가는지, 현재 열린 row가 다음 요청과 같은지에 따라 성능과 전력이 함께 달라지는 핵심 병목이다.

## 3. 전체 구조 대표 다이어그램

<figure>
<svg viewBox="0 0 800 380" role="img" aria-label="DRAM 계층구조와 계층별 병렬화">
<defs><marker id="dram1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="400" y="22" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">주소·명령 경로: Channel → Rank → Bank → Row/Column → Row buffer</text>
<text x="166" y="42" text-anchor="middle" font-size="9" fill="var(--sub)">rank 선택</text>
<text x="322" y="42" text-anchor="middle" font-size="9" fill="var(--sub)">bank 주소</text>
<text x="478" y="42" text-anchor="middle" font-size="9" fill="var(--sub)">행 주소</text>
<text x="634" y="42" text-anchor="middle" font-size="9" fill="var(--sub)">열 선택</text>
<rect x="18" y="54" width="140" height="126" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="88" y="82" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">Channel</text>
<text x="88" y="107" text-anchor="middle" font-size="10" fill="var(--sub)">독립 데이터 경로</text>
<text x="88" y="123" text-anchor="middle" font-size="10" fill="var(--sub)">채널 간 병렬화</text>
<rect x="30" y="145" width="116" height="20" rx="4" fill="var(--mem)" stroke="var(--mem)"/>
<text x="88" y="159" text-anchor="middle" font-size="9" fill="var(--fg)">controller · PHY</text>
<path d="M158 117 H174" fill="none" stroke="var(--sub)" marker-end="url(#dram1)"/>
<rect x="174" y="54" width="140" height="126" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="244" y="82" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">Rank</text>
<text x="244" y="107" text-anchor="middle" font-size="10" fill="var(--sub)">여러 DRAM 칩 묶음</text>
<text x="244" y="123" text-anchor="middle" font-size="10" fill="var(--sub)">rank interleaving</text>
<rect x="186" y="145" width="116" height="20" rx="4" fill="var(--mem)" stroke="var(--mem)"/>
<text x="244" y="159" text-anchor="middle" font-size="9" fill="var(--fg)">공유 명령·주소선</text>
<path d="M314 117 H330" fill="none" stroke="var(--sub)" marker-end="url(#dram1)"/>
<rect x="330" y="54" width="140" height="126" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="82" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">Bank</text>
<text x="400" y="107" text-anchor="middle" font-size="10" fill="var(--sub)">독립 상태기계</text>
<text x="400" y="123" text-anchor="middle" font-size="10" fill="var(--sub)">bank-level 병렬화</text>
<rect x="342" y="145" width="116" height="20" rx="4" fill="var(--mem)" stroke="var(--mem)"/>
<text x="400" y="159" text-anchor="middle" font-size="9" fill="var(--fg)">row buffer 보유</text>
<path d="M470 117 H486" fill="none" stroke="var(--sub)" marker-end="url(#dram1)"/>
<rect x="486" y="54" width="140" height="126" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="556" y="82" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Row / Column</text>
<text x="556" y="107" text-anchor="middle" font-size="10" fill="var(--sub)">cell array</text>
<text x="556" y="123" text-anchor="middle" font-size="10" fill="var(--sub)">row는 크게, column은 일부</text>
<rect x="498" y="145" width="116" height="20" rx="4" fill="var(--mem)" stroke="var(--mem)"/>
<text x="556" y="159" text-anchor="middle" font-size="9" fill="var(--fg)">셀 배열</text>
<path d="M626 117 H642" fill="none" stroke="var(--sub)" marker-end="url(#dram1)"/>
<rect x="642" y="54" width="140" height="126" rx="6" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="712" y="82" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Row buffer</text>
<text x="712" y="107" text-anchor="middle" font-size="10" fill="var(--sub)">sense amplifier</text>
<text x="712" y="123" text-anchor="middle" font-size="10" fill="var(--sub)">활성 row 재사용</text>
<rect x="654" y="145" width="116" height="20" rx="4" fill="var(--mem)" stroke="var(--mem)"/>
<text x="712" y="159" text-anchor="middle" font-size="9" fill="var(--fg)">열린 row 유지</text>
<rect x="18" y="208" width="764" height="122" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="36" y="232" font-size="11" font-weight="700" fill="var(--fg)">계층별로 나뉘는 병렬화</text>
<text x="36" y="256" font-size="10" fill="var(--sub)">Channel / Rank</text>
<text x="168" y="256" font-size="10" fill="var(--sub)">경로와 칩 묶음 단위로 요청을 분산한다</text>
<text x="36" y="279" font-size="10" fill="var(--sub)">Bank</text>
<text x="168" y="279" font-size="10" fill="var(--sub)">독립 row buffer와 상태기계로 요청을 겹친다</text>
<text x="36" y="302" font-size="10" fill="var(--sub)">Row / Column</text>
<text x="168" y="302" font-size="10" fill="var(--sub)">row는 크게 열고, column은 필요한 burst만 선택한다</text>
<text x="36" y="322" font-size="10" fill="var(--sub)">Row buffer</text>
<text x="168" y="322" font-size="10" fill="var(--sub)">같은 row의 다음 column 접근을 연결한다</text>
</svg>
<figcaption class="figcap">그림 — DRAM 요청이 Channel·Rank·Bank를 거쳐 cell array와 row buffer에 도달하는 계층 구조와 각 계층의 병렬화 단위</figcaption>
</figure>

Channel은 독립된 데이터 경로, rank는 그 경로에 연결된 DRAM 칩 묶음, bank는 서로 다른 명령을 겹쳐 처리할 수 있는 독립 상태 단위다. Bank 내부에서는 row 전체를 열어 row buffer에 유지하고, column 주소로 그중 일부를 선택한다.

실제 주소가 channel·rank·bank·row·column으로 나뉘는 방식은 메모리 컨트롤러와 제품에 따라 달라질 수 있다. 논문에서 주소 매핑을 따로 정의하는 이유도 이 계층에 요청을 어떻게 흩어 놓는지가 병렬성과 충돌을 바꾸기 때문이다.

<figure>
<svg viewBox="0 0 800 440" role="img" aria-label="메모리 컨트롤러에서 DIMM·랭크·DRAM 칩·뱅크 그룹·뱅크로 들어가는 포함 구조와 뱅크 하나의 셀 배열·row buffer 확대">
<defs><marker id="wdr0" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<!-- 왼쪽: 메모리 시스템 -->
<rect x="16" y="28" width="404" height="400" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="28" y="48" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">메모리 시스템 (DDR4 기준)</text>
<rect x="28" y="58" width="380" height="26" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="218" y="75" text-anchor="middle" font-size="10" fill="var(--fg)">메모리 컨트롤러 (CPU 다이 안)</text>
<path d="M218 84 V102" fill="none" stroke="var(--sub)" marker-end="url(#wdr0)"/>
<text x="228" y="97" font-size="9" fill="var(--sub)">채널 — 64비트 데이터 버스 + 명령·주소선</text>
<rect x="28" y="106" width="380" height="86" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="40" y="123" font-size="10" font-weight="700" fill="var(--fg)">DIMM · 랭크 0</text>
<text x="132" y="123" font-size="9" fill="var(--sub)">x8 칩 8개가 64비트를 8비트씩 나눠 맡는다</text>
<g font-size="9" text-anchor="middle" fill="var(--fg)">
  <rect x="40" y="134" width="40" height="40" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="60" y="158">칩 0</text>
  <rect x="86" y="134" width="40" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="106" y="158">칩 1</text>
  <rect x="132" y="134" width="40" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="152" y="158">칩 2</text>
  <rect x="178" y="134" width="40" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="198" y="158">칩 3</text>
  <rect x="224" y="134" width="40" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="244" y="158">칩 4</text>
  <rect x="270" y="134" width="40" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="290" y="158">칩 5</text>
  <rect x="316" y="134" width="40" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="336" y="158">칩 6</text>
  <rect x="362" y="134" width="40" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="382" y="158">칩 7</text>
</g>
<path d="M40 174 L28 222" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<path d="M80 174 L408 222" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<rect x="28" y="222" width="380" height="194" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="40" y="240" font-size="10" font-weight="700" fill="var(--fg)">DRAM 칩 하나 (x8)</text>
<text x="160" y="240" font-size="9" fill="var(--sub)">뱅크 그룹 4개 × 뱅크 4개 = 뱅크 16개</text>
<g font-size="9" fill="var(--sub)">
  <rect x="40" y="252" width="172" height="72" rx="5" fill="var(--inset)" stroke="var(--line-2)"/><text x="48" y="266">뱅크 그룹 0</text>
  <rect x="224" y="252" width="172" height="72" rx="5" fill="var(--inset)" stroke="var(--line-2)"/><text x="232" y="266">뱅크 그룹 1</text>
  <rect x="40" y="334" width="172" height="72" rx="5" fill="var(--inset)" stroke="var(--line-2)"/><text x="48" y="348">뱅크 그룹 2</text>
  <rect x="224" y="334" width="172" height="72" rx="5" fill="var(--inset)" stroke="var(--line-2)"/><text x="232" y="348">뱅크 그룹 3</text>
</g>
<g fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)">
  <rect x="48" y="276" width="34" height="34" rx="3"/><rect x="89" y="276" width="34" height="34" rx="3"/><rect x="130" y="276" width="34" height="34" rx="3"/><rect x="171" y="276" width="34" height="34" rx="3"/>
  <rect x="232" y="276" width="34" height="34" rx="3"/><rect x="273" y="276" width="34" height="34" rx="3"/><rect x="314" y="276" width="34" height="34" rx="3"/>
  <rect x="48" y="358" width="34" height="34" rx="3"/><rect x="89" y="358" width="34" height="34" rx="3"/><rect x="130" y="358" width="34" height="34" rx="3"/><rect x="171" y="358" width="34" height="34" rx="3"/>
  <rect x="232" y="358" width="34" height="34" rx="3"/><rect x="273" y="358" width="34" height="34" rx="3"/><rect x="314" y="358" width="34" height="34" rx="3"/><rect x="355" y="358" width="34" height="34" rx="3"/>
</g>
<rect x="355" y="276" width="34" height="34" rx="3" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<!-- 확대 표시 -->
<path d="M389 276 L440 28" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<path d="M389 310 L440 428" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<!-- 오른쪽: 뱅크 하나 -->
<rect x="440" y="28" width="344" height="400" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="452" y="48" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">확대 — 뱅크 하나</text>
<text x="456" y="66" font-size="9" fill="var(--sub)">ACT: 행 주소</text>
<text x="768" y="66" text-anchor="end" font-size="9" fill="var(--sub)">셀 = 트랜지스터 1 + 커패시터 1</text>
<rect x="456" y="74" width="40" height="226" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="476" y="187" text-anchor="middle" font-size="10" fill="var(--fg)" transform="rotate(-90 476 187)">행 디코더</text>
<rect x="504" y="74" width="264" height="226" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<g stroke="var(--line-2)" stroke-width="1">
  <path d="M504 98 H768 M504 126 H768 M504 182 H768 M504 210 H768 M504 238 H768 M504 266 H768"/>
  <path d="M528 74 V300 M556 74 V300 M584 74 V300 M612 74 V136 M612 152 V300 M640 74 V136 M640 152 V300 M668 74 V136 M668 152 V300 M696 74 V136 M696 152 V300 M724 74 V136 M724 152 V300 M752 74 V136 M752 152 V300"/>
</g>
<path d="M496 154 H768" stroke="var(--accent)" stroke-width="2.5"/>
<rect x="598" y="136" width="160" height="16" rx="3" fill="var(--card)"/>
<text x="678" y="147" text-anchor="middle" font-size="9" fill="var(--accent)">ACT로 연 행 (워드라인 하나)</text>
<rect x="504" y="310" width="264" height="32" rx="4" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/>
<text x="636" y="324" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">센스 앰프 = row buffer</text>
<text x="636" y="337" text-anchor="middle" font-size="9" fill="var(--sub)">열린 행 전체(칩당 1KB)를 붙잡아 둔다</text>
<text x="456" y="370" font-size="9" fill="var(--sub)">열 주소</text>
<path d="M488 367 H500" fill="none" stroke="var(--sub)" marker-end="url(#wdr0)"/>
<rect x="504" y="354" width="264" height="26" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="636" y="371" text-anchor="middle" font-size="10" fill="var(--fg)">열 디코더 — READ/WRITE가 고른 열만 통과</text>
<path d="M636 380 V390" fill="none" stroke="var(--sub)" marker-end="url(#wdr0)"/>
<rect x="566" y="394" width="140" height="24" rx="4" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="636" y="410" text-anchor="middle" font-size="10" fill="var(--fg)">데이터 I/O (8비트 × burst 8)</text>
</svg>
<figcaption class="figcap">그림 — 메모리 컨트롤러 → 채널 → DIMM·랭크 → DRAM 칩 → 뱅크 그룹 → 뱅크로 들어가는 포함 구조. 오른쪽은 뱅크 하나: ACT가 행 하나를 열어 센스 앰프(row buffer)로 읽어 오고, READ/WRITE가 그중 열만 골라 내보내며, PRE가 행을 닫는다</figcaption>
</figure>

## 4. 단계별 동작 다이어그램

<figure>
<svg viewBox="0 0 800 385" role="img" aria-label="DRAM ACTIVATE READ WRITE PRECHARGE 명령 흐름과 타이밍 파라미터">
<defs><marker id="dram2c" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--cmp)"/></marker><marker id="dram2d" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--mem)"/></marker></defs>
<text x="400" y="21" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">시간 →</text>
<text x="744" y="21" text-anchor="end" font-size="9" fill="var(--sub)">상대 시간축 · ns 값 아님</text>
<path d="M145 34 H780" fill="none" stroke="var(--line-2)"/>
<text x="18" y="75" font-size="11" font-weight="700" fill="var(--fg)">명령/제어</text>
<rect x="156" y="48" width="100" height="46" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="206" y="69" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">ACTIVATE</text>
<text x="206" y="85" text-anchor="middle" font-size="10" fill="var(--sub)">row A 열기</text>
<path d="M256 71 H332" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram2c)"/>
<text x="294" y="65" text-anchor="middle" font-size="10" fill="var(--sub)">tRCD</text>
<rect x="332" y="48" width="126" height="46" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="395" y="69" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">READ / WRITE</text>
<text x="395" y="85" text-anchor="middle" font-size="10" fill="var(--sub)">column k 접근</text>
<path d="M458 71 H548" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram2c)"/>
<rect x="548" y="48" width="112" height="46" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="604" y="69" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">PRECHARGE</text>
<text x="604" y="85" text-anchor="middle" font-size="10" fill="var(--sub)">row buffer 비우기</text>
<path d="M660 71 H700" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram2c)"/>
<text x="680" y="65" text-anchor="middle" font-size="10" fill="var(--sub)">tRP</text>
<rect x="700" y="48" width="80" height="46" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="740" y="69" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">ACT</text>
<text x="740" y="85" text-anchor="middle" font-size="10" fill="var(--sub)">row B</text>
<text x="18" y="163" font-size="11" font-weight="700" fill="var(--fg)">row buffer</text>
<rect x="145" y="137" width="111" height="42" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="200" y="162" text-anchor="middle" font-size="11" fill="var(--sub)">idle</text>
<rect x="256" y="137" width="292" height="42" rx="5" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="402" y="162" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">row A 활성 · sense amplifier 유지</text>
<rect x="548" y="137" width="112" height="42" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="604" y="162" text-anchor="middle" font-size="10" fill="var(--fg)">활성 row 종료</text>
<rect x="660" y="137" width="40" height="42" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="680" y="162" text-anchor="middle" font-size="9" fill="var(--sub)">idle</text>
<rect x="700" y="137" width="80" height="42" rx="5" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="740" y="162" text-anchor="middle" font-size="11" fill="var(--fg)">row B</text>
<path d="M206 94 V137" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram2c)"/>
<path d="M604 94 V137" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram2c)"/>
<text x="18" y="251" font-size="11" font-weight="700" fill="var(--fg)">데이터 버스</text>
<path d="M402 179 C402 205 470 205 470 234" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram2d)"/>
<text x="420" y="230" font-size="10" fill="var(--sub)">data</text>
<rect x="470" y="234" width="90" height="42" rx="5" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="515" y="251" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">data burst</text>
<text x="515" y="267" text-anchor="middle" font-size="9" fill="var(--sub)">READ / WRITE</text>
<path d="M395 204 V218 M470 204 V218 M395 211 H470" fill="none" stroke="var(--sub)"/>
<text x="388" y="200" text-anchor="end" font-size="10" fill="var(--sub)">tCL (READ)</text>
<text x="470" y="297" text-anchor="middle" font-size="10" fill="var(--sub)">READ: row buffer → I/O</text>
<text x="470" y="314" text-anchor="middle" font-size="10" fill="var(--sub)">WRITE: I/O → row buffer</text>
<rect x="18" y="338" width="764" height="30" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="400" y="357" text-anchor="middle" font-size="10" fill="var(--fg)">ACTIVATE: row 전체를 row buffer로 · READ/WRITE: column 선택 · PRECHARGE: row buffer 비우기·다음 row 준비</text>
</svg>
<figcaption class="figcap">그림 — 한 bank에서 ACTIVATE로 row를 열고 READ/WRITE로 column을 접근한 뒤 PRECHARGE로 다음 row를 준비하는 명령 흐름</figcaption>
</figure>

ACTIVATE는 row decoder가 선택한 행 전체를 bitline과 sense amplifier에 연결해 row buffer에 유지하는 단계다. READ/WRITE는 이미 열린 row에서 column 주소를 사용해 필요한 데이터 burst를 읽거나 선택된 위치를 갱신한다. PRECHARGE는 활성 row를 닫고 bitline을 다음 동작에 맞게 평형화해 bank를 다시 준비한다.

- `tRCD`: ACTIVATE 명령부터 READ/WRITE를 허용할 때까지의 간격.
- `tCL`: READ 명령부터 첫 데이터가 나타날 때까지의 지연. WRITE 경로는 제품·표준에 따라 별도 쓰기 지연으로 표기될 수 있다.
- `tRP`: PRECHARGE부터 다음 ACTIVATE를 발행할 수 있을 때까지의 간격.

정확한 ns 수치는 세대·제품마다 다름. 여기서는 수 ns에서 수십 ns 수준이라는 **자릿수 예시**만 사용하며, 실제 값은 해당 세대와 제품의 데이터시트에서 대조해야 한다. 데이터시트에는 tRAS·tWR처럼 추가 제약도 함께 나온다.

## 5. 병목 다이어그램: Row buffer hit와 row conflict

<figure>
<svg viewBox="0 0 800 380" role="img" aria-label="DRAM row buffer hit과 row conflict 비교">
<defs><marker id="dram3c" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--cmp)"/></marker><marker id="dram3d" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--mem)"/></marker></defs>
<text x="400" y="21" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">같은 bank에서 다음 요청이 열린 row와 만나는 방식</text>
<path d="M400 38 V360" fill="none" stroke="var(--line-2)"/>
<text x="200" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Row-buffer hit</text>
<text x="200" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">현재 열린 row = 요청 row</text>
<rect x="36" y="82" width="328" height="40" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="200" y="107" text-anchor="middle" font-size="11" fill="var(--fg)">요청: bank 0 · row A · column 3</text>
<rect x="36" y="140" width="328" height="46" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="200" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">row A active</text>
<text x="200" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">row buffer에 이미 있음</text>
<path d="M200 122 V136" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram3c)"/>
<path d="M116 186 V198" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram3c)"/>
<rect x="68" y="202" width="96" height="38" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="116" y="226" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">READ</text>
<path d="M164 221 H224" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram3d)"/>
<rect x="228" y="202" width="104" height="38" rx="5" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="280" y="226" text-anchor="middle" font-size="11" fill="var(--fg)">data burst</text>
<text x="200" y="278" text-anchor="middle" font-size="10" fill="var(--sub)">ACTIVATE 없음 · PRECHARGE 없음</text>
<text x="200" y="307" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">경로: READ → data</text>
<text x="200" y="333" text-anchor="middle" font-size="10" fill="var(--sub)">상대 지연: tCL 중심</text>
<text x="600" y="49" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Row conflict</text>
<text x="600" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">다른 row 요청 → 닫고 다시 열기</text>
<rect x="436" y="82" width="328" height="40" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="107" text-anchor="middle" font-size="11" fill="var(--fg)">요청: bank 0 · row B · column 3</text>
<rect x="436" y="140" width="110" height="46" rx="5" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="491" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">row A</text>
<text x="491" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">기존 활성</text>
<rect x="554" y="140" width="92" height="46" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="600" y="160" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">PRECHARGE</text>
<text x="600" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">row A 닫기</text>
<rect x="654" y="140" width="110" height="46" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="709" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">row B</text>
<text x="709" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">새로 활성</text>
<path d="M600 122 V140" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram3c)"/>
<path d="M546 163 H554" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram3c)"/>
<path d="M646 163 H654" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram3c)"/>
<rect x="436" y="202" width="102" height="38" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="487" y="226" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">PRECHARGE</text>
<path d="M538 221 H554" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram3c)"/>
<rect x="554" y="202" width="104" height="38" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="606" y="218" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">ACTIVATE</text>
<text x="606" y="233" text-anchor="middle" font-size="9" fill="var(--sub)">row B</text>
<path d="M658 221 H674" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram3c)"/>
<rect x="674" y="202" width="90" height="38" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="719" y="226" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">READ</text>
<path d="M719 240 V260" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram3d)"/>
<rect x="674" y="260" width="90" height="38" rx="5" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="719" y="284" text-anchor="middle" font-size="11" fill="var(--fg)">data burst</text>
<text x="600" y="326" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">경로: PRECHARGE → ACTIVATE → READ → data</text>
<text x="600" y="347" text-anchor="middle" font-size="10" fill="var(--sub)">상대 지연: tRP + tRCD + tCL</text>
</svg>
<figcaption class="figcap">그림 — 같은 row를 연속 접근하는 row-buffer hit와 다른 row를 요청해 PRECHARGE·ACTIVATE가 추가되는 row conflict 비교</figcaption>
</figure>

Row-buffer hit에서는 bank가 이미 요청 row를 열고 있으므로 column 명령이 바로 그 row를 재사용한다. 반대로 여기서 말하는 row-buffer miss는 이미 다른 row가 열린 **row conflict** 사례로, 기존 row를 PRECHARGE한 뒤 새 row를 ACTIVATE하고 나서야 column 접근을 시작한다.

이 차이는 명령 스케줄러의 기준이 된다. 컨트롤러는 서로 다른 bank의 요청을 겹치고 같은 row 요청을 묶어 충돌을 줄이려 한다. PIM 설계도 bank 내부 연산을 어디에서 시작하고 끝낼지 정할 때 row buffer의 열린 상태와 ACTIVATE·PRECHARGE에 드는 전력을 함께 다뤄야 한다. 따라서 row-buffer hit/conflict 구분은 DRAM 스케줄링과 PIM 설계의 핵심 동기다.

### 뱅크를 FSM으로 보기

뱅크 하나는 "어떤 행이 열려 있나"를 상태로 갖는 FSM이다. 입력은 메모리 컨트롤러가 보내는 명령이고, 몇몇 전이는 명령 없이 정해진 시간이 지나면 저절로 일어난다.

<figure style="overflow-x:auto">
<svg style="min-width:600px" viewBox="0 0 720 330" role="img" aria-label="DRAM 뱅크의 단순화한 상태 전이도. Idle에서 ACT로 Activating, tRCD 뒤 Active, 읽기·쓰기를 거쳐 PRE로 Precharging, tRP 뒤 Idle로 돌아온다. Idle에서 REF로 Refreshing, SRE로 Self refresh에 들어간다">
<defs><marker id="dramA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--fg)"/></marker><marker id="dramB" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--sub)"/></marker></defs>
<circle cx="210" cy="170" r="38" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="210" y="167" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">Idle</text>
<text x="210" y="184" text-anchor="middle" font-size="10" fill="var(--sub)">행 닫힘</text>
<circle cx="360" cy="70" r="38" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="360" y="67" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">Activating</text>
<text x="360" y="84" text-anchor="middle" font-size="10" fill="var(--sub)">행 여는 중</text>
<circle cx="510" cy="170" r="38" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="2"/>
<text x="510" y="167" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">Active</text>
<text x="510" y="184" text-anchor="middle" font-size="10" fill="var(--sub)">행 열림</text>
<circle cx="650" cy="170" r="38" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="650" y="167" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">Read·Write</text>
<text x="650" y="184" text-anchor="middle" font-size="10" fill="var(--sub)">버스트 전송</text>
<circle cx="360" cy="270" r="38" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="360" y="267" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">Precharging</text>
<text x="360" y="284" text-anchor="middle" font-size="10" fill="var(--sub)">행 닫는 중</text>
<circle cx="70" cy="70" r="38" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="70" y="67" text-anchor="middle" font-size="11" font-weight="600" fill="var(--fg)">Self refresh</text>
<text x="70" y="84" text-anchor="middle" font-size="10" fill="var(--sub)">스스로 갱신</text>
<circle cx="70" cy="270" r="38" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="70" y="267" text-anchor="middle" font-size="11" font-weight="600" fill="var(--fg)">Refreshing</text>
<text x="70" y="284" text-anchor="middle" font-size="10" fill="var(--sub)">한 번 갱신</text>
<path d="M236,142 Q270,85 320,72" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#dramA)"/>
<text x="258" y="96" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">ACT</text>
<path d="M398,72 Q450,85 484,140" fill="none" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#dramB)"/>
<text x="464" y="96" text-anchor="middle" font-size="12" fill="var(--sub)">tRCD</text>
<path d="M484,198 Q450,255 400,268" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#dramA)"/>
<text x="464" y="252" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">PRE</text>
<path d="M322,268 Q270,255 236,200" fill="none" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#dramB)"/>
<text x="256" y="252" text-anchor="middle" font-size="12" fill="var(--sub)">tRP</text>
<path d="M540,148 Q580,124 616,148" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#dramA)"/>
<text x="580" y="126" text-anchor="middle" font-size="11" font-weight="600" fill="var(--fg)">RD·WR</text>
<path d="M618,192 Q580,216 544,192" fill="none" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#dramB)"/>
<text x="580" y="224" text-anchor="middle" font-size="10" fill="var(--sub)">버스트 끝</text>
<path d="M646,208 Q630,300 400,280" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#dramA)"/>
<text x="580" y="300" text-anchor="middle" font-size="11" font-weight="600" fill="var(--fg)">RDA·WRA (자동 precharge)</text>
<path d="M176,186 Q120,200 96,240" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#dramA)"/>
<text x="118" y="206" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">REF</text>
<path d="M108,272 Q180,270 200,210" fill="none" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#dramB)"/>
<text x="222" y="264" text-anchor="middle" font-size="12" fill="var(--sub)">tRFC</text>
<path d="M176,154 Q120,140 96,100" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#dramA)"/>
<text x="150" y="126" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">SRE</text>
<path d="M108,68 Q180,70 200,130" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#dramA)"/>
<text x="172" y="80" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">SRX</text>
<text x="16" y="324" font-size="11" fill="var(--sub)">실선 = 컨트롤러 명령 · 점선 = 정해진 시간이 지나면 저절로</text>
</svg>
<figcaption class="figcap">그림 — 뱅크 하나의 단순화한 상태 전이도. 행을 열고(ACT), 쓰고 읽고(RD·WR), 닫는(PRE) 고리가 중심이다. 여러 뱅크의 상호작용과 전원 차단(power-down)은 생략했다.</figcaption>
</figure>

| 현재 상태 | 명령 | 다음 상태 | 기다리는 시간 |
|---|---|---|---|
| Idle | ACT (행 주소) | Activating → Active | tRCD |
| Active | RD / WR | Read·Write → Active | 데이터까지 tCL |
| Active | RDA / WRA | Read·Write → Precharging | 버스트 뒤 자동 precharge |
| Active | PRE | Precharging → Idle | tRP |
| Idle | REF | Refreshing → Idle | tRFC |
| Idle | SRE / SRX | Self refresh ↔ Idle | 나올 때 복귀 시간 |
| Idle / Active | PDE / PDX | Precharge / Active power-down ↔ 원래 상태 | 나올 때 복귀 시간 |

**컨트롤러는 뱅크마다 이 FSM을 들고 있다**

- 컨트롤러는 뱅크마다 현재 상태와 열린 행 번호를 기억한다. 요청이 오면 그 뱅크의 상태로 보낼 명령 순서를 정한다.
	- **row hit** (Active, 같은 행): RD 하나. tCL 뒤 데이터
	- **닫힌 행** (Idle): ACT → tRCD → RD
	- **row conflict** (Active, 다른 행): PRE → tRP → ACT → tRCD → RD
- 5절의 row hit·conflict 지연 차이는 이 FSM에서 거쳐야 하는 상태 수의 차이다.
- **open-page 정책**은 RD/WR 뒤 Active에 머물러 다음 row hit를 노린다. **closed-page 정책**은 RDA/WRA로 바로 Precharging에 들어가 다음 요청이 항상 "닫힌 행" 경로를 타게 한다.
- FSM 일반(Moore·Mealy, 상태 인코딩)은 [[01-03_Sequential_Logic]].

## 6. 주요 변형과 비교

<figure>
<svg viewBox="0 0 800 430" role="img" aria-label="DDR LPDDR와 HBM의 구조적 차이 비교">
<defs><marker id="dram4d" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--mem)"/></marker></defs>
<rect x="20" y="42" width="360" height="340" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="200" y="66" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">DDR / LPDDR</text>
<rect x="42" y="86" width="110" height="40" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="97" y="111" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CPU / SoC</text>
<path d="M152 106 H176" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram4d)"/>
<rect x="176" y="86" width="104" height="40" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="228" y="111" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">I/O PHY</text>
<path d="M228 126 V146 H105" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram4d)"/>
<path d="M228 126 V146 H295" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram4d)"/>
<rect x="45" y="146" width="120" height="44" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="105" y="166" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Channel 0</text>
<text x="105" y="181" text-anchor="middle" font-size="9" fill="var(--sub)">rank · bank</text>
<rect x="235" y="146" width="120" height="44" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="295" y="166" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Channel 1</text>
<text x="295" y="181" text-anchor="middle" font-size="9" fill="var(--sub)">rank · bank</text>
<rect x="45" y="220" width="145" height="48" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="117" y="241" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">핀당 대역폭</text>
<text x="117" y="257" text-anchor="middle" font-size="9" fill="var(--sub)">I/O 세대와 속도</text>
<rect x="205" y="220" width="150" height="48" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="280" y="241" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">채널 다중화</text>
<text x="280" y="257" text-anchor="middle" font-size="9" fill="var(--sub)">channel · rank interleaving</text>
<text x="200" y="302" text-anchor="middle" font-size="10" fill="var(--sub)">DDR: 보드·DIMM 경로</text>
<text x="200" y="321" text-anchor="middle" font-size="10" fill="var(--sub)">LPDDR: 패키지 근접·저전력 I/O</text>
<text x="200" y="351" text-anchor="middle" font-size="10" fill="var(--sub)">같은 bank 안의 row buffer·명령 흐름은 유지</text>
<rect x="420" y="42" width="360" height="340" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="66" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">HBM</text>
<rect x="440" y="86" width="120" height="40" rx="5" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="500" y="111" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU / accelerator</text>
<path d="M560 106 H580" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram4d)"/>
<rect x="580" y="86" width="160" height="40" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="660" y="103" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">매우 넓은</text>
<text x="660" y="118" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">병렬 I/O</text>
<path d="M660 126 V146" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram4d)"/>
<rect x="488" y="146" width="224" height="184" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="166" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBM stack</text>
<rect x="515" y="178" width="170" height="22" rx="3" fill="var(--inset)" stroke="var(--mem)"/>
<text x="600" y="193" text-anchor="middle" font-size="10" fill="var(--fg)">DRAM die 3</text>
<rect x="515" y="204" width="170" height="22" rx="3" fill="var(--inset)" stroke="var(--mem)"/>
<text x="600" y="219" text-anchor="middle" font-size="10" fill="var(--fg)">DRAM die 2</text>
<rect x="515" y="230" width="170" height="22" rx="3" fill="var(--inset)" stroke="var(--mem)"/>
<text x="600" y="245" text-anchor="middle" font-size="10" fill="var(--fg)">DRAM die 1</text>
<rect x="515" y="256" width="170" height="22" rx="3" fill="var(--inset)" stroke="var(--mem)"/>
<text x="600" y="271" text-anchor="middle" font-size="10" fill="var(--fg)">DRAM die 0</text>
<rect x="515" y="282" width="170" height="22" rx="3" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="600" y="297" text-anchor="middle" font-size="10" fill="var(--fg)">logic / base</text>
<path d="M526 178 V304" fill="none" stroke="var(--mem)" stroke-width="2"/>
<text x="535" y="321" font-size="9" fill="var(--sub)">TSV · die 사이 수직 연결</text>
<text x="600" y="351" text-anchor="middle" font-size="10" fill="var(--sub)">적층 + 넓은 버스 + 다수의 독립 채널</text>
<text x="400" y="410" text-anchor="middle" font-size="10" fill="var(--sub)">정확한 수치 단정 금지: 자릿수 비교만 표시 · 세대별 데이터시트 검증 필요</text>
</svg>
<figcaption class="figcap">그림 — DDR·LPDDR는 핀당 대역폭과 channel/rank 다중화가 중심이고, HBM은 TSV 적층과 매우 넓은 병렬 I/O가 중심인 구조 비교</figcaption>
</figure>

DDR와 LPDDR는 외부 I/O 핀과 channel·rank를 통해 여러 요청을 나눈다. LPDDR는 저전력 I/O와 패키지 구성이 강조되지만, bank 안에서 row를 열고 column을 선택하는 기본 동작 자체가 사라지는 것은 아니다.

HBM은 여러 DRAM die를 수직으로 쌓고 TSV로 연결해 넓은 병렬 인터페이스와 다수의 독립 채널을 제공한다. 따라서 전체 대역폭을 키우는 구조적 수단이 DDR 계열과 다르지만, 각 bank의 row buffer와 ACTIVATE·READ/WRITE·PRECHARGE 흐름은 여전히 해석해야 한다.

이 그림의 값은 **자릿수 비교**만을 위한 것이다. 핀 수, 전송률, 채널 폭, 적층 수와 지연·전력 수치는 세대·제품별 데이터시트로 검증해야 한다.

## 7. 논문에서 이 구조가 어떻게 표현되는지

<figure>
<svg viewBox="0 0 800 430" role="img" aria-label="논문에서 사용하는 DRAM bank 격자와 명령 타이밍 표기 해석">
<defs><marker id="dram5c" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--cmp)"/></marker><marker id="dram5d" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--mem)"/></marker></defs>
<text x="400" y="21" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">논문 그림 읽기: Bank 상태와 명령 순서를 분리해 본다</text>
<rect x="16" y="44" width="330" height="340" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="181" y="67" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Bank grid</text>
<text x="181" y="82" text-anchor="middle" font-size="9" fill="var(--sub)">각 행은 bank, 별도 strip은 row buffer</text>
<rect x="32" y="94" width="142" height="88" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="45" y="111" font-size="11" font-weight="700" fill="var(--fg)">B0</text>
<rect x="45" y="118" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="74" y="130" text-anchor="middle" font-size="9" fill="var(--sub)">R0</text>
<rect x="45" y="136" width="58" height="16" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="74" y="148" text-anchor="middle" font-size="9" fill="var(--fg)">R1</text>
<rect x="45" y="154" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="74" y="166" text-anchor="middle" font-size="9" fill="var(--sub)">R2</text>
<rect x="111" y="136" width="50" height="22" rx="3" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="136" y="150" text-anchor="middle" font-size="8" fill="var(--fg)">buffer R1</text>
<rect x="188" y="94" width="142" height="88" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="201" y="111" font-size="11" font-weight="700" fill="var(--fg)">B1</text>
<rect x="201" y="118" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="230" y="130" text-anchor="middle" font-size="9" fill="var(--sub)">R0</text>
<rect x="201" y="136" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="230" y="148" text-anchor="middle" font-size="9" fill="var(--sub)">R1</text>
<rect x="201" y="154" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="230" y="166" text-anchor="middle" font-size="9" fill="var(--sub)">R2</text>
<rect x="267" y="136" width="50" height="22" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="292" y="150" text-anchor="middle" font-size="8" fill="var(--sub)">buffer idle</text>
<rect x="32" y="198" width="142" height="88" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="45" y="215" font-size="11" font-weight="700" fill="var(--fg)">B2</text>
<rect x="45" y="222" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="74" y="234" text-anchor="middle" font-size="9" fill="var(--sub)">R4</text>
<rect x="45" y="240" width="58" height="16" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="74" y="252" text-anchor="middle" font-size="9" fill="var(--fg)">R5</text>
<rect x="45" y="258" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="74" y="270" text-anchor="middle" font-size="9" fill="var(--sub)">R6</text>
<rect x="111" y="240" width="50" height="22" rx="3" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="136" y="254" text-anchor="middle" font-size="8" fill="var(--fg)">buffer R5</text>
<rect x="188" y="198" width="142" height="88" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="201" y="215" font-size="11" font-weight="700" fill="var(--fg)">B3</text>
<rect x="201" y="222" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="230" y="234" text-anchor="middle" font-size="9" fill="var(--sub)">R4</text>
<rect x="201" y="240" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="230" y="252" text-anchor="middle" font-size="9" fill="var(--sub)">R5</text>
<rect x="201" y="258" width="58" height="16" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="230" y="270" text-anchor="middle" font-size="9" fill="var(--sub)">R6</text>
<rect x="267" y="240" width="50" height="22" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="292" y="254" text-anchor="middle" font-size="8" fill="var(--sub)">buffer idle</text>
<text x="181" y="322" text-anchor="middle" font-size="10" fill="var(--sub)">B0:R1처럼 bank와 열린 row를 함께 적는다</text>
<text x="181" y="342" text-anchor="middle" font-size="10" fill="var(--sub)">row buffer는 용량 계층이 아니라 bank의 상태다</text>
<rect x="364" y="44" width="420" height="340" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="574" y="67" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Command / timing diagram</text>
<text x="470" y="84" text-anchor="middle" font-size="9" fill="var(--sub)">t0</text>
<text x="570" y="84" text-anchor="middle" font-size="9" fill="var(--sub)">t1</text>
<text x="670" y="84" text-anchor="middle" font-size="9" fill="var(--sub)">t2</text>
<text x="750" y="84" text-anchor="middle" font-size="9" fill="var(--sub)">t3</text>
<path d="M450 88 H760" fill="none" stroke="var(--line-2)"/>
<text x="378" y="116" font-size="10" font-weight="700" fill="var(--fg)">Bank 0</text>
<rect x="456" y="96" width="86" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="499" y="118" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">ACT R1</text>
<path d="M542 113 H580" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram5c)"/>
<rect x="580" y="96" width="92" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="626" y="118" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">READ C2</text>
<path d="M672 113 H704" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram5c)"/>
<rect x="704" y="96" width="56" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="732" y="118" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">PRE</text>
<text x="378" y="176" font-size="10" font-weight="700" fill="var(--fg)">Bank 1</text>
<rect x="500" y="156" width="86" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="543" y="178" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">ACT R3</text>
<path d="M586 173 H624" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram5c)"/>
<rect x="624" y="156" width="92" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="670" y="178" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">READ C0</text>
<text x="378" y="245" font-size="10" font-weight="700" fill="var(--fg)">I/O</text>
<path d="M626 130 C626 202 675 202 675 230" fill="none" stroke="var(--mem)" stroke-width="1.5" marker-end="url(#dram5d)"/>
<text x="642" y="214" font-size="9" fill="var(--sub)">data</text>
<rect x="620" y="230" width="110" height="38" rx="4" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="675" y="254" text-anchor="middle" font-size="10" fill="var(--fg)">data burst</text>
<text x="574" y="305" text-anchor="middle" font-size="10" fill="var(--sub)">ACT / READ / PRE = 명령 토큰</text>
<text x="574" y="324" text-anchor="middle" font-size="10" fill="var(--sub)">간격 표기 = tRCD · tCL · tRP</text>
<text x="574" y="343" text-anchor="middle" font-size="10" fill="var(--sub)">점선: 명령 순서 · 실선: data 이동</text>
<path d="M160 158 H182 V94 H354 V122 H444" fill="none" stroke="var(--cmp)" stroke-dasharray="4 3" marker-end="url(#dram5c)"/>
<text x="380" y="147" font-size="9" fill="var(--sub)">B0:R1 → ACT R1</text>
<text x="574" y="367" text-anchor="middle" font-size="10" fill="var(--sub)">서로 다른 bank lane은 겹칠 수 있지만, 한 bank lane의 순서는 타이밍 제약을 따른다</text>
</svg>
<figcaption class="figcap">그림 — 논문에서 bank를 격자나 lane으로 나누고 row buffer를 별도 상태로 표시하며, 점선 명령 화살표와 실선 data 경로를 함께 읽는 방법</figcaption>
</figure>

논문 그림에서 `B0`, `B1`은 bank별 독립 상태를 뜻하고 `R1`, `C2`는 각각 row와 column 식별자다. `ACT`, `RD/READ`, `WR/WRITE`, `PRE`는 명령 토큰이며, 그림의 간격이나 옆의 `tRCD`, `tCL`, `tRP` 표기는 명령 사이에 필요한 시간 제약을 뜻한다.

- bank를 격자로 그린 경우: 서로 다른 칸은 서로 다른 bank 또는 bank lane이다. 같은 시간축에서 여러 칸의 명령이 진행되면 bank-level 병렬화를 나타낸다.
- row buffer를 별도 행이나 strip으로 그린 경우: 해당 bank에서 현재 열린 row를 표시한다. 저장 용량이 한 단계 더 있다는 뜻이 아니라, 다음 column 접근이 참조할 상태다.
- 화살표를 읽는 경우: 점선은 명령·제어 순서, 실선은 data 이동으로 읽는다. 화살표가 곧 칩 내부의 물리적 전선을 뜻하는 것은 아니며, 논문이 강조하는 의존·발행 순서를 나타내는 경우가 많다.

## 8. 이어서 볼 내부 문서

- [[05-05_DDR_LPDDR]]
- [[05-06_HBM]]
- [[05-07_PIM_NDP]]
- [[05-01_Cache_Memory_Hierarchy]]

## 9. 출처

- Hennessy & Patterson, *Computer Architecture: A Quantitative Approach* 2.2(메모리 기술)
- Harris & Harris, *Digital Design and Computer Architecture* 8장
- JEDEC DDR4 SDRAM 표준(JESD79-4) — 뱅크 그룹·명령·타이밍 파라미터 정의
- 정확한 타이밍 수치는 세대·제품별 데이터시트를 본다.
