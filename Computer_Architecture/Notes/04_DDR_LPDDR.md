---
id: 04_DDR_LPDDR
title: DDR / LPDDR — Double Data Rate SDRAM · Low-Power DDR
type: concept
domain: [memory]
status: draft
---

# DDR / LPDDR — Double Data Rate SDRAM · Low-Power DDR
> 범용 시스템 메모리의 두 계열. DDR = 소켓형 DIMM 중심의 서버·PC 주메모리, LPDDR = 저전력·직결(soldered) 모바일 메모리 — 지금은 LPDDR이 AI 서버로 역류하는 중.

## 무엇인가

**DDR** — 클럭 상승·하강 양 에지에 데이터를 전송하는 JEDEC 표준 DRAM 계열.

- **DDR4→DDR5 구조 변화** — DIMM당 채널이 독립 32비트(+ECC) 서브채널 2개로 분할, 뱅크 수 확대(뱅크 그룹 강화), 온다이 ECC 도입, 전원 관리 IC(PMIC)가 모듈 위로 올라왔다.
- **속도** — DDR4 1600–3200 MT/s → DDR5 초기 4800–6400 MT/s → JESD79-5C(2024) 갱신에서 8800 MT/s까지 타이밍 정의.
- **MRDIMM**(Multiplexed Rank DIMM) — 두 랭크를 멀티플렉서로 병렬 구동해 모듈 대역폭을 배로 올리는 JEDEC 표준 모듈. 1세대가 8800 MT/s·최대 256 GB로 Intel Xeon 6(Granite Rapids)에서 상용화. 핀 변경 없이 DDR5 칩으로 "DDR6급" 대역폭을 내는 중간 다리.

**LPDDR** — 같은 DRAM을 저전압·저전력 I/O로 재설계한 계열. 기판에 직접 납땜(또는 패키지-온-패키지)해 짧은 배선으로 신호 품질·전력을 잡는다.

- **세대** — LPDDR5(2019, 6400 MT/s) → LPDDR5X(2021, 8533 MT/s) → LPDDR6(JESD209-6, 2025-07)은 10,667–14,400 MT/s로 출발.
- **LPDDR6 채널 재설계** — 12비트 하프채널 2개를 묶은 24비트 채널 구조로 채널 아키텍처 자체를 바꿨고, 모바일뿐 아니라 AI 서버를 명시적 표적으로 삼는다.

**경계 붕괴** — 전통 구분 "서버 = DDR(RDIMM), 모바일 = LPDDR"이 무너지는 중.

- **서버로 역류한 LPDDR** — NVIDIA Grace CPU는 서버인데 LPDDR5X를 채택, Apple M 시리즈는 LPDDR을 SoC 패키지에 직결한 통합 메모리로 CPU·GPU가 같은 풀을 쓴다.
- **SOCAMM** — LPDDR을 서버에서 교체·증설 가능하게 만드는 모듈 규격(LPDDR5X 기반, Micron·SK hynix가 NVIDIA GB300용으로 공개, 128 GB·14×90 mm).
- **SOCAMM2** — 그 후속(LPDDR6 기반, JEDEC 표준화 진행 중)이 이 역류를 제도화하는 중.

