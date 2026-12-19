---
id: 16-03_FTL_Address_Translation_GC
title: FTL 주소 변환과 garbage collection
type: concept
domain: [storage]
status: draft
related: ["05-10_NAND_Flash", "05-13_SSD_File_Systems", "16-01_SSD_Organization", "16-02_Advanced_NAND_Commands", "16-04_GC_Optimizations", "16-05_Mapping_Cache", "16-06_Mapping_Advanced", "16-07_Wear_Leveling", "16-09_Cross_Layer_NVMe", "05-03_Virtual_Memory_MMU_TLB"]
source: ["Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m8_address_translation_garbage_collection.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_F2025/해설_KR/L16_해설.md", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-ssd.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-lfs.pdf", "Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/NAND_Flash/Cai-Mutlu_Flash-SSD-Errors-Mitigation-Recovery_ProcIEEE.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2009_DFTL.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2011_Sector_log.pdf"]
---

# FTL 주소 변환과 garbage collection
NAND는 제자리 덮어쓰기가 안 되고 erase는 block 단위라서, FTL은 논리 주소를 물리 page에 다시 매핑하며 쓰기를 늘 새 자리에 한다. 그 대가로 매핑 테이블과 garbage collection(GC)이 생기고, GC가 만드는 추가 쓰기가 WAF로 나타난다.

## 왜 FTL이 필요한가 — erase-before-write와 out-of-place update

- **연산 단위가 어긋난다.** read·program은 page 단위, erase는 block 단위다. 한 번 program한 page는 block 전체를 erase하기 전까지 다시 쓸 수 없다([[05-10_NAND_Flash]]의 page FSM).
- **제자리 갱신(direct mapping)은 쓸 수 없다.** 논리 page N을 물리 page N에 고정하면, page 하나를 고칠 때마다 block 전체를 읽고 erase하고 다시 program해야 한다.
	- 쓰기 증폭이 block당 page 수에 비례하고, 자주 고치는 block 하나가 빨리 닳는다.
- **그래서 out-of-place update를 한다.** 새 데이터는 아무 free page에 쓰고, 매핑만 새 자리로 바꾸고, 옛 page는 invalid로 표시만 한다.
- **FTL의 일은 이 간접층에서 나온다.** address translation, GC, wear leveling, data refresh, I/O scheduling이 모두 FTL 펌웨어가 맡는다.
	- wear leveling은 [[16-07_Wear_Leveling]], 내부 스케줄링은 [[16-09_Cross_Layer_NVMe]]에 있다.
- **구조는 가상 메모리와 같다.** LPN→PPN 표는 page table, OP는 여유 물리 frame에 해당한다([[05-03_Virtual_Memory_MMU_TLB]]).

용어는 다음처럼 쓴다.

| 이름 | 뜻 |
|---|---|
| LBA / LPN | host가 보는 논리 주소(4 KiB 단위로 묶은 것이 LPN) |
| PPN(PPA) | 물리 page 번호 |
| PBN(PBA) | 물리 block 번호 |
| OOB | page마다 붙은 spare 영역, 이 page의 LPN 같은 메타데이터를 둔다 |
| active block | 지금 쓰고 있는 block, 안에서는 page 순서대로만 program한다 |

## 매핑의 세 가지 구조

<figure>
<svg viewBox="0 0 800 250" role="img" aria-label="page-level, block-level, hybrid 매핑 세 방식의 주소 변환 구조 비교">
<defs><marker id="ftlm1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="248" height="218" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="276" y="16" width="248" height="218" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="536" y="16" width="248" height="218" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="28" y="38" font-size="11" font-weight="700" fill="var(--fg)">page-level 매핑</text>
<text x="288" y="38" font-size="11" font-weight="700" fill="var(--fg)">block-level 매핑</text>
<text x="548" y="38" font-size="11" font-weight="700" fill="var(--fg)">hybrid (log block) 매핑</text>
<text x="28" y="54" font-size="9" fill="var(--sub)">LPN마다 엔트리 하나, 어느 page로나</text>
<text x="288" y="54" font-size="9" fill="var(--sub)">LBN만 옮기고 offset은 그대로</text>
<text x="548" y="54" font-size="9" fill="var(--sub)">갱신은 log block에 page 단위로</text>
<rect x="40" y="66" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="120" y="66" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="80" y="80" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">LPN</text>
<text x="160" y="80" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">PPN</text>
<rect x="40" y="86" width="80" height="20" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="120" y="86" width="80" height="20" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="80" y="100" font-size="10" text-anchor="middle" fill="var(--fg)">0</text>
<text x="160" y="100" font-size="10" text-anchor="middle" fill="var(--fg)">13</text>
<rect x="40" y="106" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="120" y="106" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="80" y="120" font-size="10" text-anchor="middle" fill="var(--fg)">1</text>
<text x="160" y="120" font-size="10" text-anchor="middle" fill="var(--fg)">2</text>
<rect x="40" y="126" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="120" y="126" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="80" y="140" font-size="10" text-anchor="middle" fill="var(--fg)">2</text>
<text x="160" y="140" font-size="10" text-anchor="middle" fill="var(--fg)">47</text>
<rect x="40" y="146" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="120" y="146" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="80" y="160" font-size="10" text-anchor="middle" fill="var(--fg)">3</text>
<text x="160" y="160" font-size="10" text-anchor="middle" fill="var(--fg)">8</text>
<text x="28" y="186" font-size="10" fill="var(--fg)">1 TiB ÷ 4 KiB × 4 B = 1 GiB</text>
<text x="28" y="202" font-size="9" fill="var(--sub)">엔트리 2^28개</text>
<text x="28" y="220" font-size="9" fill="var(--sub)">배치 자유도 최대, 표도 최대</text>
<rect x="300" y="66" width="110" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="410" y="66" width="90" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="355" y="80" font-size="10" text-anchor="middle" fill="var(--fg)">LBN = 5</text>
<text x="455" y="80" font-size="10" text-anchor="middle" fill="var(--fg)">offset = 3</text>
<path d="M340 86 V98" fill="none" stroke="var(--sub)" marker-end="url(#ftlm1)"/>
<rect x="300" y="102" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="380" y="102" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="340" y="116" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">LBN</text>
<text x="420" y="116" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">PBN</text>
<rect x="300" y="122" width="80" height="20" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="380" y="122" width="80" height="20" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="340" y="136" font-size="10" text-anchor="middle" fill="var(--fg)">5</text>
<text x="420" y="136" font-size="10" text-anchor="middle" fill="var(--fg)">9</text>
<rect x="300" y="142" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="380" y="142" width="80" height="20" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="340" y="156" font-size="10" text-anchor="middle" fill="var(--fg)">6</text>
<text x="420" y="156" font-size="10" text-anchor="middle" fill="var(--fg)">2</text>
<text x="288" y="186" font-size="10" fill="var(--fg)">PPN = 9 × N + 3</text>
<text x="288" y="202" font-size="9" fill="var(--sub)">N = block당 page 수, 표는 1/N</text>
<text x="288" y="220" font-size="9" fill="var(--sub)">작은 갱신에도 block 통째 복사</text>
<rect x="556" y="66" width="208" height="34" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="566" y="80" font-size="10" fill="var(--fg)">① log table 조회</text>
<text x="566" y="94" font-size="9" fill="var(--sub)">LPN → PPN (page 단위, 작음)</text>
<path d="M620 100 V116" fill="none" stroke="var(--sub)" marker-end="url(#ftlm1)"/>
<text x="630" y="112" font-size="9" fill="var(--sub)">없으면</text>
<rect x="556" y="120" width="208" height="34" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="566" y="134" font-size="10" fill="var(--fg)">② data table 조회</text>
<text x="566" y="148" font-size="9" fill="var(--sub)">LBN → PBN (block 단위, 대부분)</text>
<rect x="556" y="168" width="208" height="28" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="660" y="186" font-size="10" text-anchor="middle" fill="var(--fg)">log block이 차면 merge</text>
<text x="548" y="220" font-size="9" fill="var(--sub)">merge 종류: switch · partial · full</text>
</svg>
<figcaption class="figcap">그림 — page-level은 LPN마다 엔트리를 두고, block-level은 LBN만 매핑해 offset을 고정하며, hybrid는 갱신을 page 매핑 log block에 받아 두었다가 merge로 block 매핑에 되돌린다</figcaption>
</figure>

- **page-level 매핑.** LPN마다 엔트리 하나를 두고 어느 PPN이든 가리킨다. 캐시로 치면 fully associative라 배치 자유도가 가장 크다.
- **block-level 매핑.** 논리 주소를 LBN과 offset으로 쪼개 LBN→PBN만 저장하고, block 안 위치는 offset 그대로 쓴다. 표는 block당 page 수(N)만큼 작아진다.
	- 한 page만 고쳐도 같은 LBN의 나머지 page를 새 block으로 통째로 옮겨야 한다.
	- block 안 순차 program 제약 때문에 "offset 자리가 비어 있을 때만 쓴다"는 방식도 현대 NAND에서는 성립하기 어렵다.
- **hybrid(log block) 매핑.** 대부분의 block은 block 단위로 매핑하고, 갱신은 소수의 log block에 page 단위로 쓴다. 읽을 때는 log table을 먼저 보고 없으면 data table을 본다.
	- log block이 모자라면 log block과 data block을 합쳐 block 매핑으로 되돌리는 merge를 한다.
	- merge는 log block 내용에 따라 switch·partial·full 세 가지로 나뉘고 비용이 크게 다르다.

| merge | log block 상태 | 하는 일 | 복사량 |
|---|---|---|---|
| switch | 한 LBN의 page가 offset 순서대로 전부 있음 | log block을 data block으로 바꾸고 옛 block erase | 0 |
| partial | 한 LBN의 앞부분만 순서대로 있음 | 나머지 page를 옛 data block에서 채워 넣음 | $N-m$ |
| full | 여러 LBN의 page가 섞여 있음 | LBN마다 새 block에 N page를 다시 모음 | $k\times N$ |

merge 비용 계산 예(예: block당 $N=256$ page, page 복사 1회 = $t_R+t_{PROG}$ = 100 µs + 700 µs = 800 µs, $t_{BERS}$ = 5 ms).

- switch: 복사 0, erase 1번이라 5 ms다.
- partial: log block에 앞쪽 $m=100$ page가 있으면 156 page 복사 + erase 1번이다.
	- $156\times0.8\,\text{ms}+5\,\text{ms}=129.8\,\text{ms}$
- full: log block 하나에 $k=4$개 LBN의 page가 섞여 있으면 LBN마다 256 page를 새 block에 다시 써야 한다.
	- 복사 $4\times256=1024$ page, erase는 data block 4개 + log block 1개다.
	- $1024\times0.8\,\text{ms}+5\times5\,\text{ms}=844.2\,\text{ms}$
- 같은 log block을 page-level FTL에서 GC하면 복사량은 그 block의 valid page 수(최대 256)를 넘지 않는다. 무작위 쓰기가 full merge를 부르는 것이 hybrid FTL의 약점이다.

현대 SSD는 매핑을 4 KiB 단위 page-level로 하고, 표가 DRAM을 많이 먹는 문제는 매핑 캐시·압축으로 푼다([[16-05_Mapping_Cache]], [[16-06_Mapping_Advanced]]).

## 매핑 테이블 크기 계산

전제: 논리 용량 1 TiB($2^{40}$ B), 매핑 단위 4 KiB, 엔트리 4 B, block = 256 page × 4 KiB = 1 MiB(예:).

| 방식 | 엔트리 수 | 표 크기 | 용량 대비 |
|---|---|---|---|
| page-level, 4 KiB 단위 | $2^{40}/2^{12}=2^{28}$ | $2^{28}\times4\,\text{B}=1\,\text{GiB}$ | 0.1% |
| page-level, 16 KiB 단위 | $2^{26}$ | 256 MiB | 0.025% |
| block-level, 1 MiB 단위 | $2^{20}$ | 4 MiB | 0.0004% |
| hybrid, log block 3% | log 약 805만 + data $2^{20}$ | 약 30.7 MiB + 4 MiB ≈ 34.7 MiB | 약 0.003% |

- **엔트리 4 B가 충분한지.** 32 bit는 $2^{32}$개 page, 곧 4 KiB 기준 물리 16 TiB까지 가리킨다. 1 TiB에 OP를 더해도 29 bit면 되므로 4 B는 여유가 있다.
- **"DRAM = 용량의 0.1%" 규칙이 여기서 나온다.** $4\,\text{B}/4\,\text{KiB}=1/1024$이므로 2 TB SSD에는 매핑에만 약 2 GB DRAM이 든다.
- **10진 용량 주의.** 1 TB(= $10^{12}$ B)면 $10^{12}/4096\times4\,\text{B}\approx0.91\,\text{GiB}$다.
- **hybrid 행의 계산.** log 영역 $0.03\times2^{40}\,\text{B}/4\,\text{KiB}\approx8.05\times10^6$ page에 4 B씩 쓰면 약 30.7 MiB다.
- **매핑 단위를 16 KiB로 키우면 표는 1/4이 된다.** 대신 4 KiB 쓰기 하나가 16 KiB page의 read-modify-write를 부른다.

## 쓰기 한 번이 FTL에서 거치는 순서

host가 LPN 0에 4 KiB를 다시 쓰는 경우다(처음 쓸 때는 4–5단계의 옛 위치 처리가 없다).

1. **명령 접수와 버퍼링.** HIL이 명령을 받고 데이터를 DRAM write buffer에 넣는다.
	- 정전 대비 capacitor가 있으면 이 시점에 완료를 알릴 수 있다.
2. **새 위치 할당.** active block의 write point(다음 free page)를 PPN으로 정한다. block 안에서는 page 번호 순서대로만 program한다.
3. **program.** 데이터와 함께 OOB에 LPN을 적는다. 이 역매핑(P2L)이 나중에 GC가 "이 page가 누구 것인지" 알아내는 근거다.
4. **매핑 갱신.** L2P 표의 LPN 0 엔트리를 새 PPN으로 바꾼다.
5. **옛 page 무효화.** 옛 PPN을 invalid로 표시하고, 그 block의 valid page 수를 1 줄인다.
6. **free 공간 확인.** free block 수가 문턱 아래면 GC를 시작한다.

읽기는 L2P 표에서 LPN→PPN을 찾아 그 page를 읽는 것으로 끝난다. 표가 DRAM에 다 없으면 매핑을 먼저 flash에서 읽어야 한다([[16-05_Mapping_Cache]]).

## garbage collection 단계

<figure>
<svg viewBox="0 0 800 250" role="img" aria-label="GC 전 block 다섯 개의 page 상태와 greedy가 valid page가 가장 적은 B1을 victim으로 고른 뒤, valid 2개를 B4로 복사하고 B1을 erase한 GC 후 상태">
<defs><marker id="ftlm2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="24" font-size="11" font-weight="700" fill="var(--fg)">GC 전 — greedy가 victim 선택</text>
<text x="436" y="24" font-size="11" font-weight="700" fill="var(--fg)">GC 후 — 복사와 erase가 끝난 상태</text>
<text x="20" y="55" font-size="10" font-weight="700" fill="var(--fg)">B0</text>
<rect x="48" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="59" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="72" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="83" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="96" y="40" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="107" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="120" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="131" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="144" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="155" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="168" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="179" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="192" y="40" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="203" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="216" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="227" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="250" y="55" font-size="9" fill="var(--sub)">valid 6</text>
<text x="20" y="83" font-size="10" font-weight="700" fill="var(--fg)">B1</text>
<rect x="48" y="68" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="59" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="72" y="68" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="83" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="96" y="68" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="107" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="120" y="68" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="131" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="144" y="68" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="155" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="168" y="68" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="179" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="192" y="68" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="203" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="216" y="68" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="227" y="83" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<text x="250" y="83" font-size="9" fill="var(--sub)">valid 2 ← victim</text>
<text x="20" y="111" font-size="10" font-weight="700" fill="var(--fg)">B2</text>
<rect x="48" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="59" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="72" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="83" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="96" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="107" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="120" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="131" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="144" y="96" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="155" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="168" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="179" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="192" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="203" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="216" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="227" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="250" y="111" font-size="9" fill="var(--sub)">valid 7</text>
<text x="20" y="139" font-size="10" font-weight="700" fill="var(--fg)">B3</text>
<rect x="48" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="59" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="72" y="124" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="83" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="96" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="107" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="120" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="131" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="144" y="124" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="155" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="168" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="179" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="192" y="124" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="203" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="216" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="227" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="250" y="139" font-size="9" fill="var(--sub)">valid 5</text>
<text x="20" y="167" font-size="10" font-weight="700" fill="var(--fg)">B4</text>
<rect x="48" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="59" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="72" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="83" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="96" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="107" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="120" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="131" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="144" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="155" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="168" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="179" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="192" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="203" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="216" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="227" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<text x="250" y="167" font-size="9" fill="var(--sub)">쓰는 중</text>
<text x="436" y="55" font-size="10" font-weight="700" fill="var(--fg)">B0</text>
<rect x="464" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="475" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="488" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="499" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="512" y="40" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="523" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="536" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="547" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="560" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="571" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="584" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="595" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="608" y="40" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="619" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="632" y="40" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="643" y="55" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="666" y="55" font-size="9" fill="var(--sub)">valid 6</text>
<text x="436" y="83" font-size="10" font-weight="700" fill="var(--fg)">B1</text>
<rect x="464" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="475" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="488" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="499" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="512" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="523" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="536" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="547" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="560" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="571" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="584" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="595" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="608" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="619" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="632" y="68" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="643" y="83" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<text x="666" y="83" font-size="9" fill="var(--sub)">free 목록으로</text>
<text x="436" y="111" font-size="10" font-weight="700" fill="var(--fg)">B2</text>
<rect x="464" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="475" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="488" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="499" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="512" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="523" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="536" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="547" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="560" y="96" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="571" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="584" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="595" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="608" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="619" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="632" y="96" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="643" y="111" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="666" y="111" font-size="9" fill="var(--sub)">valid 7</text>
<text x="436" y="139" font-size="10" font-weight="700" fill="var(--fg)">B3</text>
<rect x="464" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="475" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="488" y="124" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="499" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="512" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="523" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="536" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="547" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="560" y="124" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="571" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="584" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="595" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="608" y="124" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="619" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="632" y="124" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="643" y="139" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="666" y="139" font-size="9" fill="var(--sub)">valid 5</text>
<text x="436" y="167" font-size="10" font-weight="700" fill="var(--fg)">B4</text>
<rect x="464" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="475" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="488" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="499" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="512" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="523" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="536" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--mem)" stroke-width="2"/><text x="547" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="560" y="152" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--mem)" stroke-width="2"/><text x="571" y="167" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<rect x="584" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="595" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="608" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="619" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<rect x="632" y="152" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="643" y="167" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<text x="666" y="167" font-size="9" fill="var(--sub)">쓰는 중</text>
<rect x="44" y="64" width="198" height="30" rx="5" fill="none" stroke="var(--mem)" stroke-width="1.5" stroke-dasharray="5 3"/>
<path d="M345 110 H404" fill="none" stroke="var(--sub)" stroke-width="1.3" marker-end="url(#ftlm2)"/>
<text x="374" y="102" font-size="9" text-anchor="middle" fill="var(--sub)">복사 2 → erase 1</text>
<rect x="48" y="186" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="59" y="201" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="76" y="201" font-size="9" fill="var(--sub)">valid</text>
<rect x="118" y="186" width="22" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="129" y="201" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<text x="146" y="201" font-size="9" fill="var(--sub)">invalid</text>
<rect x="196" y="186" width="22" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="207" y="201" font-size="9" text-anchor="middle" fill="var(--sub)">F</text>
<text x="224" y="201" font-size="9" fill="var(--sub)">free</text>
<rect x="264" y="186" width="22" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--mem)" stroke-width="2"/><text x="275" y="201" font-size="9" text-anchor="middle" fill="var(--fg)">V</text>
<text x="292" y="201" font-size="9" fill="var(--sub)">GC가 옮긴 valid page</text>
<text x="16" y="236" font-size="10" fill="var(--fg)">B1을 고르면 2 page 복사로 6 page를 되찾는다 — B2였다면 7 page를 복사하고 1 page만 되찾는다</text>
</svg>
<figcaption class="figcap">그림 — greedy GC는 valid page가 가장 적은 block을 고르고, 그 valid page만 쓰는 중인 block으로 옮긴 뒤 victim 전체를 erase해 free 목록에 돌려준다</figcaption>
</figure>

