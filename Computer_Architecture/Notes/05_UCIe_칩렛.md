---
id: 05_UCIe_칩렛
title: UCIe — Universal Chiplet Interconnect Express
type: concept
domain: [interconnect]
status: draft
---

# UCIe — Universal Chiplet Interconnect Express
> 패키지 안에서 다이(die)끼리 연결하는 개방형 다이-투-다이(D2D) 인터커넥트 표준. "패키지 안의 PCIe"를 지향한다.

## 무엇인가

UCIe는 2022년 인텔·AMD·TSMC·삼성 등이 결성한 컨소시엄이 만든 칩렛 간 연결 표준. 패키지 위에서 서로 다른 회사·다른 공정의 다이를 레고처럼 조립할 수 있게 하는 것이 목표.

- **3층 구조** — 물리층(전기 신호·범프 배치) / 다이-투-다이 어댑터(링크 관리·CRC 재전송) / 프로토콜층(PCIe·CXL·스트리밍·직결 raw 모드).
- **패키징 갈래** — UCIe-S(표준 패키지, 유기 기판), UCIe-A(어드밴스드 패키지, 실리콘 인터포저·브리지), 2.0부터 UCIe-3D(하이브리드 본딩 3D 적층).

**칩렛이 필요한 근본 이유는 두 가지.**

- **레티클 한계** — 리소그래피 노광 장비가 한 번에 찍을 수 있는 다이 면적은 약 858 mm²(26 mm × 33 mm)가 상한. 이보다 큰 칩은 물리적으로 단일 다이로 만들 수 없다. High-NA EUV로 가면 이 한계가 절반 수준으로 더 줄어든다.
- **수율과 비용** — 다이가 클수록 결함 확률이 기하급수로 상승. 큰 모놀리식 다이 하나보다 작은 다이 여러 개가 같은 트랜지스터 수를 훨씬 싸게 공급한다.
- **이종 집적** — 아날로그·I/O는 최선단 공정의 이득이 적으므로 다이별로 공정을 다르게 쓰는 방식(예: 연산은 5nm, I/O는 6nm)이 비용을 추가로 낮춘다.

**기존 D2D 연결은 전부 사내 전용 규격이었다.**

- **전용 규격들** — AMD Infinity Fabric, NVIDIA NV-HBI, Apple UltraFusion, Intel의 AIB(이후 CHIPS Alliance로 오픈소스화), TSMC LIPINCON, OCP ODSA 진영의 BoW(Bunch of Wires) 등.
- **UCIe의 시도** — 이 파편화를 하나의 개방 표준으로 수렴시켜 "칩렛 마켓플레이스"(서드파티 칩렛을 사서 조립)를 가능하게 하려는 것.
- **BoW** — UCIe보다 단순·저비용 지향의 개방 표준으로 여전히 병존하는 보완재.

