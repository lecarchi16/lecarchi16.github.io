---
id: 16-01_SSD_Organization
title: SSD 구조 개요 — 계층 속 위치·내부 구성·병렬성
type: concept
domain: [storage]
status: draft
related: ["05-10_NAND_Flash", "16-02_Advanced_NAND_Commands", "16-03_FTL_Address_Translation_GC", "16-05_Mapping_Cache", "16-09_Cross_Layer_NVMe", "09-02_PCIe", "05-13_SSD_File_Systems"]
source: ["Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m2_basics.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m7_ssd_performance_advanced_nand_commands.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-ssd.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-disks.pdf", "Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/onfi_5_0_gold.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_FlashBlox.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/Reducing-SSD-Read-Latency-by-Optimizing-Read-Retry_asplos21.pdf"]
---

# SSD 구조 개요 — 계층 속 위치·내부 구성·병렬성
SSD는 느린 NAND 칩 수십~수백 개를 컨트롤러·DRAM·채널로 묶어 하나의 빠른 block device로 보이게 만든 작은 컴퓨터다. 칩 하나는 read 120 MB/s, write 22 MB/s 수준인데 SSD 전체가 GB/s를 내는 이유는 병렬성과 버퍼링에 있다.

## 메모리 계층에서의 위치

SSD는 DRAM과 HDD 사이에 놓인다. 접근 지연은 DRAM보다 약 세 자릿수 느리고 HDD보다 약 두 자릿수 빠르다.

| 계층 | 접근 지연 | 호스트가 다루는 단위 | 전원이 꺼지면 |
|---|---|---|---|
| DRAM | 수십 ns | cache line | 내용이 사라진다 |
| NVMe SSD | 4 KiB read 평균 67 µs(예시 제품) | 4 KiB 정렬 요청 | 유지된다 |
| HDD | 5–8 ms | sector | 유지된다 |

- **지연 수치의 출처**: SSD 값은 강의에 인용된 소비자용 NVMe 제품 측정값이다(4 KiB read 67 µs, write 47 µs, random read 최대 500K IOPS, sequential read 최대 3,500 MB/s). 같은 표에서 HDD는 5–8 ms, 약 100 MB/s다.
- **GB당 가격**: 교재 기준 시점(2015)에 SSD는 약 $0.60/GB, HDD는 약 $0.05/GB로 10배 이상 차이가 났다. DRAM은 NAND보다 GB당 한 자릿수 이상 비싸다([[05-10_NAND_Flash]]).
- **결과적인 분업**: 성능, 특히 random read가 중요하면 SSD를 쓰고, 대용량 저장은 HDD로 간다. hot 데이터만 SSD에 두는 혼합 구성이 그 중간이다.
- DRAM 쪽 계층 구조는 [[05-01_Cache_Memory_Hierarchy]], DRAM 타이밍은 [[05-04_DRAM_Organization]]에 있다.

**계산 예 1 — 지연의 자릿수**

- 예: DRAM 접근을 50 ns로 잡으면 SSD 4 KiB read는 $67\ \mu s / 50\ ns \approx 1{,}340$배다.
- HDD 6 ms 대비 SSD는 $6\ ms / 67\ \mu s \approx 90$배 빠르다.
- 그래서 SSD 접근 한 번 동안 CPU는 수십만 cycle을 기다린다. OS가 I/O를 기다리는 동안 다른 일을 스케줄하는 이유가 여기 있다.

**계산 예 2 — random 4 KiB read 처리량** (HDD 값은 교재의 Seagate Cheetah 15K.5 사양)

