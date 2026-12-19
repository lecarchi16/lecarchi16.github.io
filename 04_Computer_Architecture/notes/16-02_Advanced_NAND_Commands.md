---
id: 16-02_Advanced_NAND_Commands
title: 고급 NAND 명령 — 겹치기·나눠 하기·끼어들기로 칩 지연 숨기기
type: concept
domain: [storage]
status: draft
related: ["16-01_SSD_Organization", "05-10_NAND_Flash", "16-03_FTL_Address_Translation_GC", "16-04_GC_Optimizations", "16-08_NAND_Reliability_ECC"]
source: ["Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m7_ssd_performance_advanced_nand_commands.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m2_basics.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m9_flash_memory_ssds.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L21_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/Reducing-SSD-Read-Latency-by-Optimizing-Read-Retry_asplos21.pdf", "Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/NAND_Flash/ONFI_specs/onfi_5_0_gold.pdf", "Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/NAND_Flash/Cai-Mutlu_Flash-SSD-Errors-Mitigation-Recovery_ProcIEEE.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_FlashBlox.pdf"]
---

# 고급 NAND 명령 — 겹치기·나눠 하기·끼어들기로 칩 지연 숨기기
기본 read·program·erase만 쓰면 칩 하나는 read 120 MB/s, write 22 MB/s에 머문다. 고급 명령은 셀 감지와 전송을 겹치고(cache), 여러 plane·die에 나눠 하고(multi-plane·interleaving), 긴 연산에 read를 끼워 넣고(suspend), 칩 밖 왕복을 없애고(copyback), 재시도를 줄여(read-retry 최적화) 이 차이를 메운다.

## 기본 명령과 지연 구성

ONFI 표준 명령 표에서 세 기본 명령은 두 cycle로 이루어진다. 첫 opcode, 주소, 두 번째 opcode를 보내면 칩이 busy 상태로 들어간다.

| 명령 | opcode | 칩 안에서 걸리는 시간 | 3D TLC 예 |
|---|---|---|---|
| Read | 00h → 30h | tR (셀 → page buffer) | 약 100 µs |
| Page Program | 80h → 10h | tPROG (page buffer → 셀) | 약 700 µs |
| Block Erase | 60h → D0h | tBERS (block 전체) | 약 3–5 ms |

- **범위**: 강의 기준으로 tR 50–100 µs, tPROG 700–1,000 µs, tBERS 3–5 ms다. 셀당 bit 수, 공정, 마이크로아키텍처에 따라 달라진다.
- **tR의 내부**: $t_R = N_{SENSE} \times (t_{PRE} + t_{EVAL} + t_{DISCH})$다. TLC는 한 page를 읽는 데 감지를 최대 3번 한다.
- **예**: 48단 3D TLC 칩의 기본값은 $\langle t_{PRE}, t_{EVAL}, t_{DISCH} \rangle = \langle 24, 5, 10 \rangle\ \mu s$라서 감지 한 번이 39 µs다. 같은 칩들의 평균 tR은 90 µs다.
- 감지 회로(precharge·evaluation·discharge)와 VREF의 뜻은 [[05-10_NAND_Flash]]에 있다.

컨트롤러 입장의 지연에는 칩 밖 단계가 더해진다.

$$t_{read} = (t_{CMD}) + t_R + t_{DMA} + t_{ECC,dec} + (t_{RND}), \qquad t_{prog} = (t_{RND}) + t_{ECC,enc} + (t_{CMD}) + t_{DMA} + t_{PROG}$$

**계산 예 1 — 기본 명령만 쓸 때** (강의 예시: 16 KiB page, 1 Gb/s I/O rate × 8핀, ECC 20 µs)

1. $t_{DMA} = 16\ KiB \times 8 / (8 \times 1\ Gb/s) \approx 16\ \mu s$.
2. read: $100 + 16 + 20 = 136\ \mu s$ → $16\ KiB / 136\ \mu s \approx 120\ MB/s$.
3. program: $20 + 16 + 700 = 736\ \mu s$ → $16\ KiB / 736\ \mu s \approx 22\ MB/s$.
4. 괄호 친 tCMD·tRND는 작아서 뺐다. 이 노트의 모든 계산은 이 값을 기준으로 한다.

| 기법 | 줄이거나 숨기는 항 | 필요한 것 |
|---|---|---|
| sub-page sensing, random data out | 작은 read의 tR·tDMA·tECC | 부분 감지 회로, 임의 offset 전송 |
| cache read | 앞 read의 tDMA·tECC | page buffer 하나 더 |
| cache program | 다음 page의 tDMA | page register와 cache register |
| multi-plane | tR·tPROG·tBERS를 plane 수로 나눔 | plane별 page buffer |
| die interleaving | 채널이 쉬는 시간 | die별 독립 실행 |
| suspend/resume | 앞선 program·erase 대기 | 중단한 데이터를 둘 buffer |
| copyback | 칩 밖 왕복(2 × tDMA)과 ECC | 칩 안 page register |
| read-retry 최적화 | 재시도의 tDMA·tECC·tR | CACHE READ, SET FEATURES |

