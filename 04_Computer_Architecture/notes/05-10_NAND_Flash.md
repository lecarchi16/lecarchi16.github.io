---
id: 05-10_NAND_Flash
title: NAND Flash — 낸드 플래시 메모리
type: concept
domain: [memory]
status: draft
---

# NAND Flash — 낸드 플래시 메모리
> 부유 게이트/전하 트랩 셀을 직렬(NAND 스트링)로 엮어 비트당 비용을 극단적으로 낮춘 비휘발성 메모리. SSD의 기반이자, 이제 HBF(고대역폭 플래시)로 LLM 메모리 계층에 직접 진입하려는 물질적 토대다.

## 무엇인가
NAND 플래시는 트랜지스터의 게이트에 전하를 가둬 데이터를 저장하는 비휘발성 메모리.

- **이름·밀도 우위** — 셀을 수십 개씩 직렬(NAND 스트링)로 연결해 셀당 접점 수를 줄인 것이 이름의 유래이자 밀도 우위의 근원.
- **접근 비대칭** — 읽기·쓰기(프로그램)는 **페이지**(수 KB) 단위, 지우기는 **블록**(수백 페이지) 단위로만 가능. 덮어쓰기가 불가능해 지우고 다시 써야 한다.
- **FTL** — 이 비대칭을 소프트웨어로 가리는 층이 FTL(Flash Translation Layer). SSD 아키텍처의 절반은 사실상 FTL 설계.
- **셀 밀도 교환** — 셀 하나에 몇 비트를 담느냐(SLC·MLC·TLC·QLC)로 밀도와 내구성·속도를 교환.
- **3D NAND** — 2차원 미세화가 한계에 닿자 셀을 수직으로 쌓는 방식(전하 트랩 기반 적층 — Kioxia BiCS, 삼성 V-NAND 계열)으로 전환해 밀도 스케일링을 이어가는 중.

**인터페이스 = 양 진영 표준 구도.**

- **ONFI**(Open NAND Flash Interface, 2006 결성) — Intel·Micron·Hynix 주도로 출발한 개방 표준.
- **Toggle DDR** — 삼성·도시바(현 Kioxia) 진영의 규격.
- **JESD230 상호운용**(NAND Flash Interface Interoperability, 2012 초판) — 두 진영이 JEDEC과 공동으로 만들어, 비동기 SDR·동기 DDR(ONFI 계열)·Toggle DDR 장치가 한 시스템에서 호환되도록 접점 정리.
- **속도 진화** — ONFI 1.0의 비동기 50 MB/s에서 출발, 세대마다 소스 동기 DDR(NV-DDR → NV-DDR2 → NV-DDR3 → NV-LPDDR4)로 진화하며 ONFI 6.0의 4800 MT/s까지 — 20년간 약 100배.

**DRAM과의 위치 비교가 이 주제의 축.**

- **장점** — DRAM보다 GB당 비용이 한 자릿수 이상 낮고 비휘발.
- **약점** — 접근 지연이 수십 µs급(DRAM 수십 ns 대비 약 1000배), 쓰기 내구성 유한.
- **경계 흔들림** — 전통 역할은 "메모리 계층의 최하층(스토리지)"이었는데, LLM 시대에 이 경계가 흔들리는 중(§왜 중요한가).