1. HDD 한 번의 I/O: $T_{seek} + T_{rot} + T_{xfer} = 4 + 2 + 0.03 = 6.03\ ms$. 회전 지연 2 ms는 15,000 RPM(한 바퀴 4 ms)의 절반이다.
2. HDD 처리량: $1 / 6.03\ ms \approx 166$ IOPS, $166 \times 4\ KiB \approx 0.68\ MB/s$.
3. SSD 처리량: $500{,}000 \times 4\ KiB \approx 2.05\ GB/s$.
4. 비율은 약 3,000배다. 같은 HDD의 sequential 전송은 125 MB/s라서, HDD는 random과 sequential의 차이가 약 180배나 된다.

## HDD와 무엇이 다른가

두 장치 모두 호스트에는 같은 block interface(논리 block 주소로 read·write)를 보인다. 그 아래의 물리 동작이 완전히 다르다.

| 항목 | HDD | SSD |
|---|---|---|
| 지연을 정하는 것 | seek와 회전, 즉 기계 동작이다 | 셀 감지(tR)·program(tPROG)·채널 전송이다 |
| random과 sequential 차이 | 수백 배로 크다 | 상대적으로 작다 |
| 덮어쓰기 | 제자리에 다시 쓴다 | 불가능해서 다른 빈 page에 쓴다 |
| 연산 비대칭 | read와 write가 비슷하다 | program이 read의 약 7배, erase는 ms 단위 block 연산이다 |
| 수명을 정하는 것 | 기계 부품 고장이다 | block의 P/E cycle 마모다 |
| 성능의 원천 | 헤드 하나의 위치 제어다 | 수십 개 이상 die의 동시 동작이다 |

- **erase-before-write**: program은 셀의 VTH를 올리기만 하고 erase는 block 단위로만 된다. 그래서 page를 제자리에서 고칠 수 없고 out-of-place write와 garbage collection이 필요하다. 셀 수준 원리는 [[05-10_NAND_Flash]]에 있다.
- **FTL이 차이를 숨긴다**: 논리 주소를 물리 page로 바꾸는 매핑, GC, wear leveling, refresh를 SSD 펌웨어가 맡는다. 자세한 내용은 [[16-03_FTL_Address_Translation_GC]]다.
- **random write가 의외로 빠르다**: 교재 표에서 SSD random write가 random read보다 빠른 제품이 있다. FTL이 random write를 log처럼 순서대로 이어 써서 생기는 현상이다.

## 구성요소

SSD 안은 호스트 인터페이스, 컨트롤러(SoC), 내부 DRAM, NAND 패키지로 나뉜다. 예시로 강의의 1 TB 엔터프라이즈 SSD는 NAND 패키지 8개(8 × 128 GB)와 1 GB LPDDR DRAM으로 되어 있다.

