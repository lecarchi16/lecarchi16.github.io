---
id: 05_PCIe
title: PCIe — Peripheral Component Interconnect Express
type: concept
domain: [interconnect]
status: draft
---

# PCIe — Peripheral Component Interconnect Express
> CPU와 주변장치(GPU·NIC·NVMe SSD)를 잇는 업계 표준 직렬 점대점 인터커넥트. PCI-SIG가 관리하며 대략 3년 주기로 전송률을 2배씩 올려 왔고, CXL·UCIe 등 후속 표준의 물리 계층 토대다.

## 무엇인가
- **PCI의 한계** — 1990년대 PCI는 병렬 공유 버스. 여러 장치가 한 버스를 나눠 써 중재(arbitration) 오버헤드가 크고, 병렬 신호선 수십 가닥의 클럭 스큐 때문에 주파수를 올리기 어려웠다.
- **PCIe의 전환(2003)** — 이를 **직렬 점대점 링크**로 바꿨다. 공유 버스 대신 장치마다 전용 링크를 주고, 속도가 부족하면 링크를 병렬로 묶는다.
- **레인(lane)** — 묶음의 단위. 레인 하나 = 송신(TX) 차동쌍 + 수신(RX) 차동쌍, 즉 4개 신호선으로 전이중(full-duplex) 통신. 링크는 x1, x4, x8, x16처럼 레인 수로 확장 — NVMe SSD는 보통 x4, GPU는 x16.
- **프로토콜·토폴로지** — 트랜잭션 계층(TLP 패킷) / 데이터링크 계층(ACK·재전송·CRC) / 물리 계층의 3층 구조, 루트 컴플렉스(CPU 쪽)–스위치–엔드포인트의 트리 토폴로지.
- **세대 2배 규칙** — 세대마다 레인당 전송률(GT/s)이 2배.
- **6.0의 큰 전환** — 신호가 NRZ(2준위)에서 **PAM4(4준위)**로 바뀌어 같은 주파수에서 2비트를 실어 나르고, 그 대가로 오류율이 올라가 **FEC(전방 오류 정정)**와 고정 크기 **FLIT(flow control unit) 단위 전송**이 도입됐다. 이 FLIT 모드가 이후 CXL 3.x/4.0의 기반이 된다.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="PCIe 레인·링크와 루트 컴플렉스–스위치–엔드포인트 트리 구조">
<defs><marker id="wp1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="14" width="768" height="34" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="35" text-anchor="middle" font-size="11" fill="var(--fg)">레인 1개 = TX 차동쌍 + RX 차동쌍(신호선 4개, 전이중) — 링크는 레인을 x1·x4·x16으로 묶어 대역폭을 키운다</text>
<rect x="16" y="140" width="170" height="64" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="101" y="168" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">루트 컴플렉스</text>
<text x="101" y="185" text-anchor="middle" font-size="10" fill="var(--sub)">CPU 쪽 · 트리의 뿌리</text>
<path d="M186 150 L596 84" fill="none" stroke="var(--sub)"/>
<path d="M186 156 L596 90" fill="none" stroke="var(--sub)" marker-end="url(#wp1)"/>
<path d="M186 162 L596 96" fill="none" stroke="var(--sub)"/>
<text x="330" y="108" text-anchor="middle" font-size="10" fill="var(--sub)">x16 — 레인 16개</text>
<rect x="600" y="66" width="184" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="692" y="86" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU</text>
<text x="692" y="101" text-anchor="middle" font-size="10" fill="var(--sub)">엔드포인트 · x16</text>
<path d="M186 168 H596" fill="none" stroke="var(--sub)" marker-end="url(#wp1)"/>
<path d="M186 176 H596" fill="none" stroke="var(--sub)"/>
<text x="390" y="160" text-anchor="middle" font-size="10" fill="var(--sub)">x4 — 레인 4개</text>
<rect x="600" y="148" width="184" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="692" y="168" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NVMe SSD</text>
<text x="692" y="183" text-anchor="middle" font-size="10" fill="var(--sub)">엔드포인트 · x4</text>
<path d="M186 196 L336 244" fill="none" stroke="var(--sub)" marker-end="url(#wp1)"/>
<text x="235" y="232" text-anchor="middle" font-size="10" fill="var(--sub)">x1</text>
<rect x="340" y="228" width="150" height="52" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="415" y="248" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스위치</text>
<text x="415" y="264" text-anchor="middle" font-size="10" fill="var(--sub)">팬아웃 — 트리 확장</text>
<path d="M490 246 L596 234" fill="none" stroke="var(--sub)" marker-end="url(#wp1)"/>
<path d="M490 258 L596 276" fill="none" stroke="var(--sub)" marker-end="url(#wp1)"/>
<rect x="600" y="214" width="184" height="38" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="692" y="232" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NIC</text>
<text x="692" y="246" text-anchor="middle" font-size="10" fill="var(--sub)">엔드포인트</text>
<rect x="600" y="258" width="184" height="38" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="692" y="276" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">기타 엔드포인트</text>
<text x="692" y="290" text-anchor="middle" font-size="10" fill="var(--sub)">스위치로 포트 확장</text>
</svg>
<figcaption class="figcap">그림 — 루트 컴플렉스(CPU)–스위치–엔드포인트 트리. 장치가 요구하는 대역폭에 맞춰 레인을 x1/x4/x16으로 묶는다</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **가속기 시스템의 기본 배관.** 호스트↔GPU 데이터 이동, NVMe 스토리지, NIC이 전부 PCIe 위에 있다. 가속기를 설계하든 분석하든 호스트 연결 대역폭의 기본값이 이것.
- **메모리 월의 경계선.** PCIe는 DMA 기반 I/O 프로토콜이라 CPU가 장치 메모리를 캐시일관 로드/스토어로 접근할 수 없다. 이 한계를 PCIe 물리 계층 위에 일관성 프로토콜을 얹어 푼 것이 CXL — 즉 PCIe 세대 전환 속도가 CXL 메모리 확장의 로드맵을 결정한다.
- **LLM 추론에서는 병목의 대명사.** GPU HBM(스택당 TB/s급) 대 PCIe x16(수백 GB/s)의 격차 때문에, KV 캐시 오프로드·모델 스와핑 등 호스트를 오가는 모든 경로가 PCIe에서 막힌다. NVLink 같은 전용 패브릭이 나온 이유이며, 멀티 GPU 실측 비교(Li+ 2019)가 이 격차를 정량화했다.
- **칩렛 시대의 출발점.** UCIe(다이간 표준)는 PCIe/CXL 프로토콜을 패키지 안 D2D 링크로 가져온 것 — 프로토콜 스택 재사용의 대표 사례.