1. **trigger.** free block이 문턱 아래로 내려가면 쓰기 경로에서(foreground), 또는 한가할 때 미리(background) 시작한다.
2. **victim 선택.** block마다 들고 있는 valid page 수를 보고 지울 block을 고른다. 정책은 다음 절에서 본다.
3. **valid page 복사.** victim의 valid page를 읽어 GC용 active block에 다시 program한다.
	- 어떤 page가 valid인지는 OOB의 LPN을 읽어 L2P[LPN]이 이 PPN을 가리키는지로 판정한다. LFS가 segment summary로 block 생사를 가리는 방식과 같다.
	- 복사한 page마다 L2P 엔트리를 새 PPN으로 고친다.
4. **erase.** valid page가 0이 된 victim을 erase해 free block 목록에 넣는다.
	- 실제 펌웨어는 그 block에 새로 쓰기 직전에 erase하는 lazy erase를 쓰기도 한다. erase된 block을 쓰지 않고 오래 두면 생기는 open block 문제를 피하려는 것이다.

GC 한 번의 비용은 복사가 지배한다.

$$T_{GC}=n_{valid}\times(t_R+t_{PROG})+t_{BERS}$$

예(강의 슬라이드의 가정): block당 576 page, victim의 5%만 valid, $t_R$ = 100 µs, $t_{PROG}$ = 700 µs, $t_{BERS}$ = 5 ms.