<figure>
<svg viewBox="0 0 800 360" role="img" aria-label="세 개의 타임라인. 첫째, 연속 read 두 번에서 일반 PAGE READ는 B의 감지가 A의 전송 뒤에 시작하고, CACHE READ는 B의 감지가 A의 전송과 겹쳐 16 µs 일찍 끝난다. 둘째, 700 µs program 중 100 µs에 read가 오면 suspend 없이는 700 µs를 기다리고, suspend하면 약 100 µs에 끝나고 program은 800 µs로 늘어난다. 셋째, 같은 die에 두 page를 연달아 쓰면 1,432 µs, 두 die에 나눠 쓰면 732 µs가 걸린다">
<text x="16" y="22" font-size="10" font-weight="700" fill="var(--sub)">① 연속 read 2회 — 일반 PAGE READ와 CACHE READ (tR 100 · tDMA 16 · tECC 20 µs)</text>
<g font-size="10" text-anchor="end" fill="var(--fg)">
<text x="142" y="46">PAGE READ · A</text><text x="142" y="66">PAGE READ · B</text><text x="142" y="92">CACHE READ · A</text><text x="142" y="112">CACHE READ · B</text>
</g>
<g fill="var(--accent-soft)" stroke="var(--accent)">
<rect x="150" y="34" width="240" height="16" rx="4"/><rect x="428.4" y="54" width="240" height="16" rx="4"/>
<rect x="150" y="80" width="240" height="16" rx="4"/><rect x="390" y="100" width="240" height="16" rx="4"/>
</g>
<g fill="var(--cmp)" fill-opacity="0.35" stroke="var(--cmp)">
<rect x="390" y="34" width="38.4" height="16" rx="4"/><rect x="668.4" y="54" width="38.4" height="16" rx="4"/>
<rect x="390" y="80" width="38.4" height="16" rx="4"/><rect x="630" y="100" width="38.4" height="16" rx="4"/>
</g>
<g fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)">
<rect x="428.4" y="34" width="48" height="16" rx="4"/><rect x="706.8" y="54" width="48" height="16" rx="4"/>
<rect x="428.4" y="80" width="48" height="16" rx="4"/><rect x="668.4" y="100" width="48" height="16" rx="4"/>
</g>
<g font-size="9" text-anchor="middle" fill="var(--fg)">
<text x="270" y="46">tR</text><text x="409.2" y="46">DMA</text><text x="452.4" y="46">ECC</text>
<text x="548.4" y="66">tR</text><text x="687.6" y="66">DMA</text><text x="730.8" y="66">ECC</text>
<text x="270" y="92">tR</text><text x="409.2" y="92">DMA</text><text x="452.4" y="92">ECC</text>
<text x="510" y="112">tR</text><text x="649.2" y="112">DMA</text><text x="692.4" y="112">ECC</text>
</g>
<path d="M716.4 118 V126 M754.8 72 V126" fill="none" stroke="var(--sub)" stroke-dasharray="3 3"/>
<text x="735.6" y="138" text-anchor="middle" font-size="9" fill="var(--sub)">16 µs 단축</text>
<text x="16" y="158" font-size="10" font-weight="700" fill="var(--sub)">② program 진행 중 read 도착 (tPROG 700 · tR 100 µs, read는 100 µs 시점 도착)</text>
<g font-size="10" text-anchor="end" fill="var(--fg)"><text x="142" y="180">suspend 없음</text><text x="142" y="204">suspend 있음</text></g>
<g fill="var(--card)" stroke="var(--sub)">
<rect x="150" y="168" width="455" height="16" rx="4"/><rect x="150" y="192" width="65" height="16" rx="4"/><rect x="280" y="192" width="390" height="16" rx="4"/>
</g>
<g fill="var(--accent-soft)" stroke="var(--accent)"><rect x="605" y="168" width="65" height="16" rx="4"/><rect x="215" y="192" width="65" height="16" rx="4"/></g>
<g font-size="9" text-anchor="middle" fill="var(--fg)">
<text x="377.5" y="180">program (tPROG)</text><text x="637.5" y="180">read</text>
<text x="182.5" y="204">P</text><text x="247.5" y="204">read</text><text x="475" y="204">program 재개</text>
</g>
<path d="M215 164 V214" fill="none" stroke="var(--sub)" stroke-dasharray="3 3"/>
<g font-size="9" fill="var(--sub)"><text x="678" y="180">read 700 µs</text><text x="678" y="204">read ≈100 µs</text><text x="222" y="226">read 도착 (t = 100 µs)</text></g>
<text x="16" y="250" font-size="10" font-weight="700" fill="var(--sub)">③ program 2 page — 같은 die에 연달아 vs die 0·1 interleaving (tDMA 16 · tPROG 700 µs)</text>
<g font-size="10" text-anchor="end" fill="var(--fg)"><text x="142" y="272">같은 die 연달아</text><text x="142" y="296">die 0</text><text x="142" y="316">die 1</text></g>
<g fill="var(--cmp)" fill-opacity="0.35" stroke="var(--cmp)">
<rect x="150" y="260" width="6.4" height="16" rx="4"/><rect x="436.4" y="260" width="6.4" height="16" rx="4"/>
<rect x="150" y="284" width="6.4" height="16" rx="4"/><rect x="156.4" y="304" width="6.4" height="16" rx="4"/>
</g>
<g fill="var(--card)" stroke="var(--sub)">
<rect x="156.4" y="260" width="280" height="16" rx="4"/><rect x="442.8" y="260" width="280" height="16" rx="4"/>
<rect x="156.4" y="284" width="280" height="16" rx="4"/><rect x="162.8" y="304" width="280" height="16" rx="4"/>
</g>
<g font-size="9" text-anchor="middle" fill="var(--fg)">
<text x="296.4" y="272">tPROG</text><text x="582.8" y="272">tPROG</text><text x="296.4" y="296">tPROG</text><text x="302.8" y="316">tPROG</text>
</g>
<g font-size="9" fill="var(--sub)"><text x="730" y="272">1,432 µs</text><text x="450" y="316">732 µs, 채널은 DMA 구간만 점유</text></g>
<g font-size="9" fill="var(--fg)">
<rect x="150" y="338" width="14" height="10" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="168" y="347">tR (셀 감지)</text>
<rect x="250" y="338" width="14" height="10" rx="4" fill="var(--cmp)" fill-opacity="0.35" stroke="var(--cmp)"/><text x="268" y="347">tDMA (채널 전송)</text>
<rect x="370" y="338" width="14" height="10" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/><text x="388" y="347">tECC (ECC 복호)</text>
<rect x="490" y="338" width="14" height="10" rx="4" fill="var(--card)" stroke="var(--sub)"/><text x="508" y="347">tPROG · program</text>
</g>
</svg>
<figcaption class="figcap">그림 — 세 명령의 타임라인. ①은 감지와 전송 겹치기, ②는 긴 program에 read 끼워 넣기, ③은 채널 하나를 두 die가 번갈아 쓰기다(패널마다 시간 눈금이 다르다).</figcaption>
</figure>