<figure>
<svg viewBox="0 0 800 260" role="img" aria-label="NAND 구조 계층과 셀 밀도 스펙트럼">
<defs><marker id="wn1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="40" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">구조 계층</text>
<rect x="40" y="32" width="200" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="140" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">플레인</text>
<text x="140" y="68" text-anchor="middle" font-size="10" fill="var(--sub)">블록의 배열 · 병렬 단위</text>
<path d="M240 56 H296" fill="none" stroke="var(--sub)" marker-end="url(#wn1)"/>
<rect x="300" y="32" width="200" height="48" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="400" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">블록</text>
<text x="400" y="68" text-anchor="middle" font-size="10" fill="var(--sub)">지우기 단위 (수백 페이지)</text>
<path d="M500 56 H556" fill="none" stroke="var(--sub)" marker-end="url(#wn1)"/>
<rect x="560" y="32" width="200" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="660" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">페이지</text>
<text x="660" y="68" text-anchor="middle" font-size="10" fill="var(--sub)">읽기·쓰기 단위 (수 KB)</text>
<text x="40" y="120" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">셀 밀도 (비트/셀)</text>
<rect x="40" y="130" width="150" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="115" y="149" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">SLC</text>
<text x="115" y="164" text-anchor="middle" font-size="10" fill="var(--sub)">1비트/셀</text>
<path d="M190 152 H212" fill="none" stroke="var(--sub)" marker-end="url(#wn1)"/>
<rect x="216" y="130" width="150" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="291" y="149" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">MLC</text>
<text x="291" y="164" text-anchor="middle" font-size="10" fill="var(--sub)">2비트/셀</text>
<path d="M366 152 H388" fill="none" stroke="var(--sub)" marker-end="url(#wn1)"/>
<rect x="392" y="130" width="150" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="467" y="149" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">TLC</text>
<text x="467" y="164" text-anchor="middle" font-size="10" fill="var(--sub)">3비트/셀</text>
<path d="M542 152 H564" fill="none" stroke="var(--sub)" marker-end="url(#wn1)"/>
<rect x="568" y="130" width="150" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="643" y="149" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">QLC</text>
<text x="643" y="164" text-anchor="middle" font-size="10" fill="var(--sub)">4비트/셀</text>
<text x="40" y="196" font-size="10" fill="var(--sub)">→ 비트/셀 증가: 밀도·GB당 비용 우위는 커지고, 내구성·속도는 낮아지는 교환</text>
<rect x="40" y="208" width="720" height="34" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="229" text-anchor="middle" font-size="11" fill="var(--fg)">덮어쓰기 불가 + 쓰기(페이지)·지우기(블록) 비대칭 → 이를 소프트웨어로 가리는 층이 FTL</text>
</svg>
<figcaption class="figcap">그림 — 플레인·블록·페이지 계층과 SLC→QLC 셀 밀도 스펙트럼의 트레이드</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **HBF(High Bandwidth Flash) — LLM 메모리 장벽의 용량 축 대안.** `_Papers/maps/04_Memory.md` 계보 3("LLM 메모리 장벽: HBM 대안 지도")의 용량 축이 정확히 NAND다. SanDisk–SK하이닉스가 HBF 표준화 MOU(2025-08-06)를 맺고 OCP 워크스트림으로 글로벌 표준화를 킥오프(2026-02-25)했다 — HBM과 같은 풋프린트에 16-die NAND 스택, 목표 읽기 1.6 TB/s·스택당 512 GB(DRAM 대비 8–16배 용량), 샘플 2026 하반기·첫 상용 2027 초. LLM 추론의 KV 캐시·가중치 용량 바운드가 동력이고, TileLens(read amplification 해결)·FlashAccel(GPU 통합 풀스택)이 이 하드웨어를 겨냥한 시스템 연구의 선두다.
- **컴퓨테이셔널 스토리지·near-storage.** 데이터를 프로세서로 옮기지 않고 스토리지 안·옆에서 연산하는 축 — D-NOVA(RAG 벡터 검색을 3D NAND 특성에 맞춰 인스토리지 완결, 7/21 일일 다이제스트), InstInfer(장문맥 LLM 추론의 어텐션을 인스토리지로 오프로드) 계열이 큐에 있고, DockerSSD·MegIS 같은 인스토리지 컴퓨팅 논문들도 같은 문제의식이다. PIM이 DRAM에서 하는 일을 NAND 층에서 하는 셈.
- **오류·신뢰성이 아키텍처 문제.** NAND 셀은 P/E 사이클 마모·리텐션 손실·read disturb·셀 간 간섭으로 원래 "많이 틀리는" 매체다. 이를 ECC·FTL·전압 튜닝으로 시스템이 흡수하는 구조라, 오류 특성의 이해가 곧 SSD 아키텍처 설계의 전제다 — Cai–Mutlu의 오류 특성화·완화·복구 서베이 2편이 이 분야의 표준 입문(로컬 보유, §1차 자료).
- **인터페이스 표준의 정치경제 표본.** ONFI vs Toggle 양 진영 병립, JEDEC 경유 상호운용(JESD230), 그리고 HBF에서 재현되는 표준화 경쟁(OCP 경유)까지 — 표준이 어떻게 만들어지고 갈라지는지 보는 실물 사례로 PCIe/CXL/UCIe 문서들과 짝을 이룬다.