<figure>
<svg viewBox="0 0 800 372" role="img" aria-label="호스트에서 NVMe 또는 SATA로 SSD 컨트롤러에 들어간 요청이 HIL, FTL, 채널별 Flash Ctrl을 거쳐 채널 버스에 매달린 칩으로 가고, 컨트롤러 아래에 내부 DRAM이 있다. 아래 줄은 칩, die, plane, block, page로 내려가는 계층과 각 단위의 역할이다">
<defs><marker id="ssd1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="20" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">SSD 내부 구성</text>
<rect x="16" y="50" width="112" height="70" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="72" y="74" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">호스트</text>
<text x="72" y="92" text-anchor="middle" font-size="9" fill="var(--sub)">NVMe (PCIe)</text>
<text x="72" y="106" text-anchor="middle" font-size="9" fill="var(--sub)">또는 SATA</text>
<path d="M128 85 H150" fill="none" stroke="var(--sub)" marker-end="url(#ssd1)"/>
<rect x="154" y="30" width="316" height="126" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="166" y="44" font-size="10" font-weight="700" fill="var(--sub)">SSD 컨트롤러 (SoC)</text>
<rect x="166" y="52" width="84" height="68" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="208" y="80" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">HIL</text>
<text x="208" y="98" text-anchor="middle" font-size="9" fill="var(--sub)">요청 수신·응답</text>
<path d="M250 86 H262" fill="none" stroke="var(--sub)" marker-end="url(#ssd1)"/>
<rect x="266" y="52" width="104" height="68" rx="5" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="318" y="74" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">FTL</text>
<text x="318" y="92" text-anchor="middle" font-size="9" fill="var(--sub)">임베디드 코어</text>
<text x="318" y="106" text-anchor="middle" font-size="9" fill="var(--sub)">매핑·GC·WL</text>
<path d="M370 65 H382 M370 107 H382" fill="none" stroke="var(--sub)" marker-end="url(#ssd1)"/>
<rect x="386" y="52" width="76" height="26" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="424" y="69" text-anchor="middle" font-size="9" fill="var(--fg)">Flash Ctrl 0</text>
<text x="424" y="90" text-anchor="middle" font-size="10" fill="var(--sub)">⋮</text>
<rect x="386" y="94" width="76" height="26" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="424" y="111" text-anchor="middle" font-size="9" fill="var(--fg)">Flash Ctrl 1</text>
<text x="166" y="140" font-size="9" fill="var(--sub)">Flash Ctrl: ECC · randomizer · NAND 명령 발행</text>
<path d="M312 156 V166" fill="none" stroke="var(--sub)"/>
<rect x="154" y="166" width="316" height="44" rx="6" fill="var(--card)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="312" y="184" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">내부 DRAM</text>
<text x="312" y="201" text-anchor="middle" font-size="9" fill="var(--sub)">L2P 매핑(용량의 약 0.1%) · write buffer · metadata</text>
<path d="M462 65 H520 M600 65 H610 M690 65 H700 M462 107 H520 M600 107 H610 M690 107 H700" fill="none" stroke="var(--sub)" stroke-width="2"/>
<text x="474" y="57" font-size="9" fill="var(--sub)">채널 0</text>
<text x="474" y="99" font-size="9" fill="var(--sub)">채널 1</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
<rect x="520" y="51" width="80" height="28" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="560" y="69">칩 (way 0)</text>
<rect x="610" y="51" width="80" height="28" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="650" y="69">칩 (way 1)</text>
<rect x="700" y="51" width="80" height="28" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="740" y="69">칩 (way 2)</text>
<rect x="520" y="93" width="80" height="28" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="560" y="111">칩 (way 0)</text>
<rect x="610" y="93" width="80" height="28" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="650" y="111">칩 (way 1)</text>
<rect x="700" y="93" width="80" height="28" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="740" y="111">칩 (way 2)</text>
</g>
<text x="474" y="142" font-size="9" fill="var(--sub)">한 채널의 칩은 버스를 시분할로 공유 · way = 칩 선택 신호(CE)</text>
<text x="16" y="240" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">칩 한 개 안의 계층</text>
<rect x="16" y="250" width="136" height="70" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="174" y="250" width="136" height="70" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="332" y="250" width="136" height="70" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="490" y="250" width="136" height="70" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<rect x="648" y="250" width="136" height="70" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<path d="M152 285 H170 M310 285 H328 M468 285 H486 M626 285 H644" fill="none" stroke="var(--sub)" marker-end="url(#ssd1)"/>
<g text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">
<text x="84" y="272">칩 (package)</text><text x="242" y="272">die (LUN)</text><text x="400" y="272">plane</text><text x="558" y="272">block</text><text x="716" y="272">page</text>
</g>
<g text-anchor="middle" font-size="9" fill="var(--sub)">
<text x="84" y="292">die 여러 개를 묶음</text><text x="84" y="307">칩 안 die는 I/O 공유</text>
<text x="242" y="292">명령을 독립 실행</text><text x="242" y="307">예: plane 2–4개</text>
<text x="400" y="292">page buffer 따로</text><text x="400" y="307">decoder는 die 안 공유</text>
<text x="558" y="292">erase 단위</text><text x="558" y="307">plane당 1,000개 이상</text>
<text x="716" y="292">read·program 단위</text><text x="716" y="307">16 KiB + 여분(spare)</text>
</g>
<rect x="16" y="332" width="768" height="30" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="351" text-anchor="middle" font-size="10" fill="var(--fg)">병렬 단위: 채널(버스 독립) &gt; die(명령 독립, 버스 공유) &gt; plane(같은 명령·같은 offset일 때만)</text>
</svg>
<figcaption class="figcap">그림 — 호스트 인터페이스·컨트롤러·내부 DRAM·채널별 칩, 그리고 칩 안의 die·plane·block·page 계층</figcaption>
</figure>