## Sub-page sensing과 random data out

파일시스템의 최소 I/O 단위는 4 KiB인데 page는 16 KiB다. 4 KiB만 필요해도 page 전체를 감지·전송·복호하면 12 KiB만큼 지연과 대역폭을 버린다.

- **sub-page sensing**: 필요한 부분만 감지해 tR 자체를 줄이는 칩 내부 최적화다. 강의는 Micron의 SNAP READ를 예로 든다.
- **random data out(RDO)**: page buffer에서 임의 offset·크기만 내보낸다. 전송량과 복호 대상이 줄어 tDMA와 tECC가 준다.
- ONFI에서는 Change Read Column(05h → E0h)으로 page register 안의 읽기 시작 위치를 바꾼다.

**계산 예 2 — 4 KiB만 꺼낼 때**

1. RDO로 전송: $t_{DMA} = 16 \times 4/16 = 4\ \mu s$.
2. 예: ECC 시간이 데이터 양에 비례한다고 보면 $t_{ECC} = 20 \times 4/16 = 5\ \mu s$.
3. read 지연: $100 + 4 + 5 = 109\ \mu s$. 136 µs보다 약 20% 짧다.
4. 채널 하나가 낼 수 있는 4 KiB read 수는 16 KiB 전송 기준의 4배가 된다. random read에서 채널이 병목이 되는 시점이 그만큼 늦어진다.

## Cache read — 감지와 전송 겹치기

기본 PAGE READ에서는 B의 감지가 A의 데이터 전송이 끝난 뒤에야 시작한다. 이때 겹치는 것은 A의 ECC 복호와 B의 감지뿐이다(그림 ①).

- **동작 순서**: PAGE READ(A) → A를 page buffer 1로 감지 → CACHE READ(B) → B를 page buffer 2로 감지하는 동안 A를 내보낸다.
- **필요한 하드웨어**: on-chip page buffer가 하나 더 필요하다. 두 번째 buffer가 파이프라인 단계 사이의 레지스터 구실을 한다.
- **ONFI 명령**: Read Cache Sequential(31h), Read Cache Random(00h → 31h), Read Cache End(3Fh)가 있다. 초기 칩은 바로 다음 page만 지원했지만, 이후 제조사들이 임의 page의 연속 read로 넓혔다.
- **이득의 성격**: read 하나의 순수 지연은 그대로다. 뒤 요청이 앞 요청에 막혀 기다리는 시간이 줄어 처리량과 실효 지연이 좋아진다.