<figure>
<svg viewBox="0 0 800 260" role="img" aria-label="모놀리식 대 칩렛 구조 대비">
<text x="24" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">모놀리식 — 단일 거대 다이</text>
<rect x="24" y="34" width="336" height="146" rx="6" fill="none" stroke="var(--sub)" stroke-dasharray="5 4"/>
<text x="192" y="52" text-anchor="middle" font-size="10" fill="var(--sub)">레티클 한계 약 858 mm² (26 × 33 mm) = 단일 다이 상한</text>
<rect x="44" y="64" width="296" height="90" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="192" y="96" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">거대 단일 다이</text>
<text x="192" y="116" text-anchor="middle" font-size="10" fill="var(--sub)">면적↑ → 결함 확률 기하급수 → 수율↓</text>
<text x="192" y="136" text-anchor="middle" font-size="10" fill="var(--sub)">✕ 결함 하나 = 다이 전체 폐기</text>
<text x="390" y="112" text-anchor="middle" font-size="12" font-weight="700" fill="var(--sub)">vs</text>
<text x="420" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">칩렛 — 패키지 안 다이 분할 (MI300X 예)</text>
<rect x="420" y="34" width="364" height="146" rx="6" fill="none" stroke="var(--line-2)"/>
<text x="430" y="50" font-size="10" fill="var(--sub)">패키지</text>
<rect x="432" y="76" width="56" height="64" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="460" y="102" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">HBM</text>
<text x="460" y="118" text-anchor="middle" font-size="10" fill="var(--sub)">×4</text>
<rect x="712" y="76" width="56" height="64" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="740" y="102" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">HBM</text>
<text x="740" y="118" text-anchor="middle" font-size="10" fill="var(--sub)">×4</text>
<rect x="512" y="62" width="180" height="36" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="602" y="78" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">XCD ×8 (연산)</text>
<text x="602" y="92" text-anchor="middle" font-size="10" fill="var(--sub)">5nm</text>
<rect x="512" y="112" width="180" height="36" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="602" y="128" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">IOD ×4 (I/O)</text>
<text x="602" y="142" text-anchor="middle" font-size="10" fill="var(--sub)">6nm</text>
<path d="M552 98 V112" fill="none" stroke="var(--sub)"/>
<path d="M652 98 V112" fill="none" stroke="var(--sub)"/>
<path d="M488 126 H512" fill="none" stroke="var(--sub)"/>
<path d="M692 126 H712" fill="none" stroke="var(--sub)"/>
<text x="602" y="168" text-anchor="middle" font-size="10" fill="var(--sub)">다이 사이 연결 = D2D 링크 — UCIe가 표준화하는 자리</text>
<rect x="16" y="196" width="768" height="52" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="217" text-anchor="middle" font-size="11" fill="var(--fg)">작은 다이 여러 개 = 같은 트랜지스터 수를 더 싸게(수율↑) + 다이별 공정 혼합(연산 5nm · I/O 6nm)</text>
<text x="400" y="236" text-anchor="middle" font-size="11" fill="var(--fg)">MI300X = 8 XCD + 4 IOD, 3D 적층 — 실물 D2D는 아직 전용 링크, UCIe = 이 자리의 개방 표준</text>
</svg>
<figcaption class="figcap">그림 — 모놀리식(레티클·수율 한계) vs 칩렛(다이 분할 + D2D 링크). MI300X = 8 XCD + 4 IOD</figcaption>
</figure>

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="UCIe 3층 프로토콜 스택">
<defs><marker id="wu2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="51" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">프로토콜층</text>
<rect x="130" y="28" width="200" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="230" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">PCIe</text>
<rect x="340" y="28" width="200" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="440" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CXL</text>
<rect x="550" y="28" width="220" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="660" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스트리밍 · raw 직결</text>
<path d="M230 68 V88" fill="none" stroke="var(--sub)" marker-end="url(#wu2)"/>
<path d="M440 68 V88" fill="none" stroke="var(--sub)" marker-end="url(#wu2)"/>
<path d="M660 68 V88" fill="none" stroke="var(--sub)" marker-end="url(#wu2)"/>
<rect x="130" y="92" width="640" height="40" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="450" y="109" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">다이-투-다이 (D2D) 어댑터</text>
<text x="450" y="124" text-anchor="middle" font-size="10" fill="var(--sub)">링크 관리 · CRC 재전송</text>
<path d="M450 132 V152" fill="none" stroke="var(--sub)" marker-end="url(#wu2)"/>
<rect x="130" y="156" width="640" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="450" y="173" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">물리층 (PHY)</text>
<text x="450" y="188" text-anchor="middle" font-size="10" fill="var(--sub)">전기 신호 · 범프 배치</text>
<path d="M285 196 V216" fill="none" stroke="var(--sub)" marker-end="url(#wu2)"/>
<path d="M615 196 V216" fill="none" stroke="var(--sub)" marker-end="url(#wu2)"/>
<rect x="130" y="220" width="310" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="285" y="238" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">UCIe-S — 표준 패키지</text>
<text x="285" y="253" text-anchor="middle" font-size="10" fill="var(--sub)">유기 기판</text>
<rect x="460" y="220" width="310" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="615" y="238" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">UCIe-A — 어드밴스드 패키지</text>
<text x="615" y="253" text-anchor="middle" font-size="10" fill="var(--sub)">실리콘 인터포저 · 브리지</text>
<rect x="130" y="272" width="640" height="26" rx="6" fill="var(--accent-soft)"/>
<text x="450" y="289" text-anchor="middle" font-size="11" fill="var(--fg)">2.0부터 셋째 갈래 UCIe-3D(하이브리드 본딩 3D 적층) 추가 · 3.0 = 레인당 48/64 GT/s</text>
</svg>
<figcaption class="figcap">그림 — UCIe 3층 스택: 프로토콜(PCIe·CXL·스트리밍) – D2D 어댑터 – PHY, 패키징 두 갈래(UCIe-S/A)</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점