<figure>
<svg viewBox="0 0 800 250" role="img" aria-label="DDR 메모리 계층 팬아웃 — 채널부터 뱅크까지">
<defs><marker id="wd1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="40" y="30" width="200" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="140" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">채널</text>
<text x="140" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">컨트롤러 ↔ 모듈 경로</text>
<path d="M240 54 H296" fill="none" stroke="var(--sub)" marker-end="url(#wd1)"/>
<rect x="300" y="30" width="200" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">DIMM (모듈)</text>
<text x="400" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">DDR5: 32비트 서브채널 ×2</text>
<path d="M500 54 H556" fill="none" stroke="var(--sub)" marker-end="url(#wd1)"/>
<rect x="560" y="30" width="200" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="660" y="50" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">랭크</text>
<text x="660" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">함께 선택되는 칩 집합</text>
<path d="M660 78 C 660 108, 140 96, 140 126" fill="none" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#wd1)"/>
<rect x="40" y="130" width="200" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="140" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">DRAM 칩</text>
<text x="140" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">모듈 위 개별 다이</text>
<path d="M240 154 H296" fill="none" stroke="var(--sub)" marker-end="url(#wd1)"/>
<rect x="300" y="130" width="200" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">뱅크 그룹</text>
<text x="400" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">DDR4 도입 · DDR5 강화</text>
<path d="M500 154 H556" fill="none" stroke="var(--sub)" marker-end="url(#wd1)"/>
<rect x="560" y="130" width="200" height="48" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="660" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">뱅크</text>
<text x="660" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">독립 동작하는 셀 어레이</text>
<rect x="40" y="198" width="720" height="34" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="219" text-anchor="middle" font-size="11" fill="var(--fg)">계층 아래로 갈수록 병렬성 — 여러 뱅크가 동시에 동작하며 대역폭을 채운다</text>
</svg>
<figcaption class="figcap">그림 — 채널→DIMM→랭크→칩→뱅크 그룹→뱅크의 포함 계층 팬아웃</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점

- **메모리 월의 전력 축**: 대용량 DDR5 서버에서 DRAM 전력이 CPU 전력을 넘어서는 지경이 됐다. Grace가 LPDDR5X로 간 이유가 정확히 이것 — 최대 500 GB/s를 약 16 W에 공급, 같은 대역폭의 DDR5 대비 약 1/5 전력. 메모리 월은 대역폭 문제이면서 동시에 pJ/bit 문제임을 보여주는 실물 사례.
- **LLM 추론 관점**: 추론 스택에서 HBM(최고 대역폭·고가) – LPDDR(중간 대역폭·저전력·대용량) – DDR/CXL(용량층)의 3층 구도가 형성됐다. KV 캐시·수백 GB급 가중치의 오프로드 목적지로 LPDDR이 "HBM 대안 지도"의 유력 후보이며, SOCAMM은 그걸 서버 폼팩터로 만든 것. Rubin CPX가 prefill 전용칩에 HBM 대신 GDDR7을 쓰는 것과 같은 논리 — 워크로드 단계별로 메모리 계열을 골라 쓰는 시대.
- **PIM 트랙 관점**: PIM 상용화의 최단 경로가 LPDDR이다. 표준화 장벽이 HBM보다 낮고 온디바이스 AI 수요와 맞물리기 때문. 삼성·SK하이닉스가 LPDDR6-PIM 공동 표준화에 나선 것은 PIM이 "한 회사의 특수품"에서 "표준 메모리의 기능"으로 넘어가는 문턱 — 메모리/PIM 트랙 학부생에게는 관전 포인트 1순위.