같은 die에 read N개를 연속으로 낼 때(tR ≥ tDMA 가정):

$$T_{page} = N(t_R + t_{DMA}) + t_{ECC}, \qquad T_{cache} = N \cdot t_R + t_{DMA} + t_{ECC}$$

**계산 예 3 — 연속 read 4개**

1. 일반: $4 \times (100 + 16) + 20 = 484\ \mu s$ → $64\ KiB / 484\ \mu s \approx 135\ MB/s$.
2. cache read: $4 \times 100 + 16 + 20 = 436\ \mu s$ → $\approx 150\ MB/s$. 약 10% 빠르다.
3. 예: 인터페이스가 느려 tDMA가 41 µs(16 KiB를 400 MB/s로 전송)라면 일반 $4 \times 141 + 20 = 584\ \mu s$, cache $400 + 41 + 20 = 461\ \mu s$로 약 21% 빠르다.
4. 이득은 $(N-1) \cdot t_{DMA}$로, 전송이 감지에 비해 길수록 커진다. 반대로 $t_{DMA} > t_R$이면 채널이 병목이 되어 한 cycle이 $t_{DMA}$로 정해진다.

## Cache program — 전송을 앞 program 뒤에 숨기기

- **정의(ONFI Page Cache Program, 80h → 15h)**: 한 page를 셀에 program하는 동안 다음 page 데이터를 page register로 받는다. 마지막 page는 10h로 끝내거나 15h로 끝낸다.
- **마지막 tPROG가 길다**: 캐시 동작의 마지막 tPROG에는 앞 page의 program 마무리가 포함되어 평소보다 길 수 있다.
- **상태 bit가 둘**: 칩은 "다음 명령을 받을 수 있다"(RDY)와 "셀 동작까지 다 끝났다"(ARDY)를 따로 알린다. 15h로 끝내면 RDY는 짧은 tPCBSY 뒤에, ARDY는 tPROG 뒤에 올라간다.

같은 plane에 page N개를 쓸 때(tPROG ≥ tDMA 가정):

$$T_{prog} = N(t_{DMA} + t_{PROG}), \qquad T_{cache\,prog} = t_{DMA} + N \cdot t_{PROG}$$

**계산 예 4 — page 4개**

1. 일반: $4 \times (16 + 700) = 2{,}864\ \mu s$.
2. cache program: $16 + 4 \times 700 = 2{,}816\ \mu s$. 약 1.7%만 줄어든다.
3. tPROG가 tDMA의 40배가 넘으면 전송을 숨겨도 남는 게 거의 없다. write 처리량은 셀 쪽이 막고 있으므로, 실제 이득은 아래의 multi-plane과 die interleaving에서 나온다.

## Multi-plane — 같은 offset을 여러 plane에서 동시에

한 die의 plane들은 row/column decoder와 WL을 공유한다. target WL에 VREF(또는 VPROG)를, 나머지 WL에 VPASS를 걸면 모든 plane의 같은 위치 셀에 같은 전압이 걸린다.

- **기회**: plane마다 page buffer가 따로 있어서 감지·program·erase를 plane 수만큼 한 번에 할 수 있다.
- **제약**: 같은 종류의 연산이어야 하고 page offset이 같아야 한다. ONFI는 plane 주소 bit를 뺀 block 주소 bit도 같아야 하는 제약을 parameter page로 알리며, 이 제약은 read·program·erase·copyback program 모두에 적용된다.
- **ONFI 명령**: Multi-plane read는 00h → 32h를 반복한 뒤 마지막에 00h → 30h, program은 80h → 11h를 반복한 뒤 80h → 10h, erase는 60h → D1h를 반복한 뒤 60h → D0h를 쓴다. plane 사이의 busy 시간(tPLRBSY·tPLPBSY·tPLEBSY)은 짧다.

**계산 예 5 — multi-plane program** (plane마다 ECC encode와 전송을 따로 한다)

1. 연산당 지연: $N_{pl} \times (t_{ECC} + t_{DMA}) + t_{PROG}$.
2. 1 plane: 736 µs, $16\ KiB / 736\ \mu s \approx 22.3\ MB/s$.
3. 2 plane: $2 \times 36 + 700 = 772\ \mu s$, $32\ KiB / 772\ \mu s \approx 42.4\ MB/s$(1.9배).
4. 4 plane: $4 \times 36 + 700 = 844\ \mu s$, $64\ KiB / 844\ \mu s \approx 77.6\ MB/s$(3.5배).
5. 처리량은 plane 수에 거의 비례하지만 연산 하나의 지연은 plane당 36 µs씩 늘어난다.

**계산 예 6 — multi-plane read**

