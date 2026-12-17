---
id: 04_PIM
title: PIM / NDP — Processing-in/near-Memory
type: concept
domain: [memory]
status: draft
---

# PIM / NDP — Processing-in/near-Memory
> 연산을 데이터 있는 곳으로 옮긴다. DRAM 내부·옆·3D 로직 다이에 연산 유닛을 심어 CPU↔메모리 데이터 이동 자체를 줄이는 아키텍처 계열.

## 무엇인가
- **문제** — 현대 시스템에서 데이터를 메모리에서 프로세서로 끌어오는 에너지·시간이 실제 연산보다 더 크다(45nm 기준 64비트 DRAM 접근 ≈ 640 pJ, 64비트 FP 덧셈 ≈ 0.9 pJ). AI·빅데이터 워크로드는 연산 집약도(Arithmetic Intensity)가 낮아 이 "메모리 벽"에 직접 충돌한다.
- **PIM의 답** — 연산 유닛을 메모리 다이 안/옆에 심는다. 데이터를 꺼내 오지 않아도 되므로 버스 에너지·지연이 사라지고 DRAM 내부 대역폭(수십 TB/s 이상)을 활용할 수 있다.
- **세 갈래**: ① **PuM(Processing *using* Memory)** — 센스앰프를 연산기로 전용, 추가 실리콘 없음 / ② **PnM-bank** — DRAM 뱅크 옆에 소형 코어 삽입(UPMEM DPU) / ③ **PnM-stack** — 3D 적층 HBM 베이스 다이에 SIMD·매트릭스 유닛 탑재(Samsung AquaBolt-XL, SK Hynix AiM).
- **NDP(Near-Data Processing)** — CXL 메모리 모듈이나 버퍼 다이에 연산 능력을 더한 변형. "in-memory"는 아니지만 데이터 이동은 대폭 줄어든다.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="PIM 세 갈래 분류 도식">
<defs>
  <marker id="par" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<!-- 전통 구조 -->
<rect x="20" y="20" width="220" height="68" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="130" y="44" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">전통 구조</text>
<text x="130" y="62" text-anchor="middle" font-size="10" fill="var(--sub)">CPU/GPU ← 버스 ← DRAM</text>
<text x="130" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">데이터 이동 = 에너지의 대부분</text>
<!-- 화살표 -->
<line x1="130" y1="88" x2="130" y2="110" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#par)"/>
<text x="135" y="100" font-size="9" fill="var(--sub)">PIM 접근</text>
<!-- PuM -->
<rect x="20" y="120" width="220" height="80" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="130" y="143" text-anchor="middle" font-size="11" font-weight="700" fill="var(--accent)">PuM</text>
<text x="130" y="160" text-anchor="middle" font-size="10" fill="var(--fg)">센스앰프 → 연산기 전용</text>
<text x="130" y="176" text-anchor="middle" font-size="9" fill="var(--sub)">Ambit (2017), SIMDRAM (2021)</text>
<text x="130" y="189" text-anchor="middle" font-size="9" fill="var(--sub)">추가 실리콘 없음, 벌크 비트연산</text>
<!-- PnM-bank -->
<rect x="290" y="120" width="220" height="80" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="143" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">PnM-bank</text>
<text x="400" y="160" text-anchor="middle" font-size="10" fill="var(--fg)">뱅크 옆 소형 코어</text>
<text x="400" y="176" text-anchor="middle" font-size="9" fill="var(--sub)">UPMEM DPU (2019, 상용)</text>
<text x="400" y="189" text-anchor="middle" font-size="9" fill="var(--sub)">2500 DPU, 112 GiB 실제 제품</text>
<!-- PnM-stack -->
<rect x="560" y="120" width="220" height="80" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="670" y="143" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">PnM-stack</text>
<text x="670" y="160" text-anchor="middle" font-size="10" fill="var(--fg)">HBM 베이스 다이에 연산</text>
<text x="670" y="176" text-anchor="middle" font-size="9" fill="var(--sub)">Samsung AquaBolt-XL, SK Hynix AiM</text>
<text x="670" y="189" text-anchor="middle" font-size="9" fill="var(--sub)">TB/s급 내부 대역폭 활용</text>
<!-- NDP-CXL -->
<rect x="155" y="228" width="490" height="60" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="250" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">NDP (Near-Data Processing)</text>
<text x="400" y="267" text-anchor="middle" font-size="10" fill="var(--sub)">CXL 메모리 모듈·버퍼 다이에 연산 추가 — 데이터 이동 최소화, in-memory는 아님</text>
<text x="400" y="279" text-anchor="middle" font-size="9" fill="var(--sub)">TokenStack (2026), PIMphony (2026)</text>
</svg>
</figure>

