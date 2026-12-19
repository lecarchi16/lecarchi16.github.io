---
id: 16-05_Mapping_Cache
title: 매핑 캐시 — demand-based 주소 변환(DFTL)
type: concept
domain: [storage]
status: draft
related: ["16-03_FTL_Address_Translation_GC", "16-06_Mapping_Advanced", "16-01_SSD_Organization", "05-03_Virtual_Memory_MMU_TLB", "05-01_Cache_Memory_Hierarchy", "05-10_NAND_Flash"]
source: ["Study/CS/Computer_Architecture/_Papers/pdfs/2009_DFTL.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m2_basics.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m8_address_translation_garbage_collection.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-ssd.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2023_Sun_LeaFTL.pdf"]
---

# 매핑 캐시 — demand-based 주소 변환(DFTL)
page-level 매핑 표 전체를 flash에 두고 자주 쓰는 엔트리만 SSD 내부 DRAM(또는 SRAM)에 캐시하는 방식이다. 표가 DRAM에 다 안 들어가는 문제를 TLB와 같은 발상으로 풀고, 그 대가는 캐시 미스마다 생기는 추가 flash 접근이다.

## 문제 — page-level 매핑 표가 DRAM을 넘는다
- **전제**: [[16-03_FTL_Address_Translation_GC]]의 page-level 매핑은 LPA(논리 page 번호)마다 PPA 하나를 적는 1차원 표다. 매핑 단위 4 KiB, 엔트리 4 B가 일반적인 가정이다.
- **표 크기**: 엔트리 수 × 엔트리 크기다.

$$\text{표 크기} = \frac{\text{논리 용량}}{\text{매핑 단위}} \times \text{엔트리 크기} = C \times \frac{4\ \text{B}}{4\ \text{KiB}} = \frac{C}{1024}$$

- 그래서 표는 용량의 약 0.1%이고, 1 TB SSD에 1 GB DRAM이 붙는 이유가 이것이다. 매핑 단위를 16 KiB로 키우면 0.025%로 줄지만 4 KiB 쓰기마다 read-modify-write가 생긴다.

| 논리 용량 (전제: 4 KiB 단위, 4 B 엔트리) | 엔트리 수 | 표 크기 |
|---|---|---|
| 256 GiB | $2^{26}$ | 256 MiB |
| 1 TiB | $2^{28}$ | 1 GiB |
| 4 TiB | $2^{30}$ | 4 GiB |
| 16 TiB | $2^{32}$ | 16 GiB |

- **엔트리 폭의 한계**: 4 B(32 bit) PPA는 $2^{32}$개 page, 즉 $2^{32} \times 4\ \text{KiB} = 16\ \text{TiB}$의 물리 공간까지만 가리킨다. OP를 포함한 물리 용량이 이를 넘으면 엔트리가 5 B 이상으로 커져 표가 용량보다 빨리 자란다.
- **DRAM을 못 늘리는 이유**: SSD 컨트롤러는 원가·전력 예산이 빠듯해 DRAM을 용량에 비례해 늘리기 어렵다. 용량이 커질수록 이 격차가 벌어진다.
- **옛 대안의 대가**: block-level 매핑은 표를 block 크기/page 크기 배만큼 줄이지만 갱신 때마다 merge·복사가 생긴다. hybrid 매핑은 log block 덕에 표가 작지만 full merge가 비싸다([[16-03_FTL_Address_Translation_GC]]).

## 아이디어 — 매핑 표도 캐시한다
- **TLB와 같은 구조**: OS가 page table 전체를 메모리에 두고 TLB에 최근 엔트리만 두듯, FTL은 매핑 표 전체를 flash에 두고 최근 엔트리만 DRAM에 둔다([[05-03_Virtual_Memory_MMU_TLB]]).
- **근거는 시간 지역성**: 짧은 구간에 실제로 건드리는 LPA는 전체의 일부다. 이 working set의 엔트리만 DRAM에 있으면 대부분의 요청은 추가 flash 접근 없이 끝난다.
- **캐시 이론 그대로**: hit율, 교체 정책, write-back과 dirty 엔트리 같은 [[05-01_Cache_Memory_Hierarchy]]의 개념이 그대로 적용된다. 다른 점은 미스 비용이 DRAM 접근이 아니라 flash page read(수십~수백 µs)라는 것이다.
- 순수 page-level 매핑을 유지하므로 log block과 full merge가 사라진다. DFTL은 hybrid FTL 대신 이 길을 택했다.
- **용어**: 아래 DFTL 설명에서는 원문대로 논리 page 번호를 LPN, 물리 page 번호를 PPN이라 쓴다. 앞의 LPA·PPA와 같은 것이다.