1. 2 plane: $t_R + 2 t_{DMA} + t_{ECC} = 100 + 32 + 20 = 152\ \mu s$, $32\ KiB / 152\ \mu s \approx 216\ MB/s$(1 plane의 1.8배).
2. cache read를 같이 쓰면 한 cycle이 $\max(t_R, 2 t_{DMA}) = 100\ \mu s$가 되어 약 328 MB/s다.
3. ONFI는 read cache와 multi-plane read를 함께 쓸 수 있는지를 parameter page로 따로 알린다. multi-plane copyback read에는 read cache를 쓰면 안 된다.

### FTL이 맞춰 줘야 이득이 난다

- **쓰기 배치**: write buffer에 plane 수만큼 page를 모았다가 모든 plane의 같은 offset에 한 번에 내린다. 그러려면 모든 plane의 write point가 항상 같아야 한다.
- **GC가 offset을 깨뜨린다**: plane마다 따로 greedy GC를 하면 victim 위치와 valid page 수가 plane마다 달라 write point가 어긋난다. 강의는 plane들을 묶은 superblock 단위로 GC해 offset을 계속 맞추는 방법을 보인다(GC 자체는 [[16-03_FTL_Address_Translation_GC]]).
- **비용 차이의 예(강의)**: valid page 4개를 2-plane에서 옮길 때 offset이 맞으면 multi-plane read 2번 + multi-plane write 2번이다. 어긋나면 single-plane read 4번 + multi-plane write 1번 + single-plane write 2번이다.

**계산 예 7 — offset이 어긋난 GC 복사의 값** (예: 한 die에서 순서대로 실행, 전송·ECC 무시)

1. 맞을 때: $2 \times 100 + 2 \times 700 = 1{,}600\ \mu s$.
2. 어긋날 때: $4 \times 100 + 700 + 2 \times 700 = 2{,}500\ \mu s$.
3. 같은 일에 56% 더 걸리고, write point가 계속 어긋난 상태로 남아 이후 쓰기도 multi-plane을 못 쓴다.

## Die interleaving — 채널 하나를 여러 die가 번갈아 쓰기

- **표준 근거**: ONFI의 LUN(die)은 명령을 독립 실행하는 최소 단위다. LUN 0에서 Page Program을 시작하고 끝나기 전에 LUN 1에서 Read를 시작해도 된다.
- **공유하는 것은 버스뿐**: 같은 채널의 die들은 명령·주소·데이터 전송 동안만 채널을 쓴다. 셀 동작(tR·tPROG·tBERS) 동안 채널은 비어 있어 다른 die가 쓸 수 있다.
- **way와 die**: 같은 채널에 칩(way)이 여럿이면 CE 신호로 칩을 고르고, 한 칩 안에서는 LUN 주소로 die를 고른다. 어느 쪽이든 "채널을 공유하는 독립 실행 단위"라서 아래 계산을 똑같이 따른다.

**계산 예 8 — program 4 page** (그림 ③은 2 page 경우)

1. 한 die에 연달아: $4 \times (16 + 700) = 2{,}864\ \mu s$.
2. 채널을 공유하는 die 4개에 하나씩: 전송이 16 µs 간격으로 이어지고 마지막 die가 $4 \times 16 = 64\ \mu s$에 program을 시작한다. 끝나는 시각은 $64 + 700 = 764\ \mu s$로 3.75배 빠르다.
3. 채널이 꽉 차는 die 수: program은 한 die가 $16 + 700 = 716\ \mu s$마다 채널을 16 µs만 쓰므로 $716/16 \approx 44$개까지 늘려도 채널이 버틴다.

**계산 예 9 — read는 채널이 먼저 찬다**

1. cache read를 쓰는 die 하나는 100 µs마다 16 µs씩 채널을 쓴다. $100/16 \approx 6$개 die면 채널이 꽉 찬다.
2. 2-plane read라면 100 µs마다 32 µs를 쓰므로 약 3개 die로 채널이 찬다.
3. 같은 채널의 두 die에 read를 동시에 내면 감지는 0–100 µs에 함께 끝나지만, 두 번째 전송은 100–116 µs의 첫 전송을 기다려 116–132 µs에 한다. 다른 채널이면 둘 다 116 µs에 끝난다.
4. 그래서 read가 많은 부하에서는 die 수보다 채널 수와 데이터 배치(같은 채널에 몰리지 않게)가 처리량을 정한다. 채널 충돌을 줄이는 SSD 안 스케줄링은 [[16-09_Cross_Layer_NVMe]]에서 다룬다.

## Program/erase suspend–resume — 긴 연산에 read 끼워 넣기

- **read를 우선하는 이유**: write는 buffer에 받자마자 완료를 돌려줄 수 있지만, read는 데이터가 칩에서 실제로 나와야 끝난다.
- **비대칭의 크기**: TLC에서 tR 100 µs, tPROG 700 µs, tBERS 5 ms다. 한 WL의 page를 모두 한 번에 program하는 칩이면 실제 program은 2,100 µs라서, 칩 수준 read 지연의 최악값이 최선값의 50배까지 커진다.
- **동작**: read가 도착하면 진행 중인 program이나 erase를 멈추고 read를 처리한 뒤 이어서 한다(그림 ②).
- **표준 여부**: ONFI 5.0 표준 명령 표에는 suspend·resume 명령이 없다. 쓰려면 제품 데이터시트의 명령을 따른다.