- 복사할 page: $576\times0.05=28.8$이라 약 29 page다.
- 복사: $29\times800\,\mu\text{s}=23.2\,\text{ms}$, erase: 5 ms, 합 28.2 ms다.
- 읽기 한 번(100 µs)의 약 280배이고, 그중 82%가 복사다. 같은 die의 요청이 이 시간 동안 막히면 지연 꼬리가 생긴다([[16-04_GC_Optimizations]]).
- 복사를 컨트롤러 밖으로 꺼내지 않고 die 안에서 하는 copyback은 [[16-02_Advanced_NAND_Commands]]에서 본다.

## victim 선택 — greedy와 cost-benefit

**greedy**는 valid page가 가장 적은 block을 고른다. 지금 GC 한 번의 복사량을 최소로 만드는 선택이고, block마다 valid 수만 들고 있으면 된다.

**cost-benefit**은 "얼마나 빨리 더 비워질 block인가"까지 본다. LFS segment cleaning에서 나온 꼴은 다음과 같다($u$ = valid 비율, age = 마지막으로 바뀐 뒤 지난 시간).

$$\frac{\text{benefit}}{\text{cost}}=\frac{(1-u)\cdot\text{age}}{1+u}$$

- 분모 $1+u$는 segment 전체를 읽고(1) valid를 다시 쓰는(u) 비용이다. 분자는 되찾는 공간 $(1-u)$에 그 공간이 오래 유지될 가능성을 age로 곱한 것이다.
- flash는 status 정보로 valid page만 골라 읽으므로 비용을 $2u$(읽기 $u$ + 쓰기 $u$)로 놓으면 flash용 식이 된다.
- 직관은 OSTEP LFS 장의 결론과 같다. cold block은 일찍 치우고, hot block은 기다리면 저절로 더 비므로 늦게 치운다.

