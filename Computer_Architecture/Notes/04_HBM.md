---
id: 04_HBM
title: HBM — High Bandwidth Memory
type: concept
domain: [memory]
status: draft
---

# HBM — High Bandwidth Memory
> DRAM 다이를 TSV로 수직 적층하고 실리콘 인터포저 위에서 초광폭(1024–2048비트) 인터페이스로 프로세서와 직결하는 JEDEC 표준 메모리. GPU·AI 가속기 대역폭의 사실상 유일한 답이다.

## 무엇인가
- **문제** — DDR/GDDR은 PCB 배선이라 핀 수를 늘리는 데 한계(수십–수백 핀), 부족한 폭을 핀당 속도로 보충하다 신호 무결성·전력이 벽에 부딪혔다.
- **HBM의 답** — 핀당 속도는 낮추고 폭을 극단적으로 넓힌다. DRAM 다이 4–16장을 TSV(through-silicon via)로 관통 적층해 하나의 스택(큐브)으로 만들고, 스택당 1024비트(HBM4는 2048비트) 인터페이스를 뽑는다.
- **2.5D 패키징 필수** — 초광폭 배선은 PCB로 불가능. 프로세서 다이와 HBM 스택을 **실리콘 인터포저**(미세 배선층을 가진 실리콘 기판) 위에 나란히 올리고 인터포저 내부 배선으로 잇는다(TSMC CoWoS가 대표 공정). 신호 거리가 mm 단위로 짧아 핀당 에너지가 낮고, 낮은 핀 속도 × 압도적 폭 = 스택당 수백 GB/s–TB/s급 대역폭.
- **베이스 다이** — 스택 맨 아래 로직 공정으로 만든 **베이스 다이(로직 다이)**가 인터페이스와 테스트를 담당. HBM4 세대부터 이 베이스 다이가 커스텀 설계 경쟁의 무대가 됐다.
- **대가** — 인터포저·TSV·적층 수율 때문에 GB당 비용이 DDR의 몇 배, 용량은 스택당 수십 GB로 제한, 프로세서 옆 붙박이 패키징이라 증설 불가. "대역폭은 HBM, 용량은 바깥 계층(DDR·CXL·플래시)"이라는 분업이 여기서 나온다.

