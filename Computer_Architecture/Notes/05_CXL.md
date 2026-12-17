---
id: 05_CXL
title: CXL — Compute Express Link
type: concept
domain: [interconnect]
status: draft
---

# CXL — Compute Express Link
> PCIe 물리 계층 위에 캐시 일관성(coherency) 프로토콜을 얹어, CPU가 장치 메모리를 로드/스토어로 직접 쓰게 하는 개방 표준. 메모리 확장·풀링·공유가 목표이며 CXL 컨소시엄이 관리한다.

## 무엇인가
서버 메모리가 안은 구조적 낭비 + 가속기의 복사 비용을 하나의 링크로 푸는 표준.

- **낭비 ① 용량 고정** — DIMM 슬롯 수·채널 수에 묶여 CPU당 장착 용량이 고정.
- **낭비 ② stranded memory** — 서버마다 메모리를 넉넉히 사두면 안 쓰는 몫이 놀게 된다.
- **가속기의 복사 비용** — 가속기는 자기 메모리를 갖지만 CPU와 캐시 일관성이 없어 데이터를 DMA로 복사해 와야 한다.
- **CXL의 답** — **PCIe PHY를 그대로 쓰되, 그 위에 세 개의 서브 프로토콜을 다중화**:
  - `CXL.io` — PCIe 호환 I/O·설정.
  - `CXL.cache` — 장치가 호스트 메모리를 캐싱.
  - `CXL.mem` — 호스트가 장치 메모리를 로드/스토어 접근.

조합에 따라 장치가 3타입으로 나뉜다.

| 타입 | 프로토콜 | 정체 | 예 |
|---|---|---|---|
| Type 1 | .io + .cache | 자체 메모리 없는 캐싱 장치 | 스마트 NIC |
| Type 2 | .io + .cache + .mem | 메모리 가진 가속기 (양방향 일관성) | GPU·FPGA 가속기 |
| Type 3 | .io + .mem | 메모리 확장 장치 | CXL 메모리 모듈(용량·대역 확장) |

실제 시장을 끌고 온 것은 Type 3다. 단계별로:

- **직결 확장(1.x)** — DRAM을 CXL 카드에 실어 꽂으면 NUMA 노드 하나가 늘어난 것처럼 보인다.
- **메모리 풀링(2.0+)** — 스위치를 거쳐 여러 호스트가 한 메모리 풀에서 동적으로 할당받는다.
- **메모리 공유·패브릭(3.0+)** — 여러 호스트가 같은 영역을 동시에 보는 **메모리 공유**와 멀티레벨 스위칭 기반 **패브릭**으로 확장.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="CXL 3프로토콜 스택과 타입별 조합 매핑">
<rect x="16" y="24" width="240" height="46" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="136" y="44" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Type 1 — 캐싱 장치</text>
<text x="136" y="60" text-anchor="middle" font-size="10" fill="var(--sub)">스마트 NIC (자체 메모리 없음)</text>
<rect x="280" y="24" width="240" height="46" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="44" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Type 2 — 가속기</text>
<text x="400" y="60" text-anchor="middle" font-size="10" fill="var(--sub)">GPU·FPGA (양방향 일관성)</text>
<rect x="544" y="24" width="240" height="46" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="664" y="44" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Type 3 — 메모리 확장</text>
<text x="664" y="60" text-anchor="middle" font-size="10" fill="var(--sub)">CXL 메모리 모듈 — 시장 주류</text>
<path d="M136 70 V128" fill="none" stroke="var(--line-2)"/>
<path d="M400 70 V92" fill="none" stroke="var(--line-2)"/>
<path d="M664 70 V92" fill="none" stroke="var(--line-2)"/>
<rect x="300" y="92" width="200" height="30" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="111" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">CXL.mem</text>
<rect x="564" y="92" width="200" height="30" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="664" y="111" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">CXL.mem</text>
<rect x="36" y="128" width="200" height="30" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="136" y="147" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">CXL.cache</text>
<rect x="300" y="128" width="200" height="30" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="147" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">CXL.cache</text>
<rect x="36" y="164" width="200" height="30" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="136" y="183" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">CXL.io</text>
<rect x="300" y="164" width="200" height="30" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="183" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">CXL.io</text>
<rect x="564" y="164" width="200" height="30" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="664" y="183" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">CXL.io</text>
<rect x="16" y="210" width="768" height="44" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="400" y="230" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">PCIe PHY — 물리 계층을 그대로 공유</text>
<text x="400" y="246" text-anchor="middle" font-size="10" fill="var(--sub)">5.0(32 GT/s) → 6.0(64 GT/s) → 7.0(128 GT/s) 위에 세 프로토콜을 다중화</text>
<rect x="16" y="264" width="768" height="32" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="284" text-anchor="middle" font-size="11" fill="var(--fg)">.io = PCIe 호환 I/O·설정 · .cache = 장치가 호스트 메모리 캐싱 · .mem = 호스트가 장치 메모리 로드/스토어</text>
</svg>
<figcaption class="figcap">그림 — PCIe PHY 하나 위에 세 서브 프로토콜을 다중화. 타입별 열에서 빈 자리가 그 타입에 없는 프로토콜</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **메모리 월의 "용량·비용" 측 대응.** HBM이 대역폭 문제의 답이라면, CXL은 용량·총소유비용 문제의 답이다. DRAM 계층(HBM–DDR–CXL–SSD)에서 CXL은 "DDR보다 느리지만(수백 ns) 크고 유연한" 새 티어를 만든다.
- **LLM 추론과의 접점 = KV 캐시.** 자기회귀 디코딩은 대역폭 바운드지만 KV 캐시·긴 컨텍스트는 용량 바운드 — HBM에서 밀려난 KV 캐시를 CXL 티어로 내리는 연구(HyMCache, HybridTier 등)가 vault 레이더의 "계층 축" 그 자체다.
- **가속기 관점(Type 2).** 가속기가 호스트 메모리를 캐시하고 호스트가 가속기 메모리를 로드/스토어하면 복사 없는 협력 실행이 가능 — 다만 현재 상용 생태계는 Type 3에 쏠려 있어, Type 2는 아직 연구·초기 단계.
- **분리(disaggregation)의 표준 관문.** 랙 단위 메모리 분리는 과거 RDMA 기반 연구 주제였는데, CXL이 이를 하드웨어 일관성 위에서 표준화했다. Pond(Azure)·TPP(Meta) 같은 하이퍼스케일러 실전 배치가 그 증거.