숫자 예(예: 두 후보 block).

| block | valid 비율 $u$ | age | greedy | cost-benefit $(1-u)\,\text{age}/(1+u)$ |
|---|---|---|---|---|
| A (cold) | 0.3 | 600 s | 2순위 | $0.7\times600/1.3\approx323$ |
| B (hot) | 0.2 | 1 s | **선택** | $0.8\times1/1.2\approx0.67$ |

- greedy는 B를 고른다. 당장 복사가 적다(256 page block이면 51 vs 77).
- cost-benefit은 A를 고른다. B는 방금까지 갱신되던 hot block이라 조금만 기다리면 valid가 더 줄어들 가능성이 크다.
- flash용 식 $(1-u)\,\text{age}/2u$로 계산해도 A는 700, B는 2라서 결론이 같다.
- 대가: cost-benefit은 block마다 age를 들고 있어야 하고, 당장의 GC 한 번은 greedy보다 비쌀 수 있다.

## WAF — 정의와 계산

$$\text{WAF}=\frac{\text{NAND에 program한 양}}{\text{host가 쓴 양}}$$

정의와 측정 범위 주의는 [[05-13_SSD_File_Systems]]에 있다. 여기서는 GC만 있을 때 WAF가 victim의 valid 비율로 정해지는 것을 본다.