### 호스트 인터페이스

- **HIL(Host Interface Layer)**: 호스트 OS와 프로토콜로 통신하며 요청을 받고 완료를 돌려준다. 요청 하나는 방향(read/write), 시작 sector, sector 수로 이루어지고 보통 4 KiB에 정렬된다.
- **SATA**: HDD용으로 설계된 단일 큐 프로토콜이다. OS의 I/O scheduler가 요청 순서를 정해 하나의 dispatch 큐로 보내며, 장치당 수천 IOPS가 한계였다.
- **NVMe**: PCIe 위에서 동작하는 다중 큐 프로토콜이다. OS I/O scheduler를 거치지 않아 장치당 수백만 IOPS를 내지만, 요청 간 공정성과 스케줄링 책임이 SSD 안으로 옮겨 온다([[16-09_Cross_Layer_NVMe]]).
- **PCIe 링크 대역폭**: NVMe SSD는 보통 x4 링크를 쓴다. 세대별 전송률은 [[09-02_PCIe]]에 있다.

**계산 예 3 — x4 링크가 주는 상한**

- PCIe 3.0: $8\ GT/s \times 4\ \text{lane} \times \tfrac{128}{130} \div 8 \approx 3.94\ GB/s$.
- PCIe 4.0: 레인당 16 GT/s이므로 약 7.88 GB/s다.
- 내부 NAND가 아무리 빨라도 sequential read는 이 값을 넘지 못한다. 아래 병렬성 계산에서 이 상한이 실제로 걸린다.

### 컨트롤러

- **구성**: FTL 펌웨어를 돌리는 여러 개의 임베디드 코어와 하드웨어 블록(request handler, ECC/randomizer, 암호화 엔진, 채널별 flash controller)으로 이루어진 SoC다.
- **층 구조**: HIL → FTL → flash controller → NAND 순서로 요청이 내려간다. FTL은 data cache management, address translation, GC/WL/refresh를 맡는다.
- **flash controller**: 쓸 데이터를 randomizer로 섞어 최악의 데이터 패턴을 피하고, ECC parity를 붙이고, NAND 명령을 낸다. 예시 ECC 정정 능력은 1 KiB당 72 bit다.
- **채널마다 하나**: flash controller는 채널마다 따로 있어서 채널끼리 명령과 전송이 완전히 병렬로 진행된다.

### 내부 DRAM

- **담는 것**: host request queue, write buffer, L2P(logical-to-physical) 매핑 표, P/E cycle 같은 metadata다.
- **대부분은 매핑 표**: write buffer는 수십 MB 수준이고 나머지 대부분을 L2P 표가 차지한다. write buffer는 갑작스러운 전원 차단에서도 데이터를 지켜야 한다.
- DRAM이 부족할 때 매핑을 캐시하는 방법은 [[16-05_Mapping_Cache]]에서 다룬다.

**계산 예 4 — DRAM이 용량의 0.1%인 이유** (전제: 매핑 단위 4 KiB, 엔트리 4 B)