## DFTL 구조
<figure>
<svg viewBox="0 0 800 336" role="img" aria-label="DFTL 구조. 컨트롤러 메모리에 CMT와 GTD, flash에 translation block과 data block이 있고, CMT 미스 때 GTD로 translation page 위치를 찾아 읽고 쓰는 순서를 번호로 보인다">
<defs><marker id="dftl1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="290" height="304" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="330" y="16" width="454" height="304" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="11" font-weight="700" fill="var(--sub)"><text x="28" y="34">컨트롤러 메모리(SRAM/DRAM)</text><text x="342" y="34">NAND flash</text></g>
<rect x="32" y="66" width="258" height="104" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<g text-anchor="middle" fill="var(--fg)">
	<text x="161" y="88" font-size="11" font-weight="700">CMT (Cached Mapping Table)</text>
	<text x="161" y="108" font-size="10">최근 쓴 LPN → PPN 엔트리만</text>
	<text x="161" y="126" font-size="10">엔트리마다 dirty 표시, LRU 순서</text>
	<text x="161" y="144" font-size="9" fill="var(--sub)">LPN 태그를 함께 저장</text>
</g>
<rect x="32" y="190" width="258" height="86" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<g text-anchor="middle" fill="var(--fg)">
	<text x="161" y="212" font-size="11" font-weight="700">GTD (Global Translation Directory)</text>
	<text x="161" y="232" font-size="10">translation page 번호 → flash 위치</text>
	<text x="161" y="252" font-size="10">전체가 항상 메모리에 상주</text>
</g>
<text x="28" y="302" font-size="9" fill="var(--sub)">DFTL 원문은 SRAM, 현대 SSD는 DRAM</text>
<rect x="346" y="66" width="200" height="104" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<g text-anchor="middle" fill="var(--fg)">
	<text x="446" y="88" font-size="11" font-weight="700">Translation blocks</text>
	<text x="446" y="108" font-size="10">translation page 하나 =</text>
	<text x="446" y="126" font-size="10">연속 LPN 엔트리 수백~수천 개</text>
	<text x="446" y="144" font-size="9" fill="var(--sub)">전체 매핑 표의 원본</text>
</g>
<rect x="566" y="66" width="202" height="104" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<g text-anchor="middle" fill="var(--fg)">
	<text x="667" y="88" font-size="11" font-weight="700">Data blocks</text>
	<text x="667" y="108" font-size="10">사용자 데이터 page</text>
	<text x="667" y="126" font-size="10">OOB에 LPN 기록</text>
	<text x="667" y="144" font-size="9" fill="var(--sub)">GC 때 역매핑에 사용</text>
</g>
<g fill="none" stroke="var(--sub)" stroke-width="1.3">
	<path d="M290 110 H344" marker-end="url(#dftl1)"/>
	<path d="M346 140 H292" marker-end="url(#dftl1)"/>
	<path d="M290 233 H318 V160 H344" marker-end="url(#dftl1)"/>
	<path d="M200 66 V46 H667 V64" marker-end="url(#dftl1)"/>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
	<text x="317" y="104">③</text>
	<text x="317" y="134">⑤</text>
	<text x="298" y="215" font-size="9">②</text>
	<text x="298" y="228" font-size="9">④</text>
</g>
<text x="560" y="60" font-size="9" text-anchor="middle" fill="var(--fg)">⑥ PPN으로 data page 접근</text>
<rect x="346" y="190" width="422" height="116" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="360" y="208" font-size="10" font-weight="700" fill="var(--sub)">CMT 미스 처리 순서</text>
<g font-size="10" fill="var(--fg)">
	<text x="360" y="225">① CMT 미스 → 희생 엔트리 선택(segmented LRU)</text>
	<text x="360" y="240">② 희생이 dirty면 GTD로 그 translation page 위치 조회</text>
	<text x="360" y="255">③ 그 page를 읽어 고친 뒤 새 page에 쓰고 GTD 갱신</text>
	<text x="360" y="270">④ 요청 LPN이 든 translation page 위치를 GTD에서 조회</text>
	<text x="360" y="285">⑤ 그 page를 읽어 엔트리를 CMT에 적재</text>
	<text x="360" y="300">⑥ 얻은 PPN으로 data page를 읽거나 쓴다</text>