## 세대·버전
| 버전 | 연도 | PHY / 속도 | 핵심 변화 |
|---|---|---|---|
| 1.0 / 1.1 | 2019 | PCIe 5.0, 32 GT/s | 3 프로토콜·3 타입 정의, 호스트–장치 직결 확장만 |
| 2.0 | 2020 | PCIe 5.0, 32 GT/s | 단일 레벨 스위칭, **메모리 풀링**(MLD), 핫플러그, 링크 암호화 |
| 3.0 | 2022 | PCIe 6.0, 64 GT/s | PAM4·256B FLIT, 멀티레벨 스위칭·**패브릭**, **메모리 공유**, P2P |
| 3.1 | 2023 | 64 GT/s | 패브릭 확장(GFAM 등), TSP(기밀 컴퓨팅용 보안 프로토콜) |
| 3.2 | 2024 | 64 GT/s | Type 3 장치 모니터링·관리 최적화, OS 연계·보안 확장 |
| 4.0 | 2025 | PCIe 7.0, **128 GT/s** | 속도 2배(256B FLIT 유지), 번들 포트, RAS 확장 |

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="CXL 직결 확장과 메모리 풀링 구조 대비">
<defs><marker id="wc2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="26" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">직결 확장 — CXL 1.x</text>
<rect x="60" y="40" width="240" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="180" y="59" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">호스트</text>
<text x="180" y="74" text-anchor="middle" font-size="10" fill="var(--sub)">서버 1대</text>
<path d="M180 84 V116" fill="none" stroke="var(--sub)" marker-end="url(#wc2)"/>
<rect x="60" y="120" width="240" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="180" y="140" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CXL 메모리 모듈 (Type 3)</text>
<text x="180" y="156" text-anchor="middle" font-size="10" fill="var(--sub)">NUMA 노드 하나처럼 보임</text>
<rect x="16" y="196" width="368" height="40" rx="6" fill="var(--accent-soft)"/>
<text x="200" y="220" text-anchor="middle" font-size="11" fill="var(--fg)">메모리가 호스트에 묶임 — 안 쓰는 몫은 갇힘(stranded)</text>
<path d="M400 20 V280" fill="none" stroke="var(--line-2)" stroke-dasharray="4 3"/>
<text x="424" y="26" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">메모리 풀링 — CXL 2.0+</text>
<rect x="424" y="40" width="104" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="476" y="64" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">호스트 A</text>
<rect x="540" y="40" width="104" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="592" y="64" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">호스트 B</text>
<rect x="656" y="40" width="104" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="708" y="64" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">호스트 C</text>
<path d="M476 80 L556 128" fill="none" stroke="var(--sub)" marker-end="url(#wc2)"/>
<path d="M592 80 V128" fill="none" stroke="var(--sub)" marker-end="url(#wc2)"/>
<path d="M708 80 L628 128" fill="none" stroke="var(--sub)" marker-end="url(#wc2)"/>
<rect x="472" y="132" width="240" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="592" y="151" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CXL 스위치</text>
<text x="592" y="167" text-anchor="middle" font-size="10" fill="var(--sub)">여러 호스트를 한 풀에 연결</text>
<path d="M592 176 V204" fill="none" stroke="var(--sub)" marker-end="url(#wc2)"/>
<rect x="424" y="208" width="336" height="56" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="592" y="230" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">메모리 풀</text>
<text x="592" y="247" text-anchor="middle" font-size="10" fill="var(--sub)">호스트별 필요량을 동적으로 할당·회수</text>
<text x="592" y="284" text-anchor="middle" font-size="10" fill="var(--sub)">남는 메모리를 서버 사이에서 재활용 — stranded 해소</text>
</svg>
<figcaption class="figcap">그림 — 직결 확장(1.x, 한 호스트 전용) 대 스위치 경유 메모리 풀링(2.0+, 여러 호스트가 동적 할당)</figcaption>
</figure>