<figure>
<svg viewBox="0 0 800 250" role="img" aria-label="기존 SSD 경로와 HBF의 두 레인 비교">
<defs><marker id="wn2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">기존 SSD 경로 — 스토리지 접근</text>
<rect x="16" y="30" width="160" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="96" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NAND 다이</text>
<text x="96" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">수십 µs급 지연</text>
<path d="M176 54 H212" fill="none" stroke="var(--sub)" marker-end="url(#wn2)"/>
<rect x="216" y="30" width="180" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="306" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">SSD 컨트롤러</text>
<text x="306" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">FTL·ECC</text>
<path d="M396 54 H432" fill="none" stroke="var(--sub)" marker-end="url(#wn2)"/>
<rect x="436" y="30" width="140" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="506" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">PCIe</text>
<text x="506" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">직렬 링크</text>
<path d="M576 54 H612" fill="none" stroke="var(--sub)" marker-end="url(#wn2)"/>
<rect x="616" y="30" width="168" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="700" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU</text>
<text x="700" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">스토리지로 접근</text>
<text x="16" y="116" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">HBF — 메모리 계층 진입</text>
<rect x="16" y="124" width="220" height="48" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="126" y="144" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NAND 16-die 스택</text>
<text x="126" y="160" text-anchor="middle" font-size="10" fill="var(--sub)">HBM과 같은 풋프린트</text>
<path d="M236 148 H272" fill="none" stroke="var(--sub)" marker-end="url(#wn2)"/>
<rect x="276" y="124" width="220" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="386" y="144" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">적층 × 광폭 연결</text>
<text x="386" y="160" text-anchor="middle" font-size="10" fill="var(--sub)">HBM식 인터페이스</text>
<path d="M496 148 H532" fill="none" stroke="var(--sub)" marker-end="url(#wn2)"/>
<rect x="536" y="124" width="248" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="660" y="144" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU 패키지</text>
<text x="660" y="160" text-anchor="middle" font-size="10" fill="var(--sub)">HBM 자리에 장착</text>
<text x="16" y="192" font-size="10" fill="var(--sub)">목표: 읽기 1.6 TB/s · 스택당 512 GB (DRAM 대비 8–16배 용량)</text>
<rect x="16" y="204" width="768" height="34" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="225" text-anchor="middle" font-size="11" fill="var(--fg)">같은 NAND, 다른 접점 — 직렬 링크 경유(스토리지) vs 스택·광폭 직결(대역폭 접근)</text>
</svg>
<figcaption class="figcap">그림 — 기존 SSD 경로(컨트롤러·PCIe 경유)와 HBF(HBM 자리에 NAND 스택 직결)의 두 레인</figcaption>
</figure>

## 페이지 하나의 FSM — FTL이 관리하는 것

덮어쓰기가 안 되고 지우기는 블록 단위라서, 페이지 하나는 다음 세 상태를 돈다. FTL은 페이지마다 이 상태를 기록하고 논리 주소가 지금 어느 Valid 페이지에 있는지 표로 들고 있다.

<figure style="overflow-x:auto">
<svg style="min-width:600px" viewBox="0 0 700 230" role="img" aria-label="NAND 페이지의 3상태 FSM. Free에서 쓰기로 Valid, 같은 논리 주소를 새로 쓰면 Invalid, 블록 erase로 다시 Free가 된다">
<defs><marker id="nandA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--fg)"/></marker></defs>
<circle cx="110" cy="90" r="36" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="110" y="87" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">Free</text>
<text x="110" y="104" text-anchor="middle" font-size="10" fill="var(--sub)">지워진 빈 페이지</text>
<circle cx="350" cy="90" r="36" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="2"/>
<text x="350" y="87" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">Valid</text>
<text x="350" y="104" text-anchor="middle" font-size="10" fill="var(--sub)">최신 데이터</text>
<circle cx="590" cy="90" r="36" fill="var(--card)" stroke="var(--mem)" stroke-width="2"/>
<text x="590" y="87" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">Invalid</text>
<text x="590" y="104" text-anchor="middle" font-size="10" fill="var(--sub)">옛 데이터</text>
<path d="M146,90 H312" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#nandA)"/>
<text x="229" y="80" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">program (쓰기)</text>
<path d="M386,90 H552" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#nandA)"/>
<text x="469" y="74" text-anchor="middle" font-size="11" font-weight="600" fill="var(--fg)">같은 논리 주소를 새로 씀</text>
<text x="469" y="110" text-anchor="middle" font-size="11" fill="var(--sub)">또는 TRIM(삭제 통보)</text>
<path d="M578,124 Q350,240 122,124" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#nandA)"/>
<text x="350" y="206" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">블록 erase — 블록 안의 모든 페이지가 한꺼번에</text>
</svg>
<figcaption class="figcap">그림 — 페이지는 Free → Valid → Invalid만 한 방향으로 가고, Free로 돌아오는 길은 블록 전체를 지우는 것 하나뿐이다.</figcaption>
</figure>

