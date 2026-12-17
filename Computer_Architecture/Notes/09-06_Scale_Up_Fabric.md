---
id: 09-06_Scale_Up_Fabric
title: 스케일업 패브릭 — Scale-up Fabric (NVLink · UALink · Ultra Ethernet)
type: concept
domain: [interconnect]
status: draft
---

# 스케일업 패브릭 — Scale-up Fabric (NVLink · UALink · Ultra Ethernet)
> 랙 하나 규모의 GPU 수십–수백 개를 "한 대의 거대 가속기"처럼 묶는 초고대역 인터커넥트. 스케일아웃(노드 간 네트워크)과 구분되는 별도 계층이다.

## 무엇인가

스케일업 패브릭은 가속기끼리 메모리 시맨틱(load/store, 원격 메모리 직접 접근)으로 붙는 패키지 밖·랙 안 연결층.

- **NVLink 원형** — PCIe의 대역폭·다중 GPU 확장 한계를 깨려고 2016년 P100에서 시작.
- **NVSwitch로 스위칭** — 링크를 점대점으로만 쓰던 것을 NVSwitch(HC'18, DGX-2)라는 크로스바 스위치로 묶으면서 "GPU N개 = 균일 대역폭의 단일 메모리 공간"이 됐다.
- **현행 정점 GB200 NVL72** — Blackwell GPU 72개 + Grace CPU 36개를 NVLink 5세대와 NVSwitch 트레이 9개로 완전 비차단(non-blocking) 연결, 랙 전체가 총 130 TB/s로 통신하는 단일 가속기처럼 동작.

**스케일업 vs 스케일아웃 구분이 이 주제의 뼈대.**

- **스케일업(NVLink, UALink)** — 랙 안 수십–수백 가속기를 낮은 지연·메모리 시맨틱으로 묶는 층.
- **스케일아웃(InfiniBand, Ethernet/RoCE, Ultra Ethernet)** — 랙 수백–수만 노드를 패킷 네트워크로 잇는 층.
- **배치 규칙** — 텐서 병렬처럼 통신이 촘촘한 병렬화는 스케일업 도메인 안에 가두고, 데이터 병렬·파이프라인 병렬은 스케일아웃으로 넘긴다.
- **핵심 문제** — 두 층은 대역폭이 대략 한 자릿수 차이 나므로, 병렬화 전략 = "어떤 통신을 어느 층에 배치하나"의 문제.

**NVLink 독점에 맞서는 개방 진영이 2024–2025년에 결집.**

- **UALink**(Ultra Accelerator Link) — AMD·인텔·구글·MS·메타·AWS·애플 등이 만든 스케일업 개방 표준. 2025년 4월 UALink 200G 1.0 스펙 공개 — 레인당 200G, 포드당 최대 1,024개 가속기, load/store 프로토콜, 유효 대역폭 약 93%.
- **Ultra Ethernet**(UEC 1.0, 2025년 6월) — 스케일아웃 쪽 대응물. AI/HPC용으로 전송층부터 재설계한 이더넷 스택.
- **미러링 구도** — 개방 진영의 "스케일업 = UALink, 스케일아웃 = Ultra Ethernet"이 NVIDIA의 "NVLink + InfiniBand/Spectrum-X" 쌍을 미러링.

<figure>
<svg viewBox="0 0 800 280" role="img" aria-label="GB200 NVL72 랙 구조">
<defs><marker id="wf1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="30" width="768" height="196" rx="6" fill="none" stroke="var(--sub)" stroke-dasharray="5 4"/>
<text x="28" y="50" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">GB200 NVL72 랙</text>
<rect x="40" y="62" width="72" height="36" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="76" y="84" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">GPU</text>
<rect x="124" y="62" width="72" height="36" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="160" y="84" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">GPU</text>
<rect x="208" y="62" width="72" height="36" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="244" y="84" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">GPU</text>
<rect x="292" y="62" width="72" height="36" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="328" y="84" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">GPU</text>
<rect x="376" y="62" width="72" height="36" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="412" y="84" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">GPU</text>
<text x="470" y="86" text-anchor="middle" font-size="12" font-weight="700" fill="var(--sub)">…</text>
<rect x="492" y="62" width="72" height="36" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="528" y="84" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">GPU</text>
<text x="584" y="78" font-size="11" font-weight="700" fill="var(--fg)">Blackwell GPU ×72</text>
<text x="584" y="93" font-size="10" fill="var(--sub)">+ Grace CPU ×36</text>
<path d="M76 98 V136" fill="none" stroke="var(--sub)" marker-end="url(#wf1)"/>
<path d="M160 98 V136" fill="none" stroke="var(--sub)" marker-end="url(#wf1)"/>
<path d="M244 98 V136" fill="none" stroke="var(--sub)" marker-end="url(#wf1)"/>
<path d="M328 98 V136" fill="none" stroke="var(--sub)" marker-end="url(#wf1)"/>
<path d="M412 98 V136" fill="none" stroke="var(--sub)" marker-end="url(#wf1)"/>
<path d="M528 98 V136" fill="none" stroke="var(--sub)" marker-end="url(#wf1)"/>
<text x="584" y="116" font-size="10" fill="var(--sub)">NVLink 5세대</text>
<text x="584" y="130" font-size="10" fill="var(--sub)">GPU당 1.8 TB/s (18 × 100 GB/s)</text>
<rect x="40" y="140" width="524" height="44" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="302" y="158" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NVSwitch 트레이 ×9 — 완전 비차단(non-blocking)</text>
<text x="302" y="173" text-anchor="middle" font-size="10" fill="var(--sub)">모든 GPU ↔ 모든 GPU 균일 대역폭 · 랙 총 130 TB/s</text>
<rect x="16" y="238" width="768" height="34" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="259" text-anchor="middle" font-size="11" fill="var(--fg)">72 GPU의 HBM = 단일 메모리 공간처럼 — 텐서 병렬·MoE all-to-all을 이 도메인 안에 가둔다</text>
</svg>
<figcaption class="figcap">그림 — NVL72: GPU 72개가 NVSwitch 트레이 9개로 완전 비차단 연결, 랙 전체 총 130 TB/s의 단일 가속기</figcaption>
</figure>

<figure>
<svg viewBox="0 0 800 280" role="img" aria-label="스케일업 대 스케일아웃 두 레인">
<text x="16" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">스케일업 — 랙 안</text>
<text x="424" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">스케일아웃 — 랙 밖</text>
<rect x="16" y="32" width="368" height="52" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="200" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">메모리 시맨틱 (load/store)</text>
<text x="200" y="70" text-anchor="middle" font-size="10" fill="var(--sub)">가속기 수십–수백 개 · 텐서 병렬·MoE all-to-all을 여기 가둠</text>
<rect x="416" y="32" width="368" height="52" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">패킷 네트워크</text>
<text x="600" y="70" text-anchor="middle" font-size="10" fill="var(--sub)">노드 수백–수만 개 · 데이터 병렬·파이프라인 병렬을 여기로</text>
<text x="16" y="106" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">NVIDIA 쌍 (독점)</text>
<rect x="16" y="112" width="368" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="200" y="130" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NVLink + NVSwitch</text>
<text x="200" y="145" text-anchor="middle" font-size="10" fill="var(--sub)">NVL72 = 72 GPU · 랙 총 130 TB/s</text>
<rect x="416" y="112" width="368" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="130" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">InfiniBand · Spectrum-X</text>
<text x="600" y="145" text-anchor="middle" font-size="10" fill="var(--sub)">NVIDIA의 스케일아웃 쌍</text>
<text x="16" y="176" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">개방 진영 쌍 (2024–25 결집)</text>
<rect x="16" y="182" width="368" height="44" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="200" y="200" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">UALink 200G 1.0 (2025-04)</text>
<text x="200" y="215" text-anchor="middle" font-size="10" fill="var(--sub)">레인당 200G · 최대 1,024 가속기/포드 · load/store</text>
<rect x="416" y="182" width="368" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="200" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Ultra Ethernet (UEC 1.0, 2025-06)</text>
<text x="600" y="215" text-anchor="middle" font-size="10" fill="var(--sub)">AI/HPC용 이더넷 풀스택 재설계</text>
<path d="M400 32 V150" fill="none" stroke="var(--sub)" stroke-dasharray="5 4"/>
<path d="M400 168 V226" fill="none" stroke="var(--sub)" stroke-dasharray="5 4"/>
<text x="400" y="164" text-anchor="middle" font-size="10" fill="var(--sub)">랙 경계 — 구리 약 1–2 m</text>
<rect x="16" y="238" width="768" height="34" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="259" text-anchor="middle" font-size="11" fill="var(--fg)">병렬화 전략 = 어떤 통신을 어느 층에 배치하나 — 두 층의 대역폭은 대략 한 자릿수 차이</text>
</svg>
<figcaption class="figcap">그림 — 랙 경계 기준 스케일업(메모리 시맨틱)·스케일아웃(패킷 네트워크) 두 레인과 진영별 표준 쌍의 미러링</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점

- **메모리 월의 랙 스케일 우회**: 단일 패키지의 HBM 용량·대역폭이 모델 크기를 못 따라가므로, 해법 하나가 "여러 GPU의 HBM을 패브릭으로 묶어 하나의 큰 메모리처럼" 쓰는 것이다. NVL72의 72 GPU × HBM이 사실상 단일 KV 캐시·가중치 풀로 동작하는 것 — 메모리 월을 칩이 아니라 패브릭으로 미는 방식.
- **LLM 추론 관점**: 추론 병렬화(텐서 병렬, expert 병렬, prefill/decode 분리)는 전부 스케일업 대역폭에 민감하다. MoE의 all-to-all, 텐서 병렬의 all-reduce가 NVLink 도메인 크기(8개 → 72개)에 따라 배치 가능한 모델·비용이 달라진다. "NVL72 = 단일 추론 머신"이라는 단위 자체가 서빙 시스템 설계의 새 기본 단위.
- **가속기 설계자 관점**: 가속기 하나를 잘 만드는 것과 별개로, 스케일업 I/O(다이 면적·전력·shoreline 배분)가 1급 설계 제약이 됐다. Blackwell은 다이 둘레의 상당 부분을 NVLink SerDes에 쓴다. 개방 표준(UALink)의 성패는 비-NVIDIA 가속기(자체칩 포함)가 랙 스케일로 조립될 수 있느냐를 결정한다 — 하이퍼스케일러 자체칩 전략의 전제 조건.

## 세대·버전

NVLink (GPU당 총 양방향 대역폭 기준):

| 세대 | 대표 GPU (연도) | GPU당 대역폭 | 구성 |
|---|---|---|---|
| NVLink 1 | P100 (2016) | 160 GB/s | 링크 4개 |
| NVLink 2 | V100 (2017) | 300 GB/s | 링크 6개, NVSwitch 1세대(DGX-2, 2018) |
| NVLink 3 | A100 (2020) | 600 GB/s | 링크 12개 |
| NVLink 4 | H100 (2022) | 900 GB/s | 링크 18개 |
| NVLink 5 | Blackwell B200/GB200 (2024) | 1.8 TB/s | 링크 18개 × 100 GB/s, NVL72 랙 총 130 TB/s |
| NVLink 6 | Rubin (2026 예정, 발표치) | 3.6 TB/s | Vera Rubin NVL144 세대 |

개방 진영:

| 표준 | 발표 | 요지 |
|---|---|---|
| UALink 200G 1.0 | 2025-04-08 | 스케일업. 레인당 200G, 최대 1,024 가속기/포드, load/store, 유효 대역폭 약 93% |
| UEC(Ultra Ethernet) 1.0 | 2025-06-11 | 스케일아웃. AI/HPC용 이더넷 풀스택 재설계(NIC–스위치–광·케이블), 560쪽 이상 |

## 현재 전선 (2026)

- **NVLink Fusion** (Computex 2025 발표): NVIDIA가 NVLink IP를 서드파티 CPU·커스텀 가속기에 개방 — 독점 패브릭을 반(半)개방 생태계로 전환해 UALink의 명분을 선점하려는 수.
- **UALink의 실물 증명 단계**: 1.0 스펙은 나왔고, 관건은 스위치 실리콘과 이를 채택한 가속기가 언제 랙 규모로 출하되느냐. AMD·하이퍼스케일러 자체칩 진영의 채택 속도가 승부처.
- **랙 스케일 단위의 대형화**: NVL72를 넘어 Vera Rubin NVL144(2026), 그 다음 세대로 더 큰 NVLink 도메인이 로드맵에 올라 있음 — "스케일업 도메인 크기"가 세대마다 배수로 커지는 중.
- **광 인터커넥트 전환**: 스케일아웃 스위칭이 먼저 CPO(co-packaged optics)로 이동 — NVIDIA Quantum-X/Spectrum-X Photonics(Rubin 세대), 그리고 스케일업까지 광으로 끌어오려는 시도(Intel OCI 광 I/O 칩렛 HC'24, Celestial AI 포토닉 패브릭 HC'25). 구리 도달거리(랙 안 약 1–2 m)가 스케일업 도메인 크기의 물리적 상한이므로, 광이 뚫리면 도메인 크기의 게임이 바뀐다.
- **prefill/decode 분리와 패브릭**: 추론 인프라가 PD 분리로 가면서 KV 캐시 이동 트래픽이 스케일업/스케일아웃 어느 층을 타야 하는지가 시스템 논문의 단골 주제가 됨.

## 계보·논문 연결

- `_Papers/maps/05_Interconnect.md` **계보 1 칩렛·오프칩 축의 본류** — 읽기 순서: RoutePackets(2001) → High-Radix(2005) → NVSwitch(HC'18) → Li 실측(2019, PCIe vs NVLink) → UCIe(2022) → CXL 4.0 백서(2026). high-radix 라우터 설계가 NVSwitch류 대형 GPU 스위치의 뿌리(점선 연결). 광 축(Intel OCI HC'24 · Celestial AI HC'25)이 이 문서의 "광 인터커넥트 전선"과 직결.
- `_Papers/maps/03_NPU.md` 계보 2(LLM 추론 서빙) — 텐서/expert 병렬·MoE all-to-all(SparseMoE → DeepSeek-V2/V3 축)의 통신 비용이 스케일업 패브릭 위에서 결정됨. 계보 4의 학습 시스템 축(Megatron-LM·Llama3 인프라 보고서)도 같은 패브릭 제약 아래의 설계.
- `_Papers/maps/04_Memory.md` 계보 3(LLM 메모리 장벽) — 계층 축의 CXL 논문들(HyMCache 7/21 일일, HybridTier ASPLOS'26)은 스케일업 패브릭과 상보적인 "패키지 밖 메모리 확장" 경로.
- `_Papers/maps/06_Datacenter.md` — 랙·클러스터 스케일 설계는 이 지도 소관과 겹침.
- 관련 노트: `Notes/10-06_PD_Disaggregation.md`

## 1차 자료

- UALink 1.0 스펙·백서: https://ualinkconsortium.org/specification/ (백서 PDF 공개: https://ualinkconsortium.org/wp-content/uploads/2025/04/UALink-1.0-White_Paper_FINAL.pdf)
- Ultra Ethernet 1.0: https://ultraethernet.org/ultra-ethernet-consortium-uec-launches-specification-1-0-transforming-ethernet-for-ai-and-hpc-at-scale/
- NVIDIA NVLink/NVSwitch 공식: https://www.nvidia.com/en-us/data-center/nvlink/ · GB200 NVL72: https://www.nvidia.com/en-us/data-center/gb200-nvl72/

### 로컬 수집본
경로는 이 문서(`Notes/Wiki/`) 기준 상대경로.
- **NVLink 세대별 스펙 원전** — 각 세대 NVLink의 공식 스펙·구조 서술은 해당 GPU 화이트페이퍼가 1차 자료다:
  - `../../_ChipStandards/_whitepapers/GPU/NVIDIA_Pascal_P100_whitepaper.pdf` — **NVLink 1세대** 원전 (P100, 링크 4개·160 GB/s).
  - `../../_ChipStandards/_whitepapers/GPU/NVIDIA_Volta_V100_whitepaper.pdf` — **NVLink 2세대** 원전 (V100, 링크 6개·300 GB/s).
  - `../../_ChipStandards/_whitepapers/GPU/NVIDIA_Ampere_A100_whitepaper.pdf` — **NVLink 3세대** 원전 (A100, 링크 12개·600 GB/s).
- 이더넷 기반 스케일업의 대안 사례: `../../_ChipStandards/_whitepapers/Accelerators/Intel_Gaudi3_cluster.pdf`
- 수집 인덱스: `../../_ChipStandards/NVIDIA.md` · `../../_ChipStandards/하이퍼스케일러 자체칩.md`