## 왜 중요한가
- **대역폭 한계 돌파** — DRAM 내부 대역폭은 외부 핀 대역폭의 10–100배. 연산을 안으로 옮기면 그 폭을 쓸 수 있다.
- **에너지** — 데이터 이동이 줄어드는 만큼 에너지가 줄어든다. AI 추론·게놈·그래프 같은 메모리 집약 워크로드에서 10배 이상 에너지 절감 보고.
- **LLM 서빙 병목** — Decode 단계는 Roofline상 메모리-바운드. 토큰당 대역폭이 연산 능력보다 먼저 바닥난다 → PIM이 직접적 해법.
- **산업 실물** — UPMEM은 양산 서버 제품, Samsung·SK Hynix AiM은 HBM 기반 PIM 상용화 단계. 연구 아이디어가 아니다.

## 핵심 구조

### PuM (Processing *using* Memory)
DRAM의 센스앰프(SA)는 원래 셀 전압을 증폭해 0/1을 판별하는 회로. 같은 행에 있는 여러 셀의 SA를 동시에 작동시켜 비트 단위 AND/OR/NOT을 셀 수준에서 실행한다. 추가 실리콘이 필요 없는 대신 지원 연산이 제한적(불리언, 간단한 산술).
- **Ambit (2017)** — Dual-row activation으로 3개 SA 상호작용 → Bulk bitwise. 벤치마크에서 특정 패턴 32배 속도향상.
- **SIMDRAM (2021)** — PuM ISA 계층 정의, 컴파일러 연구로 이어짐.

### PnM-bank (Processing near Memory)
DRAM 뱅크 바로 옆에 소형 in-order 코어를 삽입. 셀을 건드리지 않아 표준 DRAM 셀과 호환.
- **UPMEM DPU** — 20 MHz RISC 코어 + 64 MB DRAM. 서버 DIMM 슬롯에 꽂히는 상용 제품. 데이터베이스·생명정보·머신러닝 사전처리에서 CPU 대비 수배 에너지 절감.

### PnM-stack (3D HBM-PIM)
HBM의 베이스 다이(로직 공정)에 SIMD·MAC 유닛 탑재. DRAM 다이↔베이스다이 내부 연결이 외부 핀보다 훨씬 넓다.
- **Samsung AquaBolt-XL** — HBM2E PIM. 뱅크당 16×FP16 MAC. HC33 발표(2021).
- **SK Hynix AiM (Accelerator in Memory)** — GDDR6 기반, LLM Attention 연산 타깃. HC 발표 2022·2023.

<figure>
<svg viewBox="0 0 820 270" role="img" aria-label="PIM 상용화 타임라인">
<defs>
  <marker id="tar" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<!-- 타임라인 축 -->
