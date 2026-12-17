---
id: 14-01_Design_To_Product
title: 설계 → 제품 — 전체 파이프라인 지도
type: concept
domain: [fabrication]
status: draft
---

# 설계 → 제품 — 전체 파이프라인 지도
> 아키텍트가 그린 마이크로아키텍처 스펙이 손에 잡히는 칩이 되기까지 거치는 전체 흐름의 지도. 각 단계의 세부 내용은 아래 링크된 전용 노트에서 더 깊이 다룬다. 이 노트는 "어디에 뭐가 있는지"를 보여주는 역할을 한다.

## 왜 아키텍트가 이 파이프라인을 알아야 하나
- **설계 결정이 공정 제약과 직결**: 목표 클럭·전력·다이 면적은 공정 노드(3nm/2nm 등)의 트랜지스터 밀도·누설전류 특성 안에서만 실현 가능하다. DTCO(Design-Technology Co-Optimization)는 이 둘을 같이 튜닝하는 것.
- **첨단 패키징이 설계 선택지를 바꿨다**: 예전엔 "한 다이에 다 넣기"가 유일한 답이었지만, 지금은 UCIe·CoWoS 같은 다이-투-다이 연결로 아예 다이를 쪼개는 것 자체가 아키텍처 설계 변수(`14-07_CPU_vs_SoC.md`·`09-04_UCIe_Chiplets.md` 참조).
- **수율(yield)이 설계로 되먹임**: 다이가 클수록 결함 확률이 기하급수로 오르므로, 코어 개수·캐시 크기 같은 설계 파라미터가 곧 비용 파라미터다.

<figure>
<svg viewBox="0 0 810 110" role="img" aria-label="전체 파이프라인 3단계 개관">
<rect x="10" y="20" width="250" height="60" rx="8" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="135" y="46" text-anchor="middle" font-size="13" font-weight="700" fill="var(--accent)">① 설계</text>
<text x="135" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">RTL → 검증 → 합성 → P&amp;R → GDSII</text>
<path d="M266 50 L286 50" stroke="var(--sub)" stroke-width="2" marker-end="url(#pf1)"/>
<rect x="290" y="20" width="230" height="60" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="405" y="46" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">② 제조</text>
<text x="405" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">웨이퍼 → 노광·식각·증착 → 테스트</text>
<path d="M526 50 L546 50" stroke="var(--sub)" stroke-width="2" marker-end="url(#pf1)"/>
<rect x="550" y="20" width="250" height="60" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="675" y="46" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">③ 패키징·출하</text>
<text x="675" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">다이싱 → 패키징 → 번인 → 시스템 통합</text>
<defs>
  <marker id="pf1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
</svg>
</figure>

## ① 설계 — 스펙에서 GDSII까지

<figure>
<svg viewBox="0 0 950 100" role="img" aria-label="설계 단계 파이프라인">
<defs>
  <marker id="pf2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<rect x="10"  y="14" width="120" height="54" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="70"  y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--accent)">아키텍처 정의</text>
<text x="70"  y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">ISA·μarch 스펙</text>
<path d="M136 41 L150 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf2)"/>
<rect x="154" y="14" width="120" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="214" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">RTL 설계</text>
<text x="214" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">Verilog·Chisel</text>
<path d="M280 41 L294 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf2)"/>
<rect x="298" y="14" width="120" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="358" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">기능 검증</text>
<text x="358" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">시뮬레이션·포멀</text>
<path d="M424 41 L438 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf2)"/>
<rect x="442" y="14" width="120" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="502" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">논리 합성</text>
<text x="502" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">RTL → 넷리스트</text>
<path d="M568 41 L582 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf2)"/>
<rect x="586" y="14" width="110" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="641" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">DFT</text>
<text x="641" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">스캔체인 삽입</text>
<path d="M702 41 L716 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf2)"/>
<rect x="720" y="14" width="120" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="780" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">배치·배선</text>
<text x="780" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">Floorplan·CTS·P&amp;R</text>
<path d="M846 41 L860 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf2)"/>
<rect x="864" y="14" width="76" height="54" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="902" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--accent)">Tape-out</text>
<text x="902" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">STA 통과·GDSII</text>
</svg>
</figure>

- **아키텍처 정의**: ISA와 마이크로아키텍처(파이프라인 단수·이슈 폭·캐시 계층)를 명세. 전력·성능·면적(PPA)의 상한을 정한다.
- **RTL 설계 → 게이트로 매핑되는 원리**: HDL 코드 한 줄이 정확히 어떤 회로가 되는지는 `14-03_CMOS_Gates.md`.
- **기능 검증·논리 합성·DFT·배치·배선의 세부 메커니즘**: 테스트벤치·SDC 제약·스캔체인·플로어플랜·CTS·STA 임계경로까지 `14-06_EDA_Synthesis_PnR.md`에서 깊이 다룬다.
- **Tape-out**: 모든 검증·타이밍 서명이 끝난 설계를 GDSII 레이아웃 파일로 파운드리에 넘기는 시점. 여기서부터는 물리적 제조 공정.

## ② 제조(Fab) — 웨이퍼에서 다이로

<figure>
<svg viewBox="0 0 810 100" role="img" aria-label="웨이퍼 제조 파이프라인">
<defs>
  <marker id="pf3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<rect x="10"  y="14" width="118" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="69"  y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">웨이퍼 준비</text>