<figure>
<svg viewBox="0 0 800 280" role="img" aria-label="HBM 2.5D 패키지 단면도">
<defs><marker id="wh1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="110" y="30" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">프로세서</text>
<text x="470" y="30" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">HBM 스택 (DRAM 4–16장)</text>
<rect x="110" y="90" width="250" height="96" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="235" y="134" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU / NPU 다이</text>
<text x="235" y="152" text-anchor="middle" font-size="10" fill="var(--sub)">연산 본체</text>
<rect x="470" y="44" width="210" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="575" y="58" text-anchor="middle" font-size="10" fill="var(--sub)">DRAM 다이</text>
<rect x="470" y="68" width="210" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="470" y="92" width="210" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="470" y="116" width="210" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<line x1="520" y1="48" x2="520" y2="182" stroke="var(--sub)" stroke-dasharray="3 3"/>
<line x1="575" y1="48" x2="575" y2="182" stroke="var(--sub)" stroke-dasharray="3 3"/>
<line x1="630" y1="48" x2="630" y2="182" stroke="var(--sub)" stroke-dasharray="3 3"/>
<text x="690" y="110" font-size="10" fill="var(--sub)">TSV</text>
<text x="690" y="124" font-size="10" fill="var(--sub)">관통 적층</text>
<rect x="470" y="140" width="210" height="46" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="575" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">베이스 다이 (로직)</text>
<text x="575" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">인터페이스·테스트</text>
<text x="415" y="150" text-anchor="middle" font-size="10" fill="var(--sub)">초광폭 배선</text>
<text x="415" y="164" text-anchor="middle" font-size="10" fill="var(--sub)">1024–2048비트</text>
<rect x="90" y="190" width="620" height="34" rx="4" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="230" y="211" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">실리콘 인터포저 — 미세 배선층</text>
<path d="M340 186 V208 H500 V192" fill="none" stroke="var(--accent)" stroke-dasharray="4 3" marker-end="url(#wh1)"/>
<rect x="50" y="228" width="700" height="36" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="250" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">패키지 기판</text>
</svg>
<figcaption class="figcap">그림 — 2.5D 패키지 단면: 인터포저 위에 프로세서와 HBM 스택을 나란히 올리고 내부 배선으로 직결</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **메모리 월 대응의 "대역폭 측" 본진.** 연산 FLOPS는 메모리 대역폭보다 빨리 늘어 왔고, HBM은 그 격차를 패키징으로 틀어막는 기술이다. 컴퓨트 바운드가 아닌 워크로드에서 가속기 성능 상한 = HBM 대역폭.
- **LLM 추론의 지배 변수.** 자기회귀 디코딩은 파라미터·KV 캐시를 매 토큰 다시 읽는 대역폭 바운드 작업 — 토큰 생성 속도가 HBM 대역폭에 직결된다. GPU 세대 교체의 실질 스펙이 "HBM 몇 스택, 몇 TB/s"로 읽히는 이유.
- **PIM의 물리적 무대.** 연산을 메모리 쪽으로 옮기는 HBM-PIM(삼성 Aquabolt-XL이 상용 시도 원조), HBM 베이스 다이에 연산을 넣는 연구(StreamDQ의 역양자화 등)까지 — "메모리/PIM 트랙"과 "가속기 트랙"이 만나는 지점이 정확히 HBM 스택 안이다.
- **패키징 = 새 병목이자 새 설계 공간.** 인터포저 면적, 스택 수, 열 밀도가 가속기 플로어플랜을 규정한다. 공급망 관점에서도 CoWoS 캐파가 GPU 출하량을 결정해 온 것이 최근 수년의 현실.

## 세대·버전
대역폭은 스택 1개 기준.

| 세대 | 표준·연도 | 핀 속도 | 스택당 대역폭 | 핵심 변화 |
|---|---|---|---|---|
| HBM (1세대) | JESD235, 2013 | 1 Gb/s | 128 GB/s | 최초 표준. 1024비트·TSV 적층·인터포저 공식화 (첫 상용: 2015 AMD Fiji) |
| HBM2 | JESD235A, 2016 | 2 Gb/s | 256 GB/s | 속도·용량 2배, 8-Hi 적층 |
| HBM2E | JESD235B/C 개정, 2018–2020 | 3.2–3.6 Gb/s | 410–460 GB/s | 표준 개정판의 통칭. 12-Hi·16 GB급 스택 |
| HBM3 | JESD238, 2022 | 6.4 Gb/s | 819 GB/s | 채널 16개로 세분화, RAS(온다이 ECC) 강화 |
| HBM3E | 벤더 확장, 2023–2024 | 9.2–9.8 Gb/s | 1.2 TB/s급 | 3사 확장판(정식 별도 표준 아님), 12-Hi 36 GB |
| HBM4 | JESD270-4, 2025 | 8 Gb/s (JEDEC 기준) | 2 TB/s | **인터페이스 폭 2배(2048비트)**, 32채널, 16-Hi 64 GB. 벤더 실물은 10–11 Gb/s로 상회 |

## 왜 아무나 못 만드나 — 진입장벽
- **다이 박막화 50μm** — 일반 DRAM의 1/14 두께로 깎는 공정. BSI(후면 노출)·캐리어 웨이퍼 취급 노하우가 수년 단위로 쌓여야 한다.
- **TSV 정렬 ±1μm** — 다이를 수직 관통하는 실리콘 비아를 다단계 공정에서 이 정밀도로 맞춰야 하고, 층이 쌓일수록 누적 수율이 떨어진다.
- **본딩 기술 전환** — 아래 절의 마이크로범프 → 하이브리드 본딩 이행 자체가 수율 리스크가 큰 난제.
- **베이스 다이 로직화** — HBM4부터 파운드리가 만드는 로직 다이가 필요해, 메모리·파운드리·패키징 3자 협업 역량이 요구된다(→ `05_CoWoS_2.5D패키징.md`의 회사별 8단계 분업).
- **30년 DRAM 수율 노하우** — 자본을 투입한다고 시간이 압축되지 않는 누적 경험 자산이라, 신규 진입 자체가 구조적으로 막혀 있다.