**계산 예 10 — 얼마나 줄어드나** (suspend 진입·재개 지연은 0으로 둔 칩 수준 계산)

1. program 700 µs의 100 µs 시점에 read 도착: suspend 없이 $600 + 100 = 700\ \mu s$, suspend하면 약 100 µs다. program은 800 µs에 끝나 100 µs 늦어진다.
2. erase 5 ms의 1 ms 시점에 read 도착: suspend 없이 $4{,}000 + 136 = 4{,}136\ \mu s$, suspend하면 136 µs로 약 30배 짧다.
3. 한 번에 2,100 µs program 시작 직후 read 도착: $2{,}100 + 100 = 2{,}200\ \mu s$ 대 100 µs로 22배다.
4. 실제로는 suspend 진입 지연 $t_{sus}$와 재개 지연이 read와 program 양쪽에 더해진다. 이 값이 tR에 견줄 만큼 크면 이득이 줄어든다.

| 대가 | 내용 |
|---|---|
| buffer | program할 데이터를 멈춘 동안 들고 있을 page buffer가 더 필요하다 |
| 스케줄링 | read가 계속 오면 program·erase가 끝없이 밀린다 |
| write 쪽 연쇄 | program이 밀리면 write buffer가 차서 결국 호스트 write가 막힌다 |
| endurance | 강의는 suspend가 셀 수명에 나쁜 영향을 준다고 적는다 |

- **정책 선택지**: 연산 하나당 suspend 횟수나 누적 지연에 상한을 두고, write buffer 여유가 적으면 suspend를 끈다. GC erase는 호스트 요청보다 덜 급하므로 suspend 대상으로 삼기 쉽다([[16-04_GC_Optimizations]]).

## Copyback — 칩 밖으로 나가지 않는 page 복사

- **정의(ONFI)**: Copyback Read(00h → 35h)로 한 page를 읽고 Copyback Program(85h → 10h)으로 같은 LUN의 다른 위치에 쓴다. read와 program이 page register 하나를 같이 쓴다.
- **위치 제약**: multi-plane이 아닌 copyback은 read와 program의 plane 주소가 같아야 한다. 홀수 page는 홀수 page로, 짝수 page는 짝수 page로만 옮겨야 하는 제약이 있을 수 있다.
- **중간에 손대기**: 읽은 데이터를 호스트가 내보내 볼 수 있고(Change Read Column), program 전에 일부를 고칠 수도 있다(Change Write Column).
- **쓰임**: GC의 valid page 이동과 refresh처럼 내용은 그대로 두고 위치만 바꾸는 작업이다.

**계산 예 11 — GC에서 valid page 하나 옮기기**

1. 컨트롤러 경유: $t_R + t_{DMA} + t_{ECC,dec} + t_{ECC,enc} + t_{DMA} + t_{PROG} = 100 + 16 + 20 + 20 + 16 + 700 = 872\ \mu s$. 채널은 32 µs 점유한다.
2. copyback: $t_R + t_{PROG} = 800\ \mu s$. 채널은 명령·주소만 쓴다.
3. page 하나에서 72 µs(약 8%)와 채널 32 µs를 아낀다. 예: victim block 하나에 valid page가 100개면 채널 시간 3.2 ms를 호스트 read에 돌려줄 수 있다.

**대가 — 오류가 ECC를 거치지 않고 복사된다**

- copyback은 데이터를 컨트롤러의 ECC 엔진에 보내지 않는다. 읽을 때 생긴 bit 오류가 고쳐지지 않은 채 새 page에 program되는데, Cai 외 서베이는 이를 program error의 주요 원인 둘 중 하나로 꼽는다.
- 예: RBER $10^{-3}$, 1 KiB codeword(8,192 bit)면 한 번 읽을 때 오류가 약 8.2개 생긴다. 복사마다 오류가 고정되어 더해진다고 단순화하면, $k$번 복사한 page를 읽을 때 오류는 약 $8.2(k+1)$개다.
- 정정 능력이 codeword당 72 bit라면 $8.2(k+1) \le 72$에서 $k \le 7$이다. 연속 copyback 횟수에 상한을 두거나, 데이터를 한 번 내보내 ECC로 검사한 뒤 오류가 적을 때만 copyback으로 쓰는 방식이 이 때문에 나온다.
- 검사 후 copyback은 tDMA + tECC(36 µs)를 다시 쓰지만 write 쪽 전송과 encode는 여전히 아낀다. 오류 원인과 ECC는 [[16-08_NAND_Reliability_ECC]]에서 다룬다.

## Read-retry와 설정 변경 명령