<line x1="60" y1="130" x2="775" y2="130" stroke="var(--line-2)" stroke-width="2" marker-end="url(#tar)"/>
<!-- 연도 레이블 -->
<text x="95"  y="148" text-anchor="middle" font-size="9" fill="var(--sub)">1997</text>
<text x="200" y="148" text-anchor="middle" font-size="9" fill="var(--sub)">2015</text>
<text x="310" y="148" text-anchor="middle" font-size="9" fill="var(--sub)">2017</text>
<text x="420" y="148" text-anchor="middle" font-size="9" fill="var(--sub)">2019</text>
<text x="530" y="148" text-anchor="middle" font-size="9" fill="var(--sub)">2021</text>
<text x="625" y="148" text-anchor="middle" font-size="9" fill="var(--sub)">2024–25</text>
<text x="740" y="148" text-anchor="middle" font-size="9" fill="var(--sub)">2026</text>
<!-- 눈금 -->
<line x1="95"  y1="124" x2="95"  y2="136" stroke="var(--line-2)"/>
<line x1="200" y1="124" x2="200" y2="136" stroke="var(--line-2)"/>
<line x1="310" y1="124" x2="310" y2="136" stroke="var(--line-2)"/>
<line x1="420" y1="124" x2="420" y2="136" stroke="var(--line-2)"/>
<line x1="530" y1="124" x2="530" y2="136" stroke="var(--line-2)"/>
<line x1="625" y1="124" x2="625" y2="136" stroke="var(--line-2)"/>
<line x1="740" y1="124" x2="740" y2="136" stroke="var(--line-2)"/>
<!-- 위(개념/연구) -->
<line x1="95"  y1="124" x2="95"  y2="78" stroke="var(--accent)" stroke-dasharray="3 2"/>
<rect x="49"  y="44" width="92" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="95"  y="59" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">Patterson IRAM</text>
<text x="95"  y="72" text-anchor="middle" font-size="9" fill="var(--sub)">PIM 원초 제안</text>
<line x1="200" y1="124" x2="200" y2="78" stroke="var(--accent)" stroke-dasharray="3 2"/>
<rect x="166" y="44" width="68" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="200" y="59" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">Ahn+ PEI</text>
<text x="200" y="72" text-anchor="middle" font-size="9" fill="var(--sub)">PIM ISA 제안</text>
<line x1="310" y1="124" x2="310" y2="78" stroke="var(--accent)" stroke-dasharray="3 2"/>
<rect x="263" y="44" width="94" height="34" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="310" y="59" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">Seshadri Ambit</text>
<text x="310" y="72" text-anchor="middle" font-size="9" fill="var(--sub)">PuM 구현</text>
<!-- 아래(상용/제품) -->
<line x1="420" y1="136" x2="420" y2="182" stroke="var(--fg)" stroke-dasharray="3 2"/>
<rect x="379" y="182" width="82" height="34" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="420" y="197" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">UPMEM DPU</text>
<text x="420" y="210" text-anchor="middle" font-size="9" fill="var(--sub)">첫 상용 PIM 서버</text>
<line x1="530" y1="136" x2="530" y2="182" stroke="var(--fg)" stroke-dasharray="3 2"/>
<rect x="485" y="182" width="91" height="34" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="530" y="197" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">AquaBolt / AiM</text>
<text x="530" y="210" text-anchor="middle" font-size="9" fill="var(--sub)">HBM-PIM 양산</text>
<line x1="625" y1="136" x2="625" y2="182" stroke="var(--fg)" stroke-dasharray="3 2"/>
<rect x="579" y="182" width="93" height="34" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="625" y="197" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">PathfindingPIM</text>
<text x="625" y="210" text-anchor="middle" font-size="9" fill="var(--sub)">설계공간 체계화</text>
<line x1="740" y1="136" x2="740" y2="182" stroke="var(--fg)" stroke-dasharray="3 2"/>
<rect x="676" y="182" width="128" height="34" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="740" y="197" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">TokenStack·PIMphony</text>
<text x="740" y="210" text-anchor="middle" font-size="9" fill="var(--sub)">LLM 서빙 PIM</text>
<text x="60"  y="30" font-size="9" fill="var(--sub)">▲ 개념·연구</text>
<text x="60" y="248" font-size="9" fill="var(--sub)">▼ 상용·제품</text>
</svg>
</figure>