1. 1 TB(여기서는 $2^{40}$ B로 계산) SSD의 논리 page 수: $2^{40} / 2^{12} = 2^{28} \approx 2.7$억 개.
2. 표 크기: $2^{28} \times 4\ B = 2^{30}\ B = 1\ GiB$.
3. 비율: $4\ B / 4\ KiB = 1/1024 \approx 0.1\%$. 강의 예시의 1 TB NAND + 1 GB DRAM 구성과 맞는다.
4. 엔트리 4 B(32 bit)로 가리킬 수 있는 물리 page는 $2^{32}$개, 즉 $2^{32} \times 4\ KiB = 16\ TiB$까지다. 이보다 큰 SSD는 엔트리를 넓히거나 매핑 단위를 키워야 한다.

## NAND 쪽 계층 — 채널·way·칩·die·plane·block·page

| 단위 | 공유하는 자원 | 동시에 할 수 있는 일 | 대표 규모 |
|---|---|---|---|
| 채널 | SSD 전체 공용 자원만 공유한다 | 다른 채널과 명령·전송이 완전히 병렬이다 | drive당 8–32개 |
| way(칩) | 채널 버스를 공유하고 CE 신호로 선택된다 | 셀 동작은 동시, 전송은 번갈아 한다 | 제품마다 다르다 |
| die(LUN) | 칩의 I/O를 공유한다 | 서로 다른 명령을 독립 실행한다 | 채널당 4–8개 |
| plane | die의 decoder와 WL을 공유한다 | 같은 명령·같은 page offset일 때만 함께 한다 | die당 2–4개 |
| block | plane의 bitline을 공유한다 | erase의 최소 단위다 | plane당 1,000개 이상 |
| page | 한 WL의 셀을 함께 쓴다 | read·program의 최소 단위다 | 16 KiB + 여분 |

- **way와 die의 표준 정의**: ONFI에서 NAND target은 한 패키지 안에서 CE_n 신호 하나를 공유하는 LUN 묶음이다. LUN은 명령을 독립 실행하고 상태를 보고하는 최소 단위로, LUN 0에서 program을 하는 동안 LUN 1에서 read를 시작할 수 있다.
- **plane 병렬성의 제약**: 한 die의 plane들은 row/column decoder를 공유하므로 같은 전압을 같은 WL offset에 동시에 건다. 그래서 같은 종류의 연산을 같은 offset에 할 때만 함께 동작한다.
- **block과 page 크기**: block의 page 수는 (WL 수) × (셀당 bit 수)다. 예로 3D TLC 칩에서 block당 576 page, plane당 3,776 block인 제품이 있다.
- 셀·스트링·VTH 분포 등 셀 수준 설명은 [[05-10_NAND_Flash]]에 있다.

**계산 예 5 — 물리 용량과 숨은 여분** (ASPLOS 2021 read-retry 논문의 시뮬레이션 SSD 구성)

1. 구성: 4 채널 × 채널당 4 die × die당 2 plane = 32 plane.
2. page 수: $32 \times 1{,}888\ \text{block} \times 576\ \text{page} = 34{,}799{,}616$.
3. 물리 용량: $34{,}799{,}616 \times 16\ KiB \approx 531\ GiB$.
4. 논문은 이 SSD를 512 GiB로 표기한다. 차이 19 GiB(약 3.7%)는 호스트가 못 보는 여분 공간으로, over-provisioning의 역할은 [[16-03_FTL_Address_Translation_GC]]에서 다룬다.

## 요청이 SSD 안에서 거치는 순서

### write 요청

1. **HIL**: 요청을 받아 DRAM의 host request queue에 넣는다.
2. **data cache management**: 데이터를 write buffer에 저장한다. 이 시점에 완료를 돌려줄 수 있어서, 제품의 write 지연(47 µs)이 칩의 tPROG(약 700 µs)보다 훨씬 짧다.
3. **address translation**: 새 물리 page(채널·die·plane·block·page)를 고르고 L2P 표를 갱신한다. 같은 논리 주소의 옛 page는 invalid가 된다.
4. **transaction scheduling**: 칩별 queue에 트랜잭션을 넣는다. queue는 호스트 read·write와 GC read·write를 따로 둔다.
5. **flash controller**: randomize → ECC encode → 명령·주소 전송 → 데이터 전송(tDMA) → 칩 안 program(tPROG).
6. **배경 작업**: free page가 줄면 GC가, P/E cycle이 쏠리면 wear leveling이, 오래된 데이터는 refresh가 돈다.