retention loss, P/E 마모, read disturb로 셀의 VTH 분포가 움직이면 기본 VREF로 읽은 page의 오류가 ECC 정정 능력을 넘는다. 이때 컨트롤러는 VREF를 조금씩 바꿔 같은 page를 다시 읽는다.

- **절차**: 제조사가 정해 둔 VREF 값 묶음을 차례로 시도한다. ECC가 성공하거나, 준비된 값을 다 써도 실패할 때까지 반복한다.
- **설정을 바꾸는 표준 명령**: ONFI의 Set Features(EFh)는 칩의 feature 설정을 바꾸고, LUN Set Features(D5h)는 지정한 LUN의 설정만 바꾼다. ONFI 5.0 표준 명령 표에 read-retry 전용 명령은 없다.
- **지연 식**: $t_{READ} = t_R + t_{DMA} + t_{ECC} + t_{RETRY}$이고, retry가 $N_{RR}$번이면 $t_{RETRY} = N_{RR}(t_R + t_{DMA} + t_{ECC})$다. read 지연이 retry 횟수에 비례해 늘어난다.
- **얼마나 자주(3D TLC 칩 160개 측정)**: P/E 2K, retention 1년에서 평균 19.9번 retry해 $t_{READ}$가 평균 21배가 된다. P/E 0, retention 6개월에서도 read의 54.4%가 7번 이상 retry한다.
- **횟수 줄이기의 한계**: 최적 VREF를 예측해 횟수를 줄이는 기존 기법도 오래 쓴 SSD에서는 read마다 최소 3번 retry한다. retention에 따른 최적 VREF 변화와 이를 학습하는 방법은 [[16-08_NAND_Reliability_ECC]]에 있다.

### PR²와 AR² — retry 한 번의 시간을 줄이기

- **PR²(Pipelined Read-Retry)**: 각 retry 단계는 사실상 일반 page read라서 CACHE READ로 겹칠 수 있다. 현재 단계의 tR이 끝나자마자 다음 단계 감지를 시작하므로 $t_{RETRY} = N_{RR} \cdot t_R + t_{DMA} + t_{ECC}$가 된다.
- **PR²의 대가**: 성공한 뒤에도 다음 단계 하나가 이미 시작되어 있다. ECC가 성공하는 즉시 RESET 명령으로 끊으며, read 동작 중 reset은 약 5 µs다.
- **AR²(Adaptive Read-Retry)**: 마지막 retry 단계는 최적에 가까운 VREF로 읽어 ECC 여유가 크다(강의 예시: 오류 23개, 정정 능력 72개). 이 여유를 써서 모든 단계의 tPRE를 줄여 tR을 짧게 한다.
- **AR²의 동작**: block의 P/E cycle과 retention age로 미리 측정해 둔 표에서 tPRE를 찾고, SET FEATURE로 칩에 설정한 뒤 retry를 돌리고, 끝나면 기본값으로 돌린다. 표는 36개 조건에 칩당 144 B다.

$$t_{RETRY}^{AR^2} = t_{SET} + \rho \cdot N_{RR} \cdot t_R + t_{DMA} + t_{ECC} \qquad (0 < \rho \le 1,\ t_{SET} < 1\ \mu s)$$

**계산 예 12 — retry 8번이 필요한 read** (논문의 칩 값: tR 평균 90 µs, tDMA 16 µs, tECC 20 µs)

1. 기본: $t_{READ} = 126 + 8 \times 126 = 1{,}134\ \mu s$.
2. PR²: $126 + (8 \times 90 + 36) = 882\ \mu s$로 22% 짧다. retry 한 단계로 보면 $36/126 \approx 28.6\%$가 줄어, 논문이 보고한 28.5%와 맞는다.
3. AR²(예: $\rho = 0.75$, $t_{SET} = 1\ \mu s$): $126 + (1 + 0.75 \times 8 \times 90 + 36) = 703\ \mu s$로 기본보다 38% 짧다.
4. 같은 식에 평균 19.9번을 넣으면 기본은 $126 \times 20.9 \approx 2{,}633\ \mu s$다. retry 횟수를 줄이는 기법과 단계 시간을 줄이는 기법은 서로 다른 항을 깎으므로 함께 쓸 수 있다.

## 설계 선택지와 대가

| 기법 | 예시 계산의 이득 | 쓸 수 있는 조건 | 치르는 것 |
|---|---|---|---|
| RDO | 4 KiB read 136 → 109 µs | 요청이 page보다 작다 | 감지 시간은 그대로다 |
| cache read | 연속 read 4개 10–21% 단축 | 같은 die에 연속 read가 있다 | page buffer 하나 |
| cache program | page 4개 1.7% 단축 | tDMA가 tPROG에 비해 크다 | 마지막 tPROG가 길어진다 |
| multi-plane | 처리량이 plane 수에 거의 비례한다 | 같은 연산, 같은 offset | 연산당 지연 증가, FTL 배치 제약 |
| die interleaving | program 4 die 3.75배 | 채널에 빈 시간이 있다 | read는 채널 충돌이 빨리 온다 |
| suspend/resume | read 대기 7–30배 단축 | 진입 지연이 tR보다 작다 | write 지연, endurance, 스케줄링 |
| copyback | page당 72 µs, 채널 32 µs 절약 | 같은 plane, 홀짝 제약 | ECC를 거치지 않아 오류가 쌓인다 |
| PR²·AR² | retry 8번 read 22–38% 단축 | CACHE READ, SET FEATURES 지원 | 추측 실행 한 단계, 조건별 측정 표 |