## 세대·버전
x16 대역폭은 PCI-SIG 표기 관행(양방향 합산) 기준.

| 버전 | 연도 | 레인당 전송률 | x16 대역폭(양방향) | 핵심 변화 |
|---|---|---|---|---|
| 1.0 | 2003 | 2.5 GT/s | 8 GB/s | 병렬 PCI → 직렬 점대점, 8b/10b 인코딩 |
| 2.0 | 2007 | 5 GT/s | 16 GB/s | 속도 2배 |
| 3.0 | 2010 | 8 GT/s | 32 GB/s | 128b/130b 인코딩(오버헤드 20% → 약 1.5%) |
| 4.0 | 2017 | 16 GT/s | 64 GB/s | 7년 공백 끝 2배 — NVMe·GPU 수요가 견인 |
| 5.0 | 2019 | 32 GT/s | 128 GB/s | CXL 1.x의 물리 계층 기반 |
| 6.0 | 2022 | 64 GT/s | 256 GB/s | PAM4 신호·FLIT 단위 전송·FEC 도입 |
| 7.0 | 2025 | 128 GT/s | 512 GB/s | PAM4 유지, AI·800G 네트워킹 겨냥 |

- 후속: PCI-SIG는 2025-08에 **PCIe 8.0**(256 GT/s 목표) 개발 착수를 발표했다.