- **메모리 월의 패키지 쪽 해법**: 오프칩 DRAM 접근이 병목·전력 지배 요인이라면, 해법은 데이터를 연산에 가깝게 두는 것이다. 칩렛은 HBM을 로직 옆에 붙이는 2.5D를 넘어, 메모리·연산·I/O를 패키지 안에서 재배치할 자유를 준다. D2D 링크는 오프칩 SerDes 대비 pJ/bit가 한 자릿수 이상 낮아, 패키지 내 데이터 이동은 "거의 온칩" 비용이 된다.
- **LLM 추론 관점**: 추론은 메모리 대역폭·용량이 성능을 결정한다. MI300X가 8개 연산 다이(XCD)에 HBM 8스택을 붙여 192 GB를 만든 것처럼, 칩렛은 연산:메모리 비율을 제품별로 조립해 바꿀 수 있게 한다. prefill/decode 이질성에 맞춘 칩 분화(예: Rubin CPX 같은 prefill 전용칩)도 칩렛 조립 경제 위에서 성립한다.
- **가속기 설계자 관점**: 학부생이 배우던 "칩 = 단일 다이" 가정이 깨졌다. 이제 설계 공간에 "무엇을 어느 다이에 두고, 다이 간 대역폭·지연·전력 예산을 어떻게 배분하나"라는 새 축이 생겼고, UCIe는 그 축의 인터페이스 계약이다. NoC(온칩) ↔ UCIe(패키지 내) ↔ 스케일업 패브릭(패키지 밖)으로 이어지는 인터커넥트 계층의 가운데 층.

## 세대·버전

| 버전 | 발표 | 핵심 내용 |
|---|---|---|
| UCIe 1.0 | 2022-03 | 최초 표준. 레인당 16–32 GT/s, UCIe-S(표준 패키지)·UCIe-A(어드밴스드 패키지) 정의 |
| UCIe 1.1 | 2023-08 | 1.0 완전 호환. 차량용 등 신뢰성 메커니즘 확장, 컴플라이언스 정비 |
| UCIe 2.0 | 2024-08 | UCIe-3D 추가(하이브리드 본딩, 범프 피치 10–25 µm에서 1 µm 이하까지), 관리성(manageability)·DFx 시스템 아키텍처 |
| UCIe 3.0 | 2025-08 | 레인당 48/64 GT/s로 대역폭 2배, 런타임 재보정(전력 효율), 사이드밴드 도달거리 확장, 조기 펌웨어 다운로드. 1.0/2.0 하위 호환 |

## 현재 전선 (2026)