| 현재 상태 | 사건 | 다음 상태 | 비고 |
|---|---|---|---|
| Free | 쓰기 | Valid | FTL 표가 논리 주소 → 이 페이지를 가리킨다 |
| Valid | 같은 논리 주소를 새로 씀 | Invalid | 새 데이터는 다른 Free 페이지에 쓴다(out-of-place) |
| Valid | TRIM | Invalid | 파일시스템이 "더는 안 쓴다"고 알려 준다 |
| Invalid | 블록 erase | Free | 블록 안 페이지 전부가 같이 바뀐다 |
| Valid | 블록 erase | (허용 안 됨) | 먼저 다른 블록으로 옮겨야 한다 |

- **garbage collection은 마지막 행 때문에 생긴다.** Free 페이지가 모자라면 FTL은 Invalid가 많은 블록을 고르고, 그 안에 남은 Valid 페이지를 다른 블록의 Free 페이지로 복사한다. 이 복사로 옛 자리는 Invalid가 되어 블록 전체가 Invalid만 남고, 그제서야 erase할 수 있다.
- **쓰기 증폭(write amplification)**: 호스트는 한 번 썼는데 GC 복사 때문에 플래시에는 더 많이 써진다. 고른 블록에 Valid 페이지가 많을수록 복사량이 커진다.
- TRIM은 Valid를 일찍 Invalid로 바꿔 GC가 옮길 페이지를 줄인다.
- FSM 일반은 [[01-03_Sequential_Logic]].

## 세대·버전
ONFI 스펙 전질을 로컬 보유(§1차 자료) — 연·월은 각 스펙 표지 기준, 속도는 최고 인터페이스 속도.

| 버전 | 발표 | 인터페이스 | 최고 속도 | 핵심 변화 |
|---|---|---|---|---|
| ONFI 1.0 | 2006-12 | 비동기 SDR | 50 MB/s | 최초 개방 표준 (Intel·Micron·Hynix 주도, IDF 2006-03 결성 발표) |
| ONFI 2.0 | 2008-02 | NV-DDR | 133 MT/s | 소스 동기 DDR 도입 |
| ONFI 2.1 | 2009-01 | NV-DDR | 200 MT/s | 166/200 MT/s 등급 추가 |
| ONFI 2.2 | 2009-10 | NV-DDR | 200 MT/s | 기능 보강 개정 |
| ONFI 2.3a | 2011-10 | NV-DDR | 200 MT/s | EZ NAND(ECC를 NAND 쪽으로 오프로드) |
| ONFI 3.0 | 2011-03 | NV-DDR2 | 400 MT/s | 신호 재설계(ODT 등)로 속도 2배 |
| ONFI 3.1 | 2012-09 | NV-DDR2 | 400 MT/s | 기능 개정 |
| ONFI 3.2 | 2013-06 | NV-DDR2 | 533 MT/s | 속도 등급 확장 |
| ONFI 4.0 | 2014-04 | NV-DDR3 | 800 MT/s | 저전압(1.2V) 인터페이스 |
| ONFI 4.1 | 2017-12 | NV-DDR3 | 1200 MT/s | 1066/1200 MT/s 등급 |
| ONFI 4.2 | 2020-02 | NV-DDR3 | 1600 MT/s | 1333/1466/1600 MT/s 등급 |
| ONFI 5.0 | 2021-05 | NV-LPDDR4 | 2400 MT/s | NV-LPDDR4 도입 |
| ONFI 5.1 | 2022-05 | NV-LPDDR4 | 3600 MT/s | 속도 등급 확장 |
| ONFI 5.2 | 2024-02 | NV-LPDDR4 | 3600 MT/s | 기능 개정(속도 유지) |
| ONFI 6.0 | 2025-12 | NV-LPDDR4 | 4800 MT/s | 현행 최신 |

**Toggle 진영과 상호운용**

- **Toggle DDR** — 삼성·도시바가 만든 클럭 없는 비동기 DDR 규격.
- **JEDEC 표준화** — Toggle 2.0(400 MT/s)의 JEDEC 표준화 지원을 양사가 공식화(2010-07), 이후 Toggle 3.0(533/667 MT/s)·4.0(800/1200 MT/s)으로 ONFI와 속도를 맞춰 왔다.
- **JESD230** — 상호운용 표준. 초판(2012)부터 D 리비전(2019)까지 로컬 보유.