<figure>
<svg viewBox="0 0 800 280" role="img" aria-label="PCIe 세대별 x16 대역폭 성장 막대 비교">
<text x="136" y="32" text-anchor="end" font-size="10" fill="var(--sub)">1.0 · 2003</text>
<rect x="148" y="18" width="9" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="165" y="32" font-size="10" fill="var(--fg)">8 GB/s</text>
<text x="136" y="62" text-anchor="end" font-size="10" fill="var(--sub)">2.0 · 2007</text>
<rect x="148" y="48" width="18" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="174" y="62" font-size="10" fill="var(--fg)">16 GB/s</text>
<text x="136" y="92" text-anchor="end" font-size="10" fill="var(--sub)">3.0 · 2010</text>
<rect x="148" y="78" width="35" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="191" y="92" font-size="10" fill="var(--fg)">32 GB/s</text>
<text x="136" y="122" text-anchor="end" font-size="10" fill="var(--sub)">4.0 · 2017</text>
<rect x="148" y="108" width="70" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="226" y="122" font-size="10" fill="var(--fg)">64 GB/s</text>
<text x="280" y="122" font-size="10" fill="var(--sub)">← 7년 공백 뒤 2배</text>
<text x="136" y="152" text-anchor="end" font-size="10" fill="var(--sub)">5.0 · 2019</text>
<rect x="148" y="138" width="140" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="296" y="152" font-size="10" fill="var(--fg)">128 GB/s</text>
<text x="136" y="182" text-anchor="end" font-size="10" fill="var(--sub)">6.0 · 2022</text>
<rect x="148" y="168" width="280" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="436" y="182" font-size="10" fill="var(--fg)">256 GB/s</text>
<text x="500" y="182" font-size="10" fill="var(--sub)">← PAM4·FLIT 전환</text>
<text x="136" y="212" text-anchor="end" font-size="10" fill="var(--sub)">7.0 · 2025</text>
<rect x="148" y="198" width="560" height="20" rx="3" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="716" y="212" font-size="10" fill="var(--fg)">512 GB/s</text>
<rect x="16" y="236" width="768" height="32" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="256" text-anchor="middle" font-size="11" fill="var(--fg)">매 세대 레인당 전송률 2배 — 막대 길이는 x16 양방향 합산 대역폭에 비례</text>
</svg>
<figcaption class="figcap">그림 — 세대별 x16 대역폭 성장(양방향 합산, 위 표의 수치 그대로)</figcaption>
</figure>

## 현재 전선 (2026)
- **스펙–제품 격차.** 7.0 스펙은 완료됐지만 시장 주류는 아직 5.0, 6.0 제품이 진입 중. 스펙 3년 주기 대비 채택은 그보다 느리다.
- **구리의 한계와 광 전환.** 128 GT/s 이상에서 구리 배선의 도달거리(reach)가 짧아져 리타이머 비용이 급증 — PCIe 8.0 발표에서 광학 전송 검토가 공식화됐고, 광 I/O 칩렛(Intel OCI 등)이 대안으로 경쟁.
- **스케일업 패브릭과의 역할 분담.** GPU간 통신은 NVLink·UALink 등 전용 패브릭으로 이탈, PCIe는 범용 I/O·호스트 연결로 자리가 재정의되는 중.
- **CXL과의 동조화.** CXL 4.0이 PCIe 7.0 PHY(128 GT/s)를 채택 — PCIe 물리 계층 진화가 곧 캐시일관 메모리 확장의 진화 속도.
- **전력 문제.** 세대마다 pJ/bit가 개선돼도 총 대역폭 증가가 더 빨라 SerDes 전력·다이 비치프론트(beachfront) 배분이 설계 쟁점.

## 계보·논문 연결
- 관계 지도: `_Papers/maps/05_Interconnect.md` **계보 1 "칩렛·오프칩 축"**의 비교 기준선 — NVSwitch(HC'18) → Li+ 실측(2019) → UCIe(2022) → CXL 4.0(2026) 흐름 전체가 "PCIe만으로 부족한 지점"을 메우는 이야기다. 계보 2 "스케일업 패브릭"의 전기 스위치·광 축도 같은 문제의식.
- 도메인 큐 `_Papers/domains/05_Interconnect.md`:
  - Li+ 2019 (GPU Interconnect Eval) — PCIe vs NVLink vs NVSwitch 실측 비교. PCIe 병목의 정량 근거.
  - DasSharma 2022 (UCIe) — PCIe/CXL 프로토콜을 패키지 내 D2D로 재사용하는 표준, 표준 주도자 저.
  - 2026 CXL 4.0 백서 — PCIe 7.0 PHY 위의 캐시일관 확장.
- `_Papers/maps/04_Memory.md` 계보 3 "계층 축"의 CXL 티어링 논문들(HybridTier·HyMCache)은 전부 PCIe PHY 성능을 전제로 동작.

## 1차 자료
- PCI-SIG 공식: https://pcisig.com — 스펙 문서는 **회원 전용**(비회원 다운로드 불가).
- 로컬 수집본: 스펙 원문은 없음 — PCIe 스펙은 미수집 상태(회원 게이트 때문 — `../../_ChipStandards/README.md`·`../../_ChipStandards/✗ 미수집 받을목록 (실브라우저).md` 참고). 단 `../../_ChipStandards/_whitepapers/GPU/`의 화이트페이퍼들이 PCIe 세대별 실장 사례다(예: `NVIDIA_Kepler_GK110_whitepaper.pdf` = PCIe 3.0, `NVIDIA_Ampere_A100_whitepaper.pdf` = PCIe 4.0, `AMD_MI350X_GPU.pdf` = PCIe 5.0).
- PCIe 8.0 발표(2025-08): PCI-SIG 보도자료 (businesswire, "PCI-SIG Announces PCI Express 8.0 Specification to Reach 256.0 GT/s").