</g>
</svg>
<figcaption class="figcap">그림 — DFTL의 네 구조와 CMT 미스 처리 순서. 희생 엔트리가 clean이면 ②·③을 건너뛰고 ④부터 한다.</figcaption>
</figure>

| 구조 | 위치 | 내용 | DFTL 원문의 크기 예 |
|---|---|---|---|
| Global Mapping Table | flash의 translation page들 | 모든 LPN → PPN 엔트리 | 1 GB flash에 약 2 MB(0.2%) |
| CMT | 컨트롤러 메모리 | 최근 쓴 엔트리의 부분 집합 | 메모리 예산만큼 |
| GTD | 컨트롤러 메모리(상주) | translation page 번호 → 물리 위치 | 1 GB flash에 약 4 KB |
| Data page | data block | 사용자 데이터, OOB에 LPN | — |

- **translation page**: 매핑 엔트리를 page의 data 영역에 담는다. OOB에 담으면 page당 16개뿐이지만 data 영역에는 2 KB page 기준 512개가 들어간다.
- **GTD가 필요한 이유**: translation page도 out-of-place로 갱신되므로 flash 위에서 위치가 계속 바뀐다. GTD 엔트리 하나가 연속 LPN 512개 묶음 하나를 가리킨다.
- **쓰기 지점 두 개**: Current Data Block과 Current Translation Block을 따로 열어 두고 각각 순차로 채운다. 데이터와 매핑이 서로 다른 block에 모인다.

## 동작 순서

### 읽기 요청
1. LPN으로 CMT를 찾는다. hit이면 PPN으로 data page를 바로 읽는다.
2. 미스이고 CMT가 가득 찼으면 희생 엔트리를 하나 고른다(DFTL은 segmented LRU).
3. 희생이 적재 뒤 바뀌지 않았으면(clean) 그냥 버린다. dirty면 GTD로 그 translation page를 찾아 읽고, 엔트리를 고쳐 새 위치에 쓴 뒤 GTD를 갱신한다.
4. GTD로 요청 LPN의 translation page를 찾아 읽고, 엔트리를 CMT에 올린다.
5. 얻은 PPN으로 data page를 읽는다.

### 쓰기 요청
1. 매핑 조회는 읽기와 같다. 옛 PPN을 알아야 그 page를 invalid로 표시할 수 있기 때문이다.
2. Current Data Block의 다음 free page에 데이터를 쓰고 OOB에 LPN을 적는다.
3. CMT 엔트리를 새 PPN으로 바꾸고 dirty로 표시한다. flash의 translation page는 이 엔트리가 축출될 때까지 고치지 않는다.

### 축출 — clean과 dirty
- **clean 축출은 공짜**: flash 원본과 같으므로 지우기만 하면 된다. DFTL 원문에서 읽기 위주인 TPC-H는 축출의 약 97%가 추가 연산 없이 끝났다.
- **dirty 축출은 read-modify-write**: translation page 전체를 읽고 한 엔트리를 고쳐 새 page에 쓴다. 이 쓰기는 flash 쓰기량에도 더해지므로 WAF와 수명에 영향을 준다.
- **최악 비용**: 미스 한 번에 translation page read 2번(희생, 요청)과 write 1번(희생)이다.

### GC와의 상호작용
- **data block이 희생일 때**: valid page를 Current Data Block으로 옮기면 그 LPN들의 매핑이 모두 바뀐다. translation page도 고쳐야 한다.
- **lazy copying**: 옮긴 page의 엔트리가 CMT에 있으면 CMT만 고친다. flash 반영은 그 엔트리가 축출될 때로 미룬다.
- **batch update**: 옮긴 page 여러 개의 엔트리가 같은 translation page에 있으면 한 번의 translation page 쓰기로 모아 반영한다.
- **translation block이 희생일 때**: valid translation page를 Current Translation Block으로 옮기고 GTD만 고친다.
- DFTL은 희생 block을 cost-benefit 분석으로 고르고, 자유 block이 GC 임계값(GCthreshold) 아래로 내려가면 GC를 시작한다.