- **정상 상태 유도.** victim 하나(N page)에 valid가 $uN$이면, GC는 $uN$을 복사해 free page $(1-u)N$을 만든다.
	- 그 $(1-u)N$은 host 쓰기로 채워지므로 한 주기 동안 host $(1-u)N$, NAND $(1-u)N+uN=N$을 쓴다.
	- 따라서 $\text{WAF}=\dfrac{N}{(1-u)N}=\dfrac{1}{1-u}$다.
- **숫자 예.**

| victim valid 비율 $u$ | WAF $=1/(1-u)$ |
|---|---|
| 0.05 (위 GC 예) | 1.05 |
| 0.5 | 2.0 |
| 0.6 | 2.5 |
| 0.8 | 5.0 |

- **wear leveling·refresh도 분자에 더해진다.** 위 식은 GC 복사만 센 하한이다.
- **수명에 바로 들어간다.** 같은 P/E 예산에서 WAF가 두 배면 host가 쓸 수 있는 양은 절반이다.

## over-provisioning과 WAF

$$\text{OP}=\frac{\text{물리 page 수}-\text{논리 page 수}}{\text{논리 page 수}}$$

- **OP가 GC의 숨 쉴 공간이다.** 여유가 클수록 victim을 고를 때까지 시간이 길어져 그 사이 더 많은 page가 invalid가 되고, $u$가 낮아진다.
- **비관적 근사.** 장치가 논리 용량을 꽉 채우고 모든 block의 valid 비율이 같다고 놓으면 $u\approx1/(1+\text{OP})$, 곧 $\text{WAF}\approx(1+\text{OP})/\text{OP}$다.
	- greedy는 평균보다 valid가 적은 block을 고르므로 실제 WAF는 이보다 낮다. 경향을 보는 용도로만 쓴다.