- **누가 고르나**: 어떤 명령을 언제 쓸지는 FTL의 transaction scheduler가 칩별 queue(호스트 read·write, GC read·write)를 보고 정한다. multi-plane은 같은 offset의 요청이 모여 있어야, die interleaving은 요청이 여러 die에 퍼져 있어야 쓸 수 있다.
- **계층마다 다른 병목**: write는 셀(tPROG)이 막으니 multi-plane·interleaving이, read는 채널이 먼저 막히니 RDO·채널 분산이, 지연 꼬리는 비대칭이 만드니 suspend가 듣는다. 어느 병목에 서 있는지는 [[16-01_SSD_Organization]]의 병렬성 계산으로 먼저 확인한다.

## 대표 연구 — PR²·AR² (Park 외, ASPLOS 2021)

- **문제**: 3D NAND와 다중 bit 셀 때문에 read-retry가 흔해졌고, read 지연이 retry 횟수에 비례해 늘어난다. 실제 칩 160개에서 P/E 2K, retention 1년이면 평균 19.9번 retry로 read가 21배 느려진다.
- **기존 한계**: 최적 VREF를 예측해 retry 횟수를 줄이는 기법은 VTH가 빠르고 크게 변해서 retry를 없애지 못한다. 오래 쓴 SSD에서는 read마다 최소 3번이 남는다.
- **아이디어**: 횟수 대신 retry 한 단계의 시간을 줄인다. PR²는 CACHE READ로 단계를 겹치고, AR²는 마지막 단계의 큰 ECC 여유를 이용해 SET FEATURE로 tPRE를 줄인다.
- **결과**: 고성능 SSD 기준선 대비 응답 시간을 최대 50.8%(평균 35.2%), 최신 연구 기준선 대비 최대 31.5%(평균 17%) 줄였다. 칩은 바꾸지 않고 컨트롤러·펌웨어만 조금 고친다.

## 출처
- ETH Zürich, P&S Understanding and Designing Modern Storage Systems (Spring 2026) 모듈 7 — SSD Performance & Advanced NAND Flash Commands
- ETH Zürich, P&S Understanding and Designing Modern Storage Systems (Spring 2026) 모듈 2 — Basics of NAND Flash-Based SSDs
- ETH Zürich, P&S Understanding and Designing Modern Storage Systems (Spring 2026) 모듈 9 — Flash Memory and Solid-State Drives
- ETH Zürich, Computer Architecture (Fall 2026) L20 — Flash Memory and Solid-State Drives I
- ETH Zürich, Computer Architecture (Fall 2026) L21 — Flash Memory and Solid-State Drives II
- ONFI, Open NAND Flash Interface Specification Revision 5.0 (2021) — 5.1 Command Set, 5.17 Page Cache Program, 5.18 Copyback, 5.29 Set Features, 6장 Multi-plane Operations
- Yu Cai, Saugata Ghose, Erich F. Haratsch, Yixin Luo, Onur Mutlu, "Error Characterization, Mitigation, and Recovery in Flash-Memory-Based Solid-State Drives", Proceedings of the IEEE 2017
- Jisung Park, Myungsuk Kim, Myoungjun Chun, Lois Orosa, Jihong Kim, Onur Mutlu, "Reducing Solid-State Drive Read Latency by Optimizing Read-Retry", ASPLOS 2021
- Jian Huang, Anirudh Badam, Laura Caulfield, Suman Nath, Sudipta Sengupta, Bikash Sharma, Moinuddin K. Qureshi, "FlashBlox: Achieving Both Performance Isolation and Uniform Lifetime for Virtualized SSDs", FAST 2017 — plane 병렬성의 제약

## TODO(검증 필요)
- MQSim에서 cache read와 multi-plane 명령을 켜고 끈 네 조합으로 sequential read·write를 돌려 계산 예 3·5·6의 비율이 나오는지 확인한다.
- 같은 시뮬레이터에서 read 비율이 높은 trace에 program/erase suspend를 켜고, read의 99번째 백분위 지연과 write 평균 지연이 각각 얼마나 바뀌는지 잰다.
- copyback만으로 GC를 돌리는 간단한 모델을 만들어 RBER를 바꿔 가며 몇 번째 복사에서 ECC 정정 능력을 넘는지 보고, 계산 예의 $k \le 7$과 비교한다.