## 현재 전선 (2026)
- **LLM Decode 타깃** — Attention의 KV 캐시 접근이 메모리 바운드 → HBM-PIM의 내부 대역폭으로 직접 처리. TokenStack(HBMPIM, 2026), PIMphony(long-context, 2026) 두 편이 같은 해 나옴.
- **HeteRoPIM (2025)** — 이종 PIM 장치(UPMEM + HBM-PIM)를 혼합해 워크로드별 최적 PIM 할당.
- **PIMmalloc (2026, Rhu 그룹)** — PIM 전용 메모리 할당기. PIM 프로그래밍 스택 완성 쪽.
- **PathfindingPIM (2024, Rhu)** — 벤더 중립 설계공간 분석. 어떤 워크로드에 어떤 PIM 구조가 맞는지 체계화.
- **소프트웨어 스택 부재** — 가장 큰 장벽. UPMEM의 DPU-C, Samsung PIM API, SK Hynix AiM SDK가 각기 달라 이식이 어렵다. 표준 프로그래밍 모델이 없음.

## 계보 · 논문 연결

읽기 순서 — 입문 → 구조 이해 → 실측 → 최신

| 순서 | 논문 | 의미 |
|---|---|---|
| 1 | Patterson 1997 IRAM | PIM 원초 아이디어: 왜 필요한가 |
| 2 | **Mutlu Modern Primer on PIM** (2022) | 전체 조감 서베이, 입문 최적 |
| 3 | Seshadri+ 2017 Ambit | PuM 구체 구현 |
| 4 | Devaux+ 2019 UPMEM | 첫 상용 PnM, 실측 결과 |
| 5 | Samsung HC33 AquaBolt-XL (2021) | HBM-PIM 실물 |
| 6 | Rhu+ 2024 PathfindingPIM | 설계공간 체계화, 현재 기준점 |
| 7 | TokenStack / PIMphony (2026) | LLM 서빙 최신 |

`_Papers/maps/04_Memory.md` — 계보 4(PIM 분기) 참조.

## 1차 자료 (로컬 + 웹)

### 로컬 PDF
- `_Papers/pdfs/1997_Patterson_Case_Intelligent_RAM.pdf`
- `_Papers/pdfs/2015_Ahn_PIM-enabled_instructions.pdf`
- `_Papers/pdfs/2017_Seshadri_Ambit.pdf`
- `_Papers/pdfs/2019_Devaux_True_Processing_Memory.pdf`
- `_Papers/pdfs/2023_Hyun_Pathfinding_Future_PIM.pdf`
- `_Papers/pdfs/2025_Lee_PIM-malloc.pdf`
- `_Papers/pdfs/2026_Li_TokenStack.pdf`
- `_Papers/pdfs/2024_Kwon_PIMphony.pdf`
- `_Papers/pdfs/2025_Duan_HPIM.pdf`
- `_ChipStandards/_whitepapers/Memory_DRAM/Mutlu_Modern-Primer-on-PIM.pdf`
- `_ChipStandards/_whitepapers/Memory_DRAM/Mutlu_Memory-Centric-Computing_2025.pdf`

### HotChips 슬라이드
- `_Papers/pdfs/2021_Kim_Aquabolt-XL_Samsung_HBM2-PIM.pdf`
- `_Papers/pdfs/2022_Kwon_System_Architecture_Software.pdf`
- `_Papers/pdfs/2023_Kwon_Memory-Centric_Computing_SK.pdf`

### 스터디 가이드
- `_Papers/study_guides/Memory/Memory_2019_Devaux_UPMEM_LineByLine_Claude.md`
- `_Papers/study_guides/Memory/Memory_2024_Rhu_PathfindingPIM_StudyGuide_Claude.md`

### 강의
- `_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PIM_PnS_Fall2024/` — Mutlu ETH PIM 전용 강의 슬라이드 전집

### 웹
- https://people.inf.ethz.ch/omutlu/ — Mutlu 연구실(PIM 주요 출처)
- https://upmem.com — UPMEM 공식(DPU 스펙·데이터시트)