### read 요청

1. **HIL**: 요청을 받는다.
2. **write buffer 확인**: 데이터가 아직 buffer에 있으면 NAND까지 가지 않고 바로 응답한다.
3. **address translation**: L2P 표에서 물리 page 주소를 찾는다. 이 조회가 끝나야 어느 채널·칩에 명령을 보낼지 정해진다.
4. **flash controller**: 명령 → 셀 감지(tR) → 데이터 전송(tDMA) → ECC decode → derandomize.
5. **ECC 실패 시**: VREF를 조정해 같은 page를 다시 읽는다(read-retry). 비용과 최적화는 [[16-02_Advanced_NAND_Commands]]와 [[16-08_NAND_Reliability_ECC]]에 있다.
6. **여러 page 요청**: 요청한 page가 모두 준비된 뒤에야 응답한다. 응답 시간은 가장 늦게 끝나는 page가 정한다.

**계산 예 6 — 칩 하나 기준 지연과 대역폭** (강의 예시: 1 Gb/s I/O rate, 16 KiB page, tR 100 µs, tPROG 700 µs, ECC 20 µs)

1. tDMA: $16\ KiB \times 8\ \text{bit} / (8\ \text{핀} \times 1\ Gb/s) \approx 16\ \mu s$.
2. read 한 번: $t_R + t_{DMA} + t_{ECC} = 100 + 16 + 20 = 136\ \mu s$. 명령 전달과 derandomize 시간은 작아서 뺐다.
3. program 한 번: $t_{ECC} + t_{DMA} + t_{PROG} = 20 + 16 + 700 = 736\ \mu s$.
4. 칩 대역폭: read $16\ KiB / 136\ \mu s \approx 120\ MB/s$, write $16\ KiB / 736\ \mu s \approx 22\ MB/s$.
5. 예시 제품의 3.5 GB/s와 비교하면 read는 약 30배, write는 100배 이상 모자란다. 이 차이를 고급 명령, DRAM/SLC write buffer, 내부 병렬성이 메운다.

## 병렬성 계산

예시 SSD를 놓고 어느 단계가 처리량을 막는지 차례로 따진다. 처리량은 가장 좁은 단계가 정한다.

**전제** (예): 8 채널, 채널당 4 die, die당 2 plane, page 16 KiB, tR 100 µs, tPROG 700 µs, 채널 1 GB/s(page 하나 tDMA 16 µs), 호스트 링크 PCIe 3.0 x4(3.94 GB/s). ECC 엔진은 병목이 아니라고 둔다.

$$B_{read} = \min\left(B_{host},\; N_{ch} B_{ch},\; N_{ch} N_{die} \cdot \frac{N_{pl} S_{page}}{t_R}\right)$$

마지막 항은 cache read로 tDMA를 다음 tR 뒤에 숨겼다고 본 die 쪽 상한이다([[16-02_Advanced_NAND_Commands]]).

### sequential read

1. **die 하나**: 2-plane read로 32 KiB를 tR 한 번에 읽는다. $32\ KiB / 100\ \mu s \approx 328\ MB/s$이고, cache read가 없으면 $32\ KiB / (100 + 32)\ \mu s \approx 248\ MB/s$다.
2. **채널 하나**: die 4개가 $4 \times 328 \approx 1{,}311\ MB/s$를 요구하지만 채널은 1,000 MB/s다. 채널이 먼저 막힌다.
3. **SSD 전체**: 내부 합은 $8 \times 1\ GB/s = 8\ GB/s$인데 호스트 링크가 3.94 GB/s다. 최종 상한은 호스트 링크다.
4. **필요한 최소 병렬도**: 3.94 GB/s를 채우려면 die 쪽으로 $3{,}940 / 328 \approx 12$ die, 채널 쪽으로 4 채널이면 된다.