## 어떻게 쌓나 — 본딩 기술 (MR-MUF · TC-NCF · HCB)
스택 층을 실제로 붙이는 방식 세 갈래가 병존한다. Z방향(본딩 두께)과 XY방향(연결 밀도)의 트레이드오프로 갈린다.

| 방식 | 채택사 | 원리 | 수율(2026 기준) | 특징 |
|---|---|---|---|---|
| **MR-MUF** | SK하이닉스 | 모든 층의 마이크로범프를 한 번에 녹여 접합 | 약 80% | 전 층 동시 접합으로 누적 결함 회피, HBM4 16층 양산 중(30μm 박막+신규 EMC) |
| **TC-NCF** | 삼성·마이크론 | NCF 필름을 층마다 라미네이션·열압착 | 약 60~70% | 칩 간격 7μm까지 축소 가능하나 공정 시간 김. 마이크론은 HBM4까지 이 방식 유지 |
| **HCB(하이브리드 본딩)** | 삼성(선행) | 마이크로범프 없이 구리 패드끼리 직접 접합 | 약 10%(양산 초기) | 피치 2μm까지 가능한 차세대 — 삼성만 HBM4 16-Hi에 시도, SK·마이크론은 HBM5부터 |

- **공급망**: TC 본더는 한국(한미반도체 약 71%)이 주도, 하이브리드 본더는 네덜란드 BESI가 사실상 독점, EMC·NCF 소재는 일본 의존 — 본딩 방식 선택이 곧 장비·소재 공급망 전략이 된다.
- **로드맵**: 2026~2027년은 MR-MUF가 주력을 유지하고 하이브리드 본딩이 병행 개발되다가, HBM5(2028)에서 하이브리드 본딩이 주류로 넘어갈 전망.
- **대조 검증(2026-07-31)**: SK하이닉스 MR-MUF 유지·삼성 하이브리드 본딩 채택·HCB 수율 약 10%는 [TrendForce](https://www.trendforce.com/news/2026/04/29/news-sk-hynix-reportedly-completes-12-high-hybrid-bonding-hbm-validation-works-to-raise-yields-for-mass-production/)·[Tom's Hardware](https://www.tomshardware.com/pc-components/dram/samsung-to-adopt-hybrid-bonding-for-hbm4-memory) 보도로 확인. MR-MUF 80%·TC-NCF 60~70% 수율, 한미반도체 71%·BESI 독점 수치는 원출처(SemiHub, 각주 없음) 그대로라 미검증 — 발췌 인용 시 주의.

## 현재 전선 (2026)
- **공급 3사 구도의 재편.** SK하이닉스가 점유율 약 62%(2025)로 선두, Micron이 삼성을 제쳤다는 집계가 나온 상태 — HBM3E까지의 성적표. 2026년 승부는 HBM4로 넘어갔고, 삼성·SK하이닉스가 양산을 2026년 초로 앞당기며 NVIDIA 차기 플랫폼(16-Hi 물량) 수주 경쟁 중.
- **커스텀 베이스 다이 전쟁.** HBM4부터 베이스 다이가 로직 공정으로 넘어가면서, 삼성은 자사 4nm 파운드리로 메모리+로직 수직 통합, SK하이닉스는 TSMC와 협력. "표준 상품"이던 HBM이 고객별 커스텀 부품으로 변하는 중 — 메모리 업체가 파운드리 생태계에 편입되는 구조 변화.
- **HBM-PIM의 상용 재도전.** 연구 단계(Aquabolt-XL, HC33 2021)를 지나 LLM 추론 특화로 피벗한 PIM이 상용 진입을 노리는 국면(`_Papers/maps/04_Memory.md` 계보 2 참고). 베이스 다이에 어떤 연산을 넣을지가 학계·업계 공통 질문.
- **HBF(High Bandwidth Flash) 파생.** NAND를 HBM처럼 적층·광폭 연결해 "용량은 크고 대역폭은 HBM급에 근접"을 노리는 시도 — SanDisk 주도, SK하이닉스와 표준화 협력(2025). LLM 추론의 용량 바운드(KV 캐시·가중치)가 동력. 표준화 현황·연구 전선(TileLens·FlashAccel)은 별도 노트 → `04_HBF.md`.
- **HBM4E와 그 너머.** 2027–2028 목표의 벤더 로드맵 경쟁(핀 속도 추가 상향·16-Hi 이상). 열 밀도와 적층 수율이 물리적 제약으로 부상.
- **HBM5(2028) 로드맵 스냅샷.** 스택당 약 4 TB/s, 약 100 W, 4,096비트 인터페이스, 2nm 베이스 다이, 열을 옆으로 빼는 Heat Path Block 냉각 구조가 거론 중 — 경쟁축이 "대역폭"에서 "열·전력 관리"로 넘어가는 신호. 베이스 다이도 HBM4E부터 고객 맞춤 캐시·인터페이스·로직을 넣는 반맞춤 부품으로 변하는 흐름.
- **2.5D 패키징이 실제 병목.** 위 세대 전환은 전부 `05_CoWoS_2.5D패키징.md`의 인터포저·본딩 캐파에 종속된다 — 메모리 스펙이 좋아져도 붙일 수 있는 물량이 패키징 공급에 막힌다.

<figure>
<svg viewBox="0 0 800 210" role="img" aria-label="HBM 파생 지도 — HBM-PIM과 HBF">
<defs><marker id="wh2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="30" y="80" width="200" height="52" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="130" y="100" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBM (기본형)</text>
<text x="130" y="116" text-anchor="middle" font-size="10" fill="var(--sub)">DRAM 적층 + 베이스 다이</text>
<path d="M230 96 C 280 96, 290 48, 330 48" fill="none" stroke="var(--sub)" marker-end="url(#wh2)"/>
<path d="M230 116 C 280 116, 290 166, 330 166" fill="none" stroke="var(--sub)" marker-end="url(#wh2)"/>
<rect x="334" y="22" width="240" height="52" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="454" y="42" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBM-PIM</text>
<text x="454" y="58" text-anchor="middle" font-size="10" fill="var(--sub)">베이스 다이에 연산 삽입</text>
<rect x="334" y="140" width="240" height="52" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="454" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBF</text>
<text x="454" y="176" text-anchor="middle" font-size="10" fill="var(--sub)">DRAM 대신 NAND 적층</text>
<path d="M574 44 H590" fill="none" stroke="var(--sub)" marker-end="url(#wh2)"/>
<path d="M574 162 H590" fill="none" stroke="var(--sub)" marker-end="url(#wh2)"/>
<text x="598" y="40" font-size="10" fill="var(--sub)">연산 이동 축</text>
<text x="598" y="54" font-size="10" fill="var(--sub)">연산을 메모리 쪽으로</text>
<text x="598" y="158" font-size="10" fill="var(--sub)">용량 축</text>
<text x="598" y="172" font-size="10" fill="var(--sub)">용량 크게 · 대역폭은 근접</text>
</svg>
<figcaption class="figcap">그림 — 같은 스택 구조에서 갈라진 두 파생: 베이스 다이에 연산(HBM-PIM), DRAM을 NAND로 교체(HBF)</figcaption>
</figure>

## 계보·논문 연결
- 관계 지도: `_Papers/maps/04_Memory.md` **계보 3 "LLM 메모리 장벽: HBM 대안 지도"**의 중심 — 용량 축(HBF 표준화·FlashAccel), 연산 이동 축(StreamDQ = HBM 베이스 다이 역양자화), 계층 축(CXL 티어링)이 전부 "HBM만으로 부족한 지점"에서 갈라져 나온다. **계보 2 "PIM"**의 상용 진입 축(삼성 LPDDR5X-PIM, HC 2026)도 같은 뿌리.
- 도메인 큐 `_Papers/domains/04_Memory.md`:
  - 삼성 Aquabolt-XL HBM-PIM (HotChips 33, 2021) — HBM-PIM 상용 시도의 원조 발표.
  - TokenStack (2026) — HBM-PIM 활용 연구.
  - **TileLens** (Ju 외, 조지아텍 Qureshi 그룹, 2026) — HBF급 대용량 메모리의 read amplification을 tile-major 레이아웃으로 해결, HBM 전용 대비 1% 이내.
  - **FlashAccel** (Wang 외, CAS, 2026) — HBF를 GPU에 직접 통합해 LLM 추론 처리량 2.54배. HBF 시스템 연구의 선두주자.
- 관련 큐 `_Papers/domains/05_Interconnect.md`: HBM과 짝을 이루는 스케일업 패브릭(NVSwitch·광 축) — 대역폭 문제의 "패키지 밖" 절반.
- 핫칩스 수집: `_Papers/_HotChips/` — GPU·가속기 발표 슬라이드의 HBM 스펙 변천 추적용.

## 1차 자료
- JEDEC 공식: https://www.jedec.org — HBM 표준(JESD235 계열, JESD238, JESD270-4)은 무료 가입 후 다운로드 가능. HBM4(JESD270-4)는 미수집 — JEDEC에서 받아 `Memory_DRAM/` 폴더에 추가할 것.

### 로컬 수집본
경로는 이 문서(`Notes/Wiki/`) 기준 상대경로.
- **HBM3 스펙 원문**: `../../_ChipStandards/_whitepapers/Memory_DRAM/JEDEC_HBM3_JESD238B.pdf`
- **PIM 파생 절(§왜 중요한가·§현재 전선) 배경 — Mutlu 그룹 5종** (같은 `Memory_DRAM/` 폴더):
  - `../../_ChipStandards/_whitepapers/Memory_DRAM/Mutlu_Modern-Primer-on-PIM.pdf` — PIM 입문 서베이. "PIM의 물리적 무대" 절의 개념 원전.
  - `../../_ChipStandards/_whitepapers/Memory_DRAM/Mutlu_Memory-Centric-Computing_2025.pdf` — 메모리 중심 컴퓨팅 2025년판 정리. HBM-PIM 상용 재도전 국면의 학술 배경.
  - `../../_ChipStandards/_whitepapers/Memory_DRAM/Mutlu_Intelligent-Architectures-for-Intelligent-Machines.pdf` — "연산을 데이터 쪽으로" 논지의 선언문 격 — PIM 절의 문제의식과 동일.
  - `../../_ChipStandards/_whitepapers/Memory_DRAM/Mutlu_RowHammer-survey.pdf` — DRAM 교란 오류 서베이. 적층 밀도가 올라가는 HBM에서도 유효한 신뢰성 축.
  - `../../_ChipStandards/_whitepapers/Memory_DRAM/Mutlu_RowHammer-retrospective.pdf` — RowHammer 10년 회고 — HBM3의 RAS·온다이 ECC 강화가 왜 들어갔는지의 배경.
- **HBM 대비 GDDR 경로** (폭 좁고 핀 속도 높은 반대 철학 — "폭 대 속도" 비교용):
  - `../../_ChipStandards/_whitepapers/Memory_DRAM/JEDEC_GDDR6_JESD250D.pdf` — GDDR6 표준 원문.
  - `../../_ChipStandards/_whitepapers/메모리_기타/Micron_GDDR6_8gb_brief.pdf` — GDDR6 실물 제품 브리프.
- 비교용 DDR5 스펙: `../../_ChipStandards/_whitepapers/메모리_DDR5/DDR5 Spec JESD79-5.pdf`