## 현재 전선 (2026)
- **HBF 표준화 국면.** OCP 워크스트림 진행 중 — SK하이닉스는 HBM 중심 + HBF 보완재, 삼성은 AI 메모리·스토리지 구조 재편의 축으로 접근이 갈린다. 샘플 2026 하반기 예정. 시스템 연구(TileLens → FlashAccel)가 표준화와 동시 진행되는 드문 국면.
- **초고적층 경쟁.** Kioxia·SanDisk가 1,000단 지향 QLC 3D 플래시를 발표(멀티 스택 셀 어레이 Cu 직접 본딩, 2026 학회 — `_Papers/digests/2026-H1_학회스캔.md`). 적층 수가 곧 GB당 비용 로드맵.
- **인터페이스 속도의 재정의.** ONFI 6.0(4800 MT/s)까지 온 다이 인터페이스가 HBF에서는 "스택 × 광폭"으로 재편될 판 — HBM이 DDR에 했던 전환을 NAND에 반복하는 구도.
- **near-storage의 응용 확장.** RAG 벡터 검색(D-NOVA)·장문맥 추론(InstInfer)·유전체 분석(MegIS) 등 워크로드별 인스토리지 설계가 큐에 쌓이는 중 — "스토리지 안 70%/밖 30%" 같은 병목 재진단이 논문 기여의 핵심이 되는 단계.

## 계보·논문 연결
- 관계 지도: `_Papers/maps/04_Memory.md` **계보 3 "LLM 메모리 장벽" 용량 축(플래시로)** — HBF 표준화 ← TileLens(7/6 주) · FlashAccel(7/20 주). 같은 지도 **근저장 확장** 노드에 D-NOVA(RAG)·유전체 storage-centric.
- 도메인 큐 `_Papers/domains/04_Memory.md`: AERO(2024, NAND 소거 동작 적응화) · MegIS(2024, 인스토리지 유전체 분석) · MCFlash(2026, 3D NAND).
- `_Papers/maps/06_Datacenter.md`: DockerSSD(2024) — 컨테이너를 SSD 안에서 실행하는 인스토리지 컴퓨팅.
- 연표: `_Papers/digests/2022-2026_LLM시대_연표.md` — HBF MOU(2025-08)·표준화 킥오프(2026-02) 항목. `_Papers/digests/2012-2021_DSA전환_연표.md` — 3D XPoint(DRAM–NAND 사이 계층 시도, 2022 종료)의 반면교사.
- 관련 위키: `HBM.md`(HBF가 모방하는 적층·광폭 원형) · `DDR_LPDDR.md`(NV-LPDDR4가 차용한 LPDDR 신호 기술) · `CXL.md`(용량 계층의 경쟁 경로).

## 1차 자료
- ONFI 공식: https://onfi.org — 스펙 무료 공개(회원 게이트 없음).

### 로컬 수집본
경로는 이 문서(`Notes/Wiki/`) 기준 상대경로.
- **ONFI 스펙 전질 21종 보유**: `../../_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/` — onfi 1.0(2006)부터 6.0(2025)까지 본 스펙 15종 + JESD230 상호운용 표준 4개 리비전(2012–2019) + BA NAND·커넥터 부속 스펙 각 1종(그 외 기술 정오표 1건). 대표:
  - `../../_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/onfi_1_0_gold.pdf` — 원점(2006).
  - `../../_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/onfi_3_0_gold.pdf` — NV-DDR2 전환점(2011).
  - `../../_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/onfi_5_0_gold.pdf` — NV-LPDDR4 도입(2021).
  - `../../_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/ONFI_6_0_Final.pdf` — 현행 최신(2025-12).
  - `../../_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/jesd230d-oct-212019.pdf` — ONFI–Toggle 상호운용(JEDEC) 최신 리비전.
- **플래시 오류 아키텍처 — Cai–Mutlu 2편**:
  - `../../_ChipStandards/_whitepapers/NAND_Flash/Cai-Mutlu_Flash-SSD-Errors-Mitigation-Recovery_ProcIEEE.pdf` — 오류 특성화·완화·복구 서베이(Proc. IEEE).
  - `../../_ChipStandards/_whitepapers/NAND_Flash/Cai-Mutlu_Errors-in-Flash-Memory-SSDs.pdf` — 같은 주제의 확장판.