- **속도 경쟁**: 3.0의 64 GT/s는 AI 패키지의 대역폭 밀도 요구(GB/s/mm)를 정면으로 겨냥 — 관건은 이 속도의 IP·실리콘 검증과 상호운용 실증이 언제 나오느냐.
- **전용 vs 개방**: 실제 대량 양산 칩렛(MI300 Infinity Fabric, Blackwell NV-HBI 10 TB/s, Apple UltraFusion)은 아직 전부 전용 링크. UCIe는 인텔(Ponte Vecchio 이후 세대·EMIB/Foveros 제품군)과 다수 스타트업·IP 벤더 중심으로 채택 확산 중이며, "서드파티 칩렛 마켓플레이스"가 실물로 성립하는지가 시금석.
- **3D로의 이동**: UCIe-3D(2.0)와 하이브리드 본딩 — 2.5D 인터포저를 넘어 로직-온-로직 적층(MI300의 XCD-on-IOD가 선례)이 표준 트랙에 들어옴. PIM·근메모리 연산과 직결되는 방향.
- **실물 사례 축적**: AMD MI300X = 8 XCD(5nm) + 4 IOD(6nm), SoIC 3D 적층 + CoWoS(이른바 3.5D), 트랜지스터 약 1,530억. NVIDIA Blackwell B200 = 레티클 한계 다이 2개를 NV-HBI 10 TB/s로 결합해 단일 GPU로 노출, 약 2,080억 트랜지스터. 칩렛 없이는 존재할 수 없는 규모.
- **표준 짝 구도**: 패키지 안 UCIe ↔ 패키지 밖 CXL(캐시 일관 메모리 확장) — 개방 표준 안팎 짝으로 함께 움직인다.

## 계보·논문 연결

- `_Papers/maps/05_Interconnect.md` **계보 1(온칩 NoC ↔ 칩렛·오프칩 축)의 핵심 노드** — 읽기 순서상 UCIe(2022)는 NVSwitch(HC'18)·Li 실측(2019) 다음, CXL 4.0 백서(2026) 앞. 같은 지도의 광 축(Intel OCI 광 I/O 칩렛 HC'24, Celestial AI HC'25)은 D2D의 매체 교체 후속편.
- `_Papers/maps/01_CPU.md` 상용 CPU 릴레이 — AMD Zen2(2019)가 칩렛 CPU의 상용 원점. UCIe는 그 방식을 표준으로 일반화한 것.
- `_Papers/maps/02_GPU.md` — AMD MI200(HC34, 2022)이 칩렛 GPU의 대안 경로 곁가지로 등록되어 있음. MI300은 그 직계.
- `_Papers/maps/03_NPU.md` — 도메인 큐의 CIMERA(CIM+인터커넥트, 7/20 주)처럼 연산-이동 축 논문들이 칩렛 인터커넥트를 전제 조건으로 삼는다.

## 1차 자료

- UCIe 컨소시엄 스펙: https://www.uciexpress.org/specifications (다운로드에 양식 제출 필요 — `_ChipStandards\✗ 미수집 받을목록 (실브라우저).md` 참고, 로컬 스펙 PDF는 아직 미수집)
- UCIe 3.0 발표(2025-08-05): https://www.businesswire.com/news/home/20250805909613/en/
- UCIe 2.0 발표(2024-08): https://www.businesswire.com/news/home/20240806155624/en/
- UCIe 1.1 발표(2023-08-08): https://www.businesswire.com/news/home/20230808798613/en/

### 로컬 수집본 — 칩렛 실물 문서
경로는 이 문서(`Notes/Wiki/`) 기준 상대경로. AMD MI300/MI350 계열이 칩렛(XCD+IOD, 3.5D 적층)의 대표 실물이다.
- `../../_ChipStandards/_whitepapers/GPU/AMD_CDNA3_MI300_ISA.pdf` — MI300(8 XCD + 4 IOD) 세대 ISA 문서 — §현재 전선의 실물 사례 원전.
- `../../_ChipStandards/_whitepapers/GPU/AMD_MI350X_GPU.pdf` — MI350X GPU 문서 (CDNA4 칩렛 구성 실물).
- `../../_ChipStandards/_whitepapers/GPU/AMD_MI350X_platform.pdf` — MI350X 플랫폼 문서 (패키지·시스템 레벨 구성).
- `../../_ChipStandards/_whitepapers/GPU/AMD_CDNA4_whitepaper.pdf` — CDNA4 아키텍처 화이트페이퍼.
- 수집 인덱스: `../../_ChipStandards/AMD.md` · `../../_ChipStandards/Intel.md`