### sequential write

1. **plane 하나**: $16\ KiB / 700\ \mu s \approx 23.4\ MB/s$. die 하나(2 plane)는 약 46.8 MB/s다.
2. **SSD 전체**: die 32개 × 46.8 MB/s ≈ 1.5 GB/s다. tDMA는 다른 die의 tPROG 동안 끝난다고 본다.
3. **채널 사용률**: 채널 하나가 700 µs 동안 page 8개(die 4 × plane 2)를 보내면 $8 \times 16 = 128\ \mu s$, 약 18%만 쓴다. write는 채널이 아니라 die가 막는다.
4. **올리는 방법**: die를 64개로 늘리면 약 3.0 GB/s가 된다. 교재 표의 SLC program 지연(200–300 µs)처럼 빠른 모드를 write buffer로 쓰는 방법도 있지만, buffer가 차면 다시 TLC 속도로 떨어진다.

### random 4 KiB read

1. **die 하나**: random read는 plane offset이 맞을 가능성이 낮아 multi-plane으로 묶기 어렵다. die 하나가 tR 100 µs마다 한 개씩, 즉 10,000 IOPS를 낸다.
2. **SSD 전체**: 32 die × 10,000 = 320K IOPS다.
3. **다른 단계 확인**: 4 KiB 전송은 4 µs라서 채널 하나가 250K IOPS를 감당하고 8 채널은 2M IOPS다. 호스트 링크는 $3.94\ GB/s / 4\ KiB \approx 962K$ IOPS다. 둘 다 여유가 있으므로 die 수가 상한을 정한다.
4. **목표 500K IOPS**: die가 50개 이상 필요하다(예: 8 채널 × 8 die = 64 die).
5. **queue 깊이**: Little의 법칙으로 동시에 떠 있어야 할 요청 수는 $500{,}000 \times 109\ \mu s \approx 55$개다. 109 µs는 tR 100 + 4 KiB 전송 4 + ECC 5 µs(예: 16 KiB에 20 µs를 비례 배분)다.
6. 이 정도 동시 요청을 받으려면 깊은 다중 큐가 필요하다. NVMe가 SATA를 대체한 이유가 이 계산에 있다.

## 설계 선택지와 대가

| 선택 | 얻는 것 | 치르는 것 |
|---|---|---|
| 채널을 늘린다 | 전송 병렬성이 커진다 | 컨트롤러의 flash controller와 핀이 늘어난다 |
| 채널당 die를 늘린다 | 용량과 셀 동작 병렬성이 커진다 | 같은 채널 전송끼리 충돌이 잦아진다 |
| page를 키운다 | sequential 대역폭과 밀도가 오른다 | 4 KiB 요청과 크기가 어긋나 낭비가 생긴다 |
| plane을 늘린다 | die 하나의 처리량이 오른다 | 같은 offset 제약 때문에 FTL 배치가 까다로워진다 |
| 모든 plane에 striping한다 | 큰 sequential I/O가 가장 빠르다 | 여러 tenant가 모든 die를 다퉈 꼬리 지연이 커진다 |
| DRAM을 용량의 0.1%만큼 둔다 | L2P 표 전체가 DRAM에 있다 | DRAM 비용이 용량에 비례해 늘어난다 |
| NVMe 다중 큐를 쓴다 | 수백만 IOPS가 가능하다 | 공정성·스케줄링을 SSD가 직접 해야 한다 |