<figure>
<svg viewBox="0 0 800 220" role="img" aria-label="메모리 3계열 위치 지도 — DDR·LPDDR·HBM">
<defs><marker id="wd2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="30" y="40" width="230" height="96" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="145" y="62" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">DDR (RDIMM)</text>
<text x="145" y="80" text-anchor="middle" font-size="10" fill="var(--sub)">축: 용량·범용</text>
<text x="145" y="96" text-anchor="middle" font-size="10" fill="var(--sub)">서버·PC 주메모리 (소켓 증설)</text>
<text x="145" y="112" text-anchor="middle" font-size="10" fill="var(--sub)">MRDIMM 8800 MT/s (Xeon 6)</text>
<rect x="285" y="40" width="230" height="96" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="400" y="62" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">LPDDR (SOCAMM)</text>
<text x="400" y="80" text-anchor="middle" font-size="10" fill="var(--sub)">축: 전력 효율 (pJ/bit)</text>
<text x="400" y="96" text-anchor="middle" font-size="10" fill="var(--sub)">모바일 → AI 서버 역류</text>
<text x="400" y="112" text-anchor="middle" font-size="10" fill="var(--sub)">Grace 500 GB/s를 약 16 W에</text>
<rect x="540" y="40" width="230" height="96" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="655" y="62" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBM</text>
<text x="655" y="80" text-anchor="middle" font-size="10" fill="var(--sub)">축: 대역폭</text>
<text x="655" y="96" text-anchor="middle" font-size="10" fill="var(--sub)">GPU·AI 가속기 직결</text>
<text x="655" y="112" text-anchor="middle" font-size="10" fill="var(--sub)">고가 · 패키지 붙박이</text>
<path d="M260 88 H281" fill="none" stroke="var(--sub)" marker-end="url(#wd2)"/>
<path d="M515 88 H536" fill="none" stroke="var(--sub)" marker-end="url(#wd2)"/>
<rect x="30" y="160" width="740" height="36" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="182" text-anchor="middle" font-size="11" fill="var(--fg)">LLM 추론 3층 구도 — HBM(최고 대역폭·고가) / LPDDR(중간 대역폭·저전력·대용량) / DDR·CXL(용량층)</text>
</svg>
<figcaption class="figcap">그림 — 세 계열의 축 분담: 용량·범용(DDR) — 전력 효율(LPDDR) — 대역폭(HBM), 화살표는 대역폭/와트 요구 증가 방향</figcaption>
</figure>

## 세대·버전

| 표준 | JEDEC 문서 (발표) | 데이터율 | 비고 |
|---|---|---|---|
| DDR4 | JESD79-4 (2012-09) | 1600–3200 MT/s | 뱅크 그룹 도입 |
| DDR5 | JESD79-5 (2020-07) | 4800–6400 MT/s (초기) | 서브채널 2분할·온다이 ECC·모듈 PMIC |
| DDR5 갱신 | JESD79-5C (2024-04) | 8800 MT/s까지 정의 | 보안(PRAC 등)·고속 타이밍 확장 |
| MRDIMM 1세대 | JEDEC 표준 모듈 | 8800 MT/s | 최대 256 GB, Xeon 6(Granite Rapids) 상용 |
| LPDDR5 | JESD209-5 (2019-02) | 6400 MT/s | |
| LPDDR5X | JESD209-5B (2021) | 8533 MT/s | Grace·SOCAMM·최신 모바일 AP의 주력 |
| LPDDR6 | JESD209-6 (2025-07) | 10,667–14,400 MT/s | 24비트 채널(12비트 하프채널 ×2), 모바일+AI 서버 표적 |

## 현재 전선 (2026)

- **LPDDR6 양산 경쟁**: 삼성·SK하이닉스가 ISSCC 2026에서 LPDDR6 구현을 나란히 발표 — 표준 발표(2025-07)에서 실리콘 경쟁 단계로 진입.
- **SOCAMM2 표준화**: JEDEC이 LPDDR6 기반 SOCAMM2(최대 512 GB급 로드맵)를 개발 중 — LPDDR의 서버 진입을 벤더 전용(1세대 SOCAMM)에서 개방 표준으로 격상하는 단계.
- **LPDDR6-PIM 표준화**: 삼성·SK하이닉스 공동으로 JEDEC 표준 등록 추진 중(2024-12 협력 발표). JEDEC 로드맵 프리뷰에 PIM이 올라왔으나 발표 시점 미정 — 확정 스펙은 아직 없음. 삼성 LPDDR5X-PIM 발표는 `_Papers/maps/04_Memory.md`에 HC 2026 항목으로 등록돼 있음.
- **MRDIMM 확산**: 1세대(8800)가 Granite Rapids에서 상용화됐고 Intel이 Xeon 6 플랫폼에 2세대 MRDIMM 지원을 예고 — DDR6 전까지 서버 대역폭을 버티는 다리 역할.
- **DDR6 준비**: JEDEC에서 차기 DDR6 논의 진행 중이나 표준 미발표 — 그 공백기를 MRDIMM(대역폭)과 LPDDR/SOCAMM(대역폭/와트)이 나눠 메우는 구도.