## 현재 전선 (2026)
- **"CXL is dead in the AI era" 논쟁 — 사망론.** SemiAnalysis의 2023년 동명 기사가 대표. 실제로 몇몇 업체가 CXL 프로젝트를 접었다. 논거:
  - GPU 다이 가장자리(beachfront)와 SerDes는 유한한데, 같은 면적이면 NVLink·HBM에 쓰는 쪽이 AI에 이득.
  - PCIe 기반 대역폭은 HBM 대비 한 자릿수 이상 낮음.
  - 풀링 경유 지연(수백 ns)은 학습 워크로드에 부적합.
- **반론 — 2025–2026 부활론.** 정리하면 **학습 패브릭으로는 죽었고, 추론·범용 서버의 메모리 계층으로는 살아났다**는 게 현재 균형점. 논거:
  - LLM 추론의 KV 캐시·컨텍스트 폭증이 "용량 바운드" 사용처를 만들었다.
  - DRAM 가격 급등·공급 부족으로 하이퍼스케일러(Google·NVIDIA 검토 보도)가 CXL 재평가.
  - Meta는 폐기 예정 서버의 구형 DRAM을 CXL로 재활용해 프로덕션 투입.
  - CXL 4.0이 128 GT/s로 대역폭 반론에 응수.
- **스케일업 패브릭과의 경계선.** GPU간 일관성 패브릭은 NVLink(사유)·UALink(2025-04, 1024 가속기 목표)가 가져가고, CXL은 호스트–메모리 축으로 역할이 좁혀지는 중 — "패브릭 야심(3.x)"이 실제로 팔리는가가 관건.
- **소프트웨어 티어링 성숙도.** 실측 연구들(DemystifyCXL, 3사 장치 비교)이 보여준 지연 편차를 OS·런타임이 얼마나 흡수하는가 — 핫페이지 추적(NeoMem)·투명 배치(TPP) 계열이 격전지.
- **한국 맥락.** 삼성·SK하이닉스가 CXL 메모리 모듈(CMM 등)을 차기 사업으로 밀고 있어, HBM 다음 카드로서의 성패가 국내 메모리 산업 이슈.

## 계보·논문 연결
- 관계 지도: `_Papers/maps/05_Interconnect.md` 계보 2 **"표준 축"** — UCIe(패키지 안 D2D)와 CXL(패키지 밖 캐시일관)이 개방 표준 짝. 계보 1 칩렛·오프칩 축의 종점이 CXL 4.0 백서(2026). 그리고 `_Papers/maps/04_Memory.md` 계보 3 **"계층 축(캐시·CXL로)"**이 CXL의 LLM 응용 전선: HyMCache(CXL 하이브리드 KV)·HybridTier(CXL 티어링, ASPLOS'26).
- 도메인 큐 `_Papers/domains/04_Memory.md`:
  - Gouk+ 2022 (DirectCXL, KAIST) — CXL 메모리 분리 첫 실구현. 정독 가이드 보유: `_Papers/study_guides/Memory/Memory_2022_Gouk_DirectCXL_StudyGuide_Claude.md`
  - Li+ 2023 (Pond) — Azure의 CXL 풀링 시스템, 하이퍼스케일러 실전 근거.
  - Maruf+ 2023 (TPP) — Meta의 계층메모리 투명 페이지 배치.
  - Sun+ 2023 (DemystifyCXL)·2024 (3사 장치 비교) — 상용 장치 실측, 이상과 현실의 간극.
- 도메인 큐 `_Papers/domains/05_Interconnect.md`: 2026 CXL 4.0 백서(수집됨).

## 1차 자료
- CXL 컨소시엄 공식: https://computeexpresslink.org — 스펙은 **양식 제출 후 무료 다운로드**(회원 아니어도 됨).
- 로컬 수집본: 스펙 원문은 미수집(`_ChipStandards/_whitepapers/` 확인 — CXL은 양식 게이트) — `../../_ChipStandards/✗ 미수집 받을목록 (실브라우저).md`·`../../_ChipStandards/README.md` 참조. 단 CXL 4.0 **백서**는 논문 큐에 수집됨: `_Papers/pdfs/2025_Benavides_Introducing_Compute_Express.pdf`
- 논쟁 원문: SemiAnalysis "CXL Is Dead In The AI Era" (2023) — https://newsletter.semianalysis.com/p/cxl-is-dead-in-the-ai-era