| OP | $u\approx1/(1+\text{OP})$ | 비관적 WAF $(1+\text{OP})/\text{OP}$ |
|---|---|---|
| 7% | 0.935 | 15.3 |
| 28% | 0.781 | 4.6 |
| 100% | 0.5 | 2.0 |

- **OP를 늘리면 WAF는 줄지만 수확 체감이다.** OP가 무한대로 가면 WAF는 1에 수렴한다(Cai 외 서베이가 greedy·무작위 쓰기에서 같은 경향을 보인다).
- **빈 공간도 사실상 OP다.** host가 논리 용량을 덜 채웠고 그 사실을 TRIM으로 알려 주면, 그만큼 GC가 보존할 page가 줄어든다([[16-04_GC_Optimizations]]).
- **수명 식에서 OP와 WA가 마주 선다.** 제조사가 쓰는 모델은 다음과 같다.

$$\text{Lifetime(년)}=\frac{\text{PEC}\times(1+\text{OP})}{365\times\text{DWPD}\times\text{WA}\times R_{compress}}$$

- 예: PEC 3,000, OP 7%, DWPD 1, 압축 없음($R_{compress}=1$)이면 WA 2에서 $3000\times1.07/(365\times2)\approx4.4$년, WA 4에서 약 2.2년이다.
- P/E 한계·DWPD·TBW 계산은 [[16-07_Wear_Leveling]]에서 이어 간다.