- **채널 충돌의 모양**: 같은 채널의 두 칩에 read를 동시에 내면 셀 감지는 겹치지만 데이터 전송은 차례로 한다. 다른 채널이면 전송까지 동시에 끝난다.
- **striping의 크기**: FTL이 모든 plane을 묶어 superpage·superblock으로 쓰면 묶음이 매우 커진다. 예로 block 4 MB, plane 256개인 drive의 superblock은 1 GB다.
- **page 크기 불일치 대응**: 필요한 sub-page만 감지하거나 임의 offset만 전송하는 명령이 있다([[16-02_Advanced_NAND_Commands]]).
- **파일시스템 쪽 대응**: 배치·stream 힌트로 FTL을 돕는 방법은 [[05-13_SSD_File_Systems]]에 있다.

## 대표 연구 — FlashBlox (Huang 외, FAST 2017)

- **문제**: 클라우드에서 여러 tenant가 SSD 하나를 나눠 쓰면 서로의 read·write·GC가 간섭해 꼬리 지연이 커진다. FTL이 데이터를 모든 채널·die에 striping하기 때문에 모든 tenant가 모든 자원을 다툰다.
- **기존 한계**: rate limiter 같은 software isolation은 그 아래 채널·die에서 생기는 경합을 없애지 못한다. 병렬 단위를 드러내는 open-channel SSD는 tenant마다 쓰기 속도가 달라 채널별 마모가 어긋난다(TPC-C를 둔 채널이 TPC-E 채널보다 12배 빨리 마모).
- **아이디어**: tenant마다 전용 채널이나 die에 고정된 virtual SSD를 만든다. 마모는 virtual SSD 안에서는 기존 방식으로, virtual SSD 사이에서는 긴 시간 단위로 데이터를 옮겨 모델에 따라 맞춘다.
- **결과**: software isolation 대비 99번째 백분위 지연을 최대 3.1배 줄이고 처리량을 최대 1.6배 올렸다. 한 채널에만 쓰기를 몰아주는 악의적 부하에서도 이상적 수명의 95%를 유지했다.

## 출처
- ETH Zürich, P&S Understanding and Designing Modern Storage Systems (Spring 2026) 모듈 2 — Basics of NAND Flash-Based SSDs
- ETH Zürich, P&S Understanding and Designing Modern Storage Systems (Spring 2026) 모듈 7 — SSD Performance & Advanced NAND Flash Commands
- ETH Zürich, Computer Architecture (Fall 2026) L20 — Flash Memory and Solid-State Drives I
- Arpaci-Dusseau, *OSTEP* 44장 Flash-based SSDs
- Arpaci-Dusseau, *OSTEP* 37장 Hard Disk Drives
- ONFI, Open NAND Flash Interface Specification Revision 5.0 (2021) — 3.1절 Target Memory Organization
- Jian Huang, Anirudh Badam, Laura Caulfield, Suman Nath, Sudipta Sengupta, Bikash Sharma, Moinuddin K. Qureshi, "FlashBlox: Achieving Both Performance Isolation and Uniform Lifetime for Virtualized SSDs", FAST 2017
- Jisung Park, Myungsuk Kim, Myoungjun Chun, Lois Orosa, Jihong Kim, Onur Mutlu, "Reducing Solid-State Drive Read Latency by Optimizing Read-Retry", ASPLOS 2021 — 시뮬레이션 SSD 구성

## TODO(검증 필요)
- MQSim으로 위 예시 SSD(8 채널 × 4 die × 2 plane)를 구성하고 채널 수와 채널당 die 수를 바꿔 가며 sequential read·write와 random 4 KiB read의 상한이 계산대로 바뀌는지 확인한다.
- 실제 NVMe SSD에서 fio로 random 4 KiB read를 queue depth 1·4·16·64로 돌려 IOPS와 평균 지연을 재고, Little의 법칙($N = X \cdot R$)이 맞는지 본다.
- 같은 SSD에 sequential write를 용량의 수십 %만큼 계속 써서 SLC write buffer가 찬 뒤 대역폭이 얼마로 떨어지는지 시간축으로 기록한다.