## 계보·논문 연결

- `_Papers/maps/04_Memory.md` **본진** — 계보 1(DRAM 신뢰성: RowHammer → ColumnDisturb)은 DDR5 JESD79-5C의 보안·리프레시 강화와 직결. 계보 2(PIM 연구→상용)는 LPDDR-PIM 표준화의 학술 배경. 계보 3(LLM 메모리 장벽)의 용량 축(HBF)·계층 축(HyMCache 7/21 일일, HybridTier ASPLOS'26)·연산 이동 축(StreamDQ 7/13 주)이 전부 "HBM 대안으로서의 LPDDR/CXL/플래시" 지형 위에 있음.
- `_Papers/maps/03_NPU.md` 계보 2(LLM 추론 서빙) — 추론의 메모리 바운드 성격이 이 문서의 수요측 근거. PIM 접점(HPIM·PIMphony)은 04_Memory와 겹치는 노드.
- `_Papers/maps/05_Interconnect.md` — CXL 축(패키지 밖 캐시일관 메모리 확장)은 DDR/LPDDR 계층 위에 얹히는 확장층으로 상보적.
- 관련 로컬 노트: `_ChipStandards\메모리·PIM.md` (벤더별 수집 인덱스)

## 1차 자료

- JEDEC LPDDR6 발표(JESD209-6, 2025-07-09): https://www.jedec.org/news/pressreleases/jedec%C2%AE-releases-new-lpddr6-standard-enhance-mobile-and-ai-memory-performance
- JEDEC DDR5 표준 페이지(JESD79-5 계열): https://www.jedec.org/standards-documents/docs/jesd79-5d · JESD79-5C 갱신 발표: https://www.jedec.org/news/pressreleases/jedec-updates-jesd79-5c-ddr5-sdram-standard-elevating-performance-and-security
- JEDEC LPDDR5/5X(JESD209-5C): https://www.jedec.org/standards-documents/docs/jesd209-5c
- NVIDIA Grace(LPDDR5X 채택 근거): https://www.nvidia.com/en-us/data-center/grace-cpu-superchip/

### 로컬 수집본
경로는 이 문서(`Notes/Wiki/`) 기준 상대경로.
- **DDR5**:
  - `../../_ChipStandards/_whitepapers/메모리_DDR5/DDR5 Spec JESD79-5.pdf` — DDR5 표준 원문.
  - `../../_ChipStandards/_whitepapers/메모리_DDR5/Micron_DDR5.pdf` — Micron DDR5 실물 데이터시트.
- **DDR4 실물 데이터시트 5종** — 스펙이 아니라 실물 타이밍 파라미터(tCL·tRCD·tRP·tRFC 등) 볼 때 이쪽:
  - `../../_ChipStandards/_whitepapers/메모리_DDR4/Samsung_DDR4_8Gb_x8_K4A8G085WC.pdf`
  - `../../_ChipStandards/_whitepapers/메모리_DDR4/Samsung_DDR4_8Gb_x16_K4A8G165_Rev1.5.pdf`
  - `../../_ChipStandards/_whitepapers/메모리_DDR4/SKHynix_DDR4_8Gb_H5AN8G6NAFR_45p.pdf`
  - `../../_ChipStandards/_whitepapers/메모리_DDR4/Micron_DDR4_8Gb.pdf`
  - `../../_ChipStandards/_whitepapers/메모리_DDR4/Micron_DDR4_16Gb_MT40A1G16.pdf`
- **LPDDR**:
  - `../../_ChipStandards/_whitepapers/메모리_기타/Micron_LPDDR4.pdf`
  - `../../_ChipStandards/_whitepapers/메모리_기타/Micron_LPDDR5_LPDDR5X.pdf` — Grace·SOCAMM 절의 실물 근거.
- 비교용 HBM 표준: `../../_ChipStandards/_whitepapers/Memory_DRAM/JEDEC_HBM3_JESD238B.pdf`