## 설계 선택지와 대가

| 선택 | 얻는 것 | 치르는 것 |
|---|---|---|
| 매핑 단위 4 KiB | 작은 쓰기도 read-modify-write 없음 | 매핑 DRAM이 용량의 0.1% |
| 매핑 단위 16 KiB 이상 | 매핑 DRAM이 1/4 이하 | 4 KiB 쓰기마다 page 단위 RMW |
| hybrid(log block) | 작은 표로 갱신 흡수 | 무작위 쓰기에서 full merge 폭증 |
| greedy victim | 구현이 단순하고 GC 1회 복사 최소 | hot·cold가 섞이면 cold를 반복 복사 |
| cost-benefit victim | 장기 복사량 감소 | block별 age 관리, GC 1회가 비쌀 수 있음 |
| OP 확대 | WAF·지연 꼬리 감소 | 같은 NAND에서 보이는 용량 감소 |
| GC 문턱을 높게 | free block이 넉넉해 쓰기 대기 감소 | 일찍 GC해 버려질 page를 복사할 수 있음 |

## 대표 연구

**DFTL — hybrid FTL을 버리고 page 매핑으로 (ASPLOS 2009)**

- 문제: 기업용 워크로드의 무작위 쓰기에서 flash 성능이 크게 떨어지고, 그 원인 하나가 FTL 설계다.
- 기존 한계: hybrid FTL은 SRAM을 아끼려 log block(예: 전체의 3%)만 page 매핑하는데, 무작위 쓰기가 여러 data block에 걸친 재귀적 full merge를 부른다. 튜닝 변수도 많고 시간 지역성을 쓰지 못한다.
- 아이디어: 순수 page-level 매핑을 유지하되, 자주 쓰는 매핑만 SRAM에 두고 나머지는 flash에 둔다(매핑 캐시 구조는 [[16-05_Mapping_Cache]]).
- 결과: 금융 기관 OLTP trace에서 GC 연산이 1/3로 줄어 평균 응답 시간이 78% 개선됐고, 읽기 위주 TPC-H에서도 응답 시간이 56% 개선됐다.