## 계산 예 1 — 구조의 크기
- **전제(예)**: 논리 용량 1 TiB, 매핑 단위 4 KiB, flash 엔트리 4 B, translation page 16 KiB, GTD 엔트리 4 B.
- **translation page 하나가 덮는 범위**: $16\ \text{KiB} / 4\ \text{B} = 4096$ 엔트리 → $4096 \times 4\ \text{KiB} = 16\ \text{MiB}$의 LBA 구간이다.
- **translation page 수**: $2^{28}$ 엔트리 $/ 4096 = 65{,}536$개다. 이 page들이 차지하는 flash는 $65{,}536 \times 16\ \text{KiB} = 1\ \text{GiB}$로 표 크기와 같다.
- **GTD 크기**: $65{,}536 \times 4\ \text{B} = 256\ \text{KiB}$다. 1 GiB 표 대신 256 KiB만 상주시키면 된다.
- **CMT가 덮는 범위**: CMT 엔트리는 태그(LPN)와 값(PPN)을 함께 담아 8 B로 잡는다. CMT 64 MiB → $64\ \text{MiB}/8\ \text{B} = 2^{23}$ 엔트리 → $2^{23} \times 4\ \text{KiB} = 32\ \text{GiB}$의 데이터 구간이다.
- **엔트리당 비용이 두 배인 점**: 전체 표는 인덱스가 곧 LPN이라 4 B면 되지만, 캐시는 어떤 LPN인지 태그를 따로 적어야 한다. LeaFTL 논문도 on-demand page-level 매핑 엔트리를 8 B(LPA 4 B + PPA 4 B)로 잡는다.

## 계산 예 2 — 미스 한 번의 추가 flash 접근
- **전제**: $t_R = 100\ \mu\text{s}$, $t_{PROG} = 700\ \mu\text{s}$(ETH P&S 모듈 8의 GC 예시 값). 데이터 전송·DRAM 접근·큐 대기는 무시한다.
- **4 KiB 읽기**

| 경우 | flash 연산 | 지연 | hit 대비 |
|---|---|---|---|
| CMT hit | data read 1 | 100 µs | 1× |
| 미스, clean 축출 | TP read 1 + data read 1 | 200 µs | 2× |
| 미스, dirty 축출 | TP read 2 + TP write 1 + data read 1 | 1,000 µs | 10× |

- dirty 축출 미스: $t_R(\text{희생 TP}) + t_{PROG}(\text{희생 TP}) + t_R(\text{요청 TP}) + t_R(\text{data}) = 100 + 700 + 100 + 100 = 1{,}000\ \mu\text{s}$.
- **4 KiB 쓰기**(쓰기 버퍼 없이 바로 program한다고 가정): hit이면 700 µs, dirty 축출 미스면 $100 + 700 + 100 + 700 = 1{,}600\ \mu\text{s}$다.
- **batch update 효과(예)**: 같은 translation page에 dirty 엔트리 8개가 모여 함께 쓰이면, 엔트리 하나당 쓰기 비용은 $700/8 \approx 88\ \mu\text{s}$로 준다.
- 핵심은 dirty 축출의 translation page 쓰기($t_{PROG}$)가 미스 비용을 지배한다는 점이다. 그래서 읽기 위주 워크로드는 미스가 나도 비교적 싸다.

## 계산 예 3 — hit율에 따른 평균 읽기 지연
- **식**: hit율 $h$, 미스 중 dirty 축출 비율 $d$일 때

$$T = t_R + (1-h)\,\big[\,t_R + d\,(t_R + t_{PROG})\,\big]$$

- **전제(예)**: $t_R=100\ \mu\text{s}$, $t_{PROG}=700\ \mu\text{s}$. $d=0.3$이면 미스당 추가 비용은 $100 + 0.3 \times 800 = 340\ \mu\text{s}$이고, $d=0$이면 100 µs다.

| hit율 $h$ | $T$ ($d=0.3$) | $T$ ($d=0$) |
|---|---|---|
| 0.99 | 103.4 µs | 101 µs |
| 0.95 | 117 µs | 105 µs |
| 0.90 | 134 µs | 110 µs |
| 0.70 | 202 µs | 130 µs |
| 0.031 | 429 µs | 197 µs |

- **마지막 행의 뜻**: 계산 예 1의 32 GiB CMT로 1 TiB 전체에 고르게 흩어진 4 KiB 무작위 읽기를 받으면 $h \approx 32/1024 \approx 0.031$이다. 지역성이 없는 워크로드는 지연이 2~4배가 된다.
- **반대 경우**: working set이 32 GiB 안에 들면 $h$가 0.99 근처로 올라가 전체 표를 DRAM에 둔 SSD와 거의 같아진다.
- DFTL 원문 실험에서도 주소 변환이 DFTL 추가 연산의 약 90%를 차지했지만, hybrid FTL(FAST)보다 전체 추가 연산은 적었다.