<text x="69"  y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">잉곳 슬라이싱·연마</text>
<path d="M134 41 L148 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="152" y="14" width="130" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="217" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">포토리소그래피</text>
<text x="217" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">EUV·DUV 노광</text>
<path d="M288 41 L302 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="306" y="14" width="90" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="351" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">식각</text>
<text x="351" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">Etch, 패턴 제거</text>
<path d="M402 41 L416 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="420" y="14" width="128" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="484" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">이온주입·증착</text>
<text x="484" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">도핑, CVD·ALD</text>
<path d="M554 41 L568 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="572" y="14" width="128" height="54" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="636" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--accent)">FEOL·BEOL</text>
<text x="636" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">트랜지스터·배선 적층</text>
<path d="M706 41 L720 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="724" y="14" width="76" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="762" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">웨이퍼 테스트</text>
<text x="762" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">프로브·비닝</text>
</svg>
</figure>

이 6단계(웨이퍼 준비·포토리소그래피·식각·이온주입/증착·FEOL/BEOL·웨이퍼 테스트)의 원리와 실제 웨이퍼 단면 사진, 6장의 마스크가 실제로 찍히는 과정은 `14-05_Wafer_Fabrication.md`에서 상세히 다룬다.

## ③ 패키징 & 출하 — 다이에서 제품으로

<figure>
<svg viewBox="0 0 810 100" role="img" aria-label="패키징 및 출하 파이프라인">
<defs>
  <marker id="pf4" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<rect x="10"  y="14" width="100" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="60"  y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">다이싱</text>
<text x="60"  y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">Dicing, 개별화</text>
<path d="M116 41 L130 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf4)"/>
<rect x="134" y="14" width="110" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="189" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">다이 본딩</text>
<text x="189" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">기판·인터포저 부착</text>
<path d="M250 41 L264 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf4)"/>
<rect x="268" y="14" width="128" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="332" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">본딩·범프</text>
<text x="332" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">와이어본딩·플립칩</text>
<path d="M402 41 L416 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf4)"/>
<rect x="420" y="14" width="150" height="54" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="495" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--accent)">첨단 패키징</text>
<text x="495" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">2.5D 인터포저·3D TSV·칩렛</text>
<path d="M576 41 L590 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf4)"/>
<rect x="594" y="14" width="100" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="644" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">몰딩·마킹</text>
<text x="644" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">봉지·레이저 각인</text>
<path d="M700 41 L714 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf4)"/>
<rect x="718" y="14" width="82" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="759" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">최종테스트</text>
<text x="759" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">번인·출하 검사</text>
</svg>
</figure>

- **다이싱(Dicing)**: 웨이퍼를 톱이나 레이저로 잘라 개별 다이로 분리. 비닝에서 불량 판정된 다이는 이 단계 전후로 걸러진다.
- **다이 본딩**: 양품 다이를 패키지 기판이나 실리콘 인터포저에 접착.
- **본딩·범프**: 와이어본딩(가는 금속선, 저비용)과 플립칩(뒤집어 솔더 범프로 직접 접촉, 고성능·고밀도 I/O)이 양대 방식.
- **첨단 패키징**: 2.5D 인터포저·3D TSV 적층·칩렛까지, 구조와 왜 필요한지는 `09-04_UCIe_Chiplets.md`·`14-07_CPU_vs_SoC.md`.
- **몰딩·마킹**: 에폭시 몰딩 컴파운드(EMC)로 다이를 봉지해 보호하고, 레이저로 제품번호·로트번호를 각인.
- **최종테스트·번인**: 완성 패키지를 다시 검사하고 고온·고전압 스트레스(번인)로 초기 불량품을 걸러낸 뒤 출하. 보드 실장(SMT)으로 시스템에 통합되면 비로소 "제품"이 된다.

## 공정 노드와 설계의 상호작용 (DTCO)
- **노드 세대 전환**: 7nm→5nm→3nm(FinFET 한계)→2nm(GAA/나노시트로 전환, `14-02_MOSFET.md` 참조). 노드가 미세화될수록 트랜지스터 밀도는 오르지만 마스크 공정 단계 수·EUV 노광 비용도 같이 오른다.
- **아키텍트의 트레이드오프**: 목표 클럭이 높을수록 전력·발열이 급증(동적 전력 ∝ 클럭×전압²)하므로, 클럭 목표는 결국 냉각·패키징 예산과 맞물린 결정.
- **칩렛이 만든 새 설계 변수**: 예전엔 "다이 하나에 뭘 넣을지"만 고민했다면, 지금은 "어느 기능을 어느 공정의 어느 다이에 배치할지"까지 아키텍처 설계 범위에 들어왔다(자세히는 `14-07_CPU_vs_SoC.md`).

## 이 지도가 가리키는 전용 노트
| 단계 | 전용 노트 |
|---|---|
| 트랜지스터 물리 | `14-02_MOSFET.md` |
| 게이트 회로(NAND/NOR)·타이밍 | `14-03_CMOS_Gates.md` |
| 레이아웃·마스크·설계 규칙 | `14-04_Layout_Masks.md` |
| 웨이퍼 제조 상세(포토리소·식각·FEOL/BEOL) | `14-05_Wafer_Fabrication.md` |
| EDA 자동화(검증·합성·DFT·P&R) | `14-06_EDA_Synthesis_PnR.md` |
| CPU vs SoC, 모놀리식 vs 칩렛 | `14-07_CPU_vs_SoC.md` |
| 칩렛·UCIe 표준 상세 | `09-04_UCIe_Chiplets.md` |

## 참고 자료
- `04-08_CPU_Microarchitecture_OoO.md` — 이 파이프라인의 ① 단계에서 실제로 설계하는 대상.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/03_CMOS공정기술.md` — 웨이퍼 제조 공정 원리.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/14_설계방법론과도구.md` — RTL~P&R EDA 플로우.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/15_시험디버깅검증.md` — 웨이퍼·최종 테스트 방법론.