**Sector Log — page보다 작은 쓰기를 sector 단위로 (SAC 2011)**

- 문제: NAND page가 커지면서 page보다 작은 쓰기도 한 page 전체 program이 되어 쓰기량과 GC가 늘어난다.
- 기존 한계: SSD 안 DRAM 버퍼는 작고 휘발성이라 작은 쓰기의 작업 집합을 다 흡수하지 못한다. TPC-C는 host 쓰기의 98%가 sub-page였고 64 MB 버퍼로 1%밖에 줄이지 못했다.
- 아이디어: flash 일부만 sector 단위로 매핑해 작은 쓰기를 모아 두고, 나머지는 기존 page 매핑 FTL에 맡긴다.
- 결과: 8 KB page에서 전체 쓰기를 TPC-C 42%, Financial 13% 줄였고 처리량은 각각 126%, 53% 올랐다.

## 출처

- ETH Zürich P&S Understanding and Designing Modern Storage Systems 2026, 모듈 8 — Address Mapping & Garbage Collection.
- ETH Zürich Computer Architecture Fall 2026, L20 — Flash Memory and Solid-State Drives I(한국어 해설 포함).
- ETH Zürich Computer Architecture Fall 2025, L16 — Flash Memory and Solid State Drives(한국어 해설).
- Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, 44장 Flash-based SSDs.
- Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, 43장 Log-structured File Systems.
- Y. Cai, S. Ghose, E. F. Haratsch, Y. Luo, O. Mutlu, "Error Characterization, Mitigation, and Recovery in Flash-Memory-Based Solid-State Drives", Proceedings of the IEEE, 2017.
- A. Gupta, Y. Kim, B. Urgaonkar, "DFTL: A Flash Translation Layer Employing Demand-based Selective Caching of Page-level Address Mappings", ASPLOS 2009.
- S. Jin, J. Kim, J. Kim, J. Huh, S. Maeng, "Sector Log: Fine-Grained Storage Management for Solid State Drives", ACM SAC 2011.

## TODO(검증 필요)

- MQSim에서 OP를 7%·28%·50%로 바꿔 무작위 4 KiB 쓰기의 정상 상태 WAF를 재고, 비관적 근사 $(1+\text{OP})/\text{OP}$와 얼마나 벌어지는지 본다.
- 같은 시뮬레이터에서 greedy와 cost-benefit victim 선택을 hot/cold가 섞인 trace(예: 쓰기 80%가 LBA 20%에 몰림)로 비교해 WAF 차이를 확인한다.
- 실제 SSD를 다 채운 뒤 무작위 쓰기를 오래 걸어 처리량이 떨어지는 시점과 SMART의 NAND 쓰기량으로 계산한 WAF를 함께 기록한다.