## 설계 선택지와 대가
| 선택 | 이득 | 대가 |
|---|---|---|
| CMT를 크게 | hit율 상승 | 데이터 버퍼에 쓸 DRAM 감소 |
| 교체 정책(LRU·segmented LRU·LFU) | 워크로드별 hit율 조정 | 메타데이터·연산 증가 |
| clean 엔트리 우선 축출 | 미스당 쓰기 제거 | 자주 쓰는 dirty 엔트리가 오래 남음 |
| dirty 엔트리 묶어 쓰기(batch) | translation page 쓰기 감소 | 같은 page의 엔트리를 찾는 비용 |
| 미스 때 이웃 엔트리도 적재 | 순차 접근 hit율 상승 | 무작위 접근에서는 CMT 오염 |
| 큰 translation page | GTD 축소 | 엔트리 하나 고칠 때 쓰는 양 증가 |

- **전원 손실**: dirty CMT 엔트리는 휘발성 메모리에만 있다. GTD는 비휘발 영역에도 저장해 복구를 돕고, 잃은 최신 매핑은 data page OOB의 LPN을 훑어 다시 만든다.
- **DRAM-less SSD**: 컨트롤러 DRAM을 아예 빼고 작은 SRAM이나 host 메모리(HMB)를 CMT로 쓴다. 미스 비용과 host 쪽 선택지는 [[16-06_Mapping_Advanced]]에서 다룬다.
- **표를 줄이는 다른 방향**: 캐시는 표 크기를 그대로 두고 상주분만 줄인다. 연속 매핑을 묶거나 학습해 표 자체를 줄이는 방법도 [[16-06_Mapping_Advanced]]에서 다룬다.

## 대표 연구 — DFTL
- **문제**: page-level 매핑 표는 SRAM에 다 안 들어가고(16 GB flash에 최소 32 MB), hybrid FTL은 full merge 때문에 무작위 쓰기에 약하다.
- **기존 한계**: hybrid FTL은 log block과 data block의 매핑 단위가 달라 merge가 생기고, 워크로드별 조정 변수가 많으며, 시간 지역성을 쓰지 못한다.
- **아이디어**: 순수 page-level 매핑을 유지하되 전체 표는 flash의 translation page에 두고, 최근 엔트리만 CMT에 올리며 GTD로 translation page를 찾는다. 축출·GC에는 clean 우선, lazy copying, batch update를 쓴다.
- **결과**: FlashSim 시뮬레이션에서 무작위 쓰기 위주 Financial 트레이스의 평균 응답 시간이 최신 hybrid FTL 대비 78% 개선됐다(GC 연산 3배 감소). 읽기 위주 TPC-H도 56% 개선됐다.

## 출처
- ETH Zürich P&S Modern Storage Systems 2026 모듈 2 — SSD Basics, 모듈 8 — Address Mapping & Garbage Collection (Nadig, Sadrosadati, Mutlu)
- ETH Zürich Computer Architecture Fall 2026 강의 20 — Flash Memory and Solid-State Drives I (Mutlu)
- Arpaci-Dusseau, *OSTEP* 44장 Flash-based SSDs (44.9 Mapping Table Size)
- Aayush Gupta, Youngjae Kim, Bhuvan Urgaonkar, "DFTL: A Flash Translation Layer Employing Demand-based Selective Caching of Page-level Address Mappings", ASPLOS 2009
- Jinghan Sun 외, "LeaFTL: A Learning-based Flash Translation Layer for Solid-State Drives", arXiv:2301.00072, 2022

## TODO(검증 필요)
- MQSim 같은 시뮬레이터([[03-03_Simulation_Methodology]])에서 CMT 크기를 바꿔 가며 hit율과 평균·꼬리 지연 곡선을 그려 계산 예 3과 비교한다.
- DRAM 탑재 SSD와 DRAM-less SSD에 fio 4 KiB 무작위 읽기를 걸고, 접근 범위를 1 GiB에서 전체 용량까지 늘리며 지연이 꺾이는 지점을 찾는다.
- 읽기/쓰기 비율을 바꿔 dirty 축출 비율 $d$가 지연에 주는 영향을 측정한다.
