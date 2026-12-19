---
id: 16-12_Storage_IO_Stack
title: 저장 시스템 소프트웨어 — I/O 스택·journaling·LFS·F2FS
type: concept
domain: [storage]
status: draft
related: ["05-12_Storage_Systems_RAID", "05-13_SSD_File_Systems", "16-09_Cross_Layer_NVMe", "16-03_FTL_Address_Translation_GC", "16-04_GC_Optimizations", "16-05_Mapping_Cache", "16-06_Mapping_Advanced", "05-09_Persistent_Memory", "09-02_PCIe", "06-01_Interrupts_Exceptions", "07-04_GPU_Storage"]
source: ["Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-devices.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-implementation.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-journaling.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-lfs.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-ssd.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/2209.05566.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2018_F2FS에서_NVM_기반.pdf", "https://www.usenix.org/conference/fast15/technical-sessions/presentation/lee", "https://docs.kernel.org/block/blk-mq.html"]
---

# 저장 시스템 소프트웨어 — I/O 스택·journaling·LFS·F2FS

응용의 `read()` 하나는 시스템 콜, page cache, 파일시스템, block layer, NVMe driver를 지나 SSD의 FTL과 NAND에 닿는다. 각 층이 지연과 쓰기량을 보태고, 파일시스템의 crash consistency 방식(journaling·log-structured)이 SSD 안 FTL의 log 구조와 겹치므로 층을 함께 봐야 한다.

## 읽기 한 번이 지나는 층

<figure>
<svg viewBox="0 0 800 456" role="img" aria-label="응용에서 SSD NAND까지 I/O 스택의 층과 4 KiB 읽기의 단계별 예시 지연, 완료 경로">
<defs><marker id="ios1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="450" y="14" font-size="9.5" fill="var(--sub)">단계별 지연 — 4 KiB 무작위 읽기, "예"는 가정값</text>
<rect x="60" y="24" width="360" height="38" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="60" y="74" width="360" height="38" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="60" y="124" width="360" height="38" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<rect x="60" y="174" width="360" height="38" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="60" y="224" width="360" height="38" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="60" y="274" width="360" height="38" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="60" y="324" width="360" height="38" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="60" y="374" width="360" height="64" rx="5" fill="var(--cmp)" fill-opacity="0.2" stroke="var(--cmp)"/>
<g font-size="11" font-weight="700" fill="var(--fg)">
  <text x="76" y="40">응용</text>
  <text x="76" y="90">시스템 콜 · VFS</text>
  <text x="76" y="140">page cache</text>
  <text x="76" y="190">파일시스템 (ext4 · F2FS)</text>
  <text x="76" y="240">block layer (blk-mq)</text>
  <text x="76" y="290">NVMe driver</text>
  <text x="76" y="340">PCIe</text>
  <text x="76" y="390">SSD</text>
</g>
<g font-size="9.5" fill="var(--sub)">
  <text x="76" y="55">read() · write() · fsync()</text>
  <text x="76" y="105">file descriptor → inode, 권한 확인</text>
  <text x="76" y="155">4 KiB page 단위 캐시, dirty page는 나중에 writeback</text>
  <text x="76" y="205">file offset → 논리 block 주소, journal·log 기록</text>
  <text x="76" y="255">CPU별 software queue → hardware queue, tag 할당</text>
  <text x="76" y="305">SQ entry 기록 · doorbell, CQ 처리</text>
  <text x="76" y="355">command fetch · data DMA · MSI-X interrupt</text>
</g>
<g fill="none" stroke="var(--sub)" stroke-width="1.2">
  <path d="M240 62 V73" marker-end="url(#ios1)"/>
  <path d="M240 112 V123" marker-end="url(#ios1)"/>
  <path d="M240 162 V173" marker-end="url(#ios1)"/>
  <path d="M240 212 V223" marker-end="url(#ios1)"/>
  <path d="M240 262 V273" marker-end="url(#ios1)"/>
  <path d="M240 312 V323" marker-end="url(#ios1)"/>
  <path d="M240 362 V373" marker-end="url(#ios1)"/>
  <path d="M176 413 H187" marker-end="url(#ios1)"/>
  <path d="M284 413 H295" marker-end="url(#ios1)"/>
  <path d="M36 436 V32" marker-end="url(#ios1)"/>
</g>
<g stroke="var(--line-2)" stroke-dasharray="4 3">
  <path d="M50 68 H430"/>
  <path d="M50 368 H430"/>
</g>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="72" y="396" width="104" height="34" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="124" y="410">controller</text><text x="124" y="424">FTL · ECC</text>
  <rect x="188" y="396" width="96" height="34" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="236" y="410">channel</text><text x="236" y="424">1.2 GB/s</text>
  <rect x="296" y="396" width="112" height="34" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="352" y="410">NAND die</text><text x="352" y="424">page 읽기 tR</text>
</g>
<text x="26" y="230" font-size="9" text-anchor="middle" fill="var(--sub)" transform="rotate(-90 26 230)">완료: CQ → interrupt → page cache 채움 → 사용자 복사</text>
<g font-size="10" fill="var(--fg)">
  <text x="450" y="47">read(fd, buf, 4096)</text>
  <text x="450" y="97">예: 약 1 µs</text>
  <text x="450" y="147">miss 조회 예: 0.5 µs · hit면 복사 후 끝(예: 약 2.5 µs)</text>
  <text x="450" y="197">예: 약 1 µs (metadata 캐시 hit)</text>
  <text x="450" y="247">예: 약 1 µs</text>
  <text x="450" y="297">제출 예: 1 µs · 완료 interrupt 예: 5 µs</text>
  <text x="450" y="347">4 KiB ÷ 8 GB/s = 약 0.5 µs</text>
  <text x="450" y="400">FTL 조회 예: 2 µs · tR 60 µs</text>
  <text x="450" y="416">channel 3.4 µs · ECC 예: 2 µs</text>
</g>
<g font-size="9" fill="var(--sub)">
  <text x="450" y="71">user / kernel 경계</text>
  <text x="450" y="371">host / device 경계</text>
</g>
</svg>
<figcaption class="figcap">그림 — 요청은 위에서 아래로 내려가고 완료는 왼쪽 경로로 올라온다. page cache hit면 page cache 층에서 끝나고, miss면 NAND 읽기 tR이 전체 지연의 대부분을 차지한다(tR·channel·PCIe 값은 Flash-Cosmos 예시 SSD 구성, 나머지는 가정값)</figcaption>
</figure>

- **시스템 콜·VFS**: 커널로 들어가 file descriptor에서 열린 파일과 inode를 찾고 권한을 확인한다. 파일을 처음 열 때는 경로의 디렉터리마다 inode와 디렉터리 데이터를 읽어야 하므로 이 단계에서도 I/O가 날 수 있다(OSTEP 40장).
- **page cache**: 현대 OS는 가상 메모리 page와 파일 page를 하나의 page cache로 합쳐 메모리를 동적으로 나눈다. 읽기는 hit면 I/O 없이 끝나고, 쓰기는 dirty page로 남겨 두었다가 묶어서 내린다.
- **파일시스템**: file offset을 inode·extent로 논리 block 주소(LBA)로 바꾸고, 필요한 metadata 갱신을 journal이나 log에 기록한다. 이 층이 장치 쪽 쓰기량을 정한다(아래 journaling·LFS 절).
- **block layer**: 파일시스템과 응용은 장치 종류를 모른 채 generic block 요청만 낸다. Linux blk-mq는 CPU별 software staging queue와 장치 쪽 hardware dispatch queue를 두어 공유 lock을 없앴다([blk-mq 문서](https://docs.kernel.org/block/blk-mq.html)).
	- hardware queue 수는 장치·driver가 지원하는 hardware context 수로 정해지고 core 수를 넘지 않는다. 요청마다 queue 크기 범위의 정수 tag를 붙여, 완료 때 tag로 바로 요청을 찾는다.
	- scheduler를 붙이지 않고 병합도 필요 없으면 요청은 software queue를 건너 hardware queue로 바로 간다. 회전 디스크 시절의 seek 최소화 재정렬은 SSD에서 의미가 작다.
- **NVMe driver**: 요청을 submission queue(SQ) entry로 적고 doorbell register를 써서 장치에 알린다. 장치는 끝나면 completion queue(CQ)에 entry를 쓰고 interrupt를 건다.
	- queue 구조와 장치 안 스케줄링은 [[16-09_Cross_Layer_NVMe]], 그 아래 링크는 [[09-02_PCIe]]에서 다룬다.
- **SSD**: controller가 command를 가져와 FTL로 LPA를 PPA로 바꾸고, die에 읽기를 걸어 channel로 받은 뒤 ECC를 풀어 DMA로 host 메모리에 쓴다. mapping table이 DRAM에 다 안 들어가면 FTL 조회 자체가 flash 읽기를 부른다([[16-05_Mapping_Cache]]).
- **interrupt vs polling**: interrupt는 CPU가 기다리는 동안 다른 일을 하게 하지만, 장치가 빠르면 interrupt 처리와 context switch 비용이 더 크다. OSTEP은 빠른 장치에는 polling, 느린 장치에는 interrupt, 그 사이에는 잠깐 poll한 뒤 interrupt로 넘어가는 혼합 방식을 제시한다([[06-01_Interrupts_Exceptions]]).

### 계산 예 — 4 KiB 무작위 읽기의 지연 분해

전제: tR 60 µs, channel 1.2 GB/s, PCIe Gen4 x4 8 GB/s(Flash-Cosmos 예시 SSD). 소프트웨어 단계와 FTL·ECC는 예시 가정값이다.

| 단계 | 지연 | 근거 |
|---|---|---|
| 시스템 콜·VFS | 1 µs | 예: 가정 |
| page cache 조회(miss) | 0.5 µs | 예: 가정 |
| 파일시스템 block mapping | 1 µs | 예: metadata 캐시 hit 가정 |
| block layer | 1 µs | 예: 가정 |
| NVMe 제출(SQ·doorbell) | 1 µs | 예: 가정 |
| FTL 조회 | 2 µs | 예: mapping 캐시 hit 가정 |
| NAND page 읽기 | 60 µs | 예시 SSD의 tR |
| channel 전송 | $4096/(1.2\times10^9)=3.4$ µs | channel 1.2 GB/s |
| ECC decode | 2 µs | 예: 가정 |
| PCIe DMA | $4096/(8\times10^9)=0.5$ µs | 8 GB/s |
| 완료 interrupt·process 깨우기 | 5 µs | 예: 가정 |
| page cache 채움·사용자 복사 | 1 µs | 예: 가정 |

- 합은 $1+0.5+1+1+1+2+60+3.4+2+0.5+5+1=78.4\,\mu s$이고, NAND 읽기가 $60/78.4\approx77\%$다. host 소프트웨어 몫은 10.5 µs, 13%다.
- page cache hit면 시스템 콜·조회·복사만 남아 약 2.5 µs다. miss보다 약 31배 빠르고, 이것이 page cache와 readahead가 하는 일이다.
- SLC로 쓴 page라 tR이 22.5 µs(같은 논문의 SLC 모드 값)로 줄면 합은 약 40.9 µs가 되고 소프트웨어 몫은 26%로 커진다. 장치가 빨라질수록 interrupt 5 µs를 polling으로 줄이는 이득이 커진다.

## 쓰기 지속성 — write buffering과 fsync

- `write()`는 보통 page cache를 dirty로 만들고 바로 돌아온다. 예: 시스템 콜 1 µs + 4 KiB 복사 1 µs로 약 2 µs다.
- 파일시스템은 쓰기를 5~30초 메모리에 모아 둔다. 묶어서 I/O 수를 줄이고, 스케줄링하고, 곧 지워질 파일은 아예 쓰지 않는 이득이 있다(OSTEP 40장).
- 대가는 지속성이다. 그 사이 전원이 나가면 쓰기가 사라지므로, DB처럼 손실을 허용하지 않는 응용은 `fsync()`, direct I/O, raw 장치 접근으로 직접 내린다.
- 장치에도 휘발성 write cache가 있다. 장치가 cache에 받자마자 완료를 보고하면 OS가 순서대로 낸 두 쓰기의 실제 기록 순서가 보장되지 않으므로, 파일시스템은 write barrier나 cache flush로 순서와 지속성을 강제한다(OSTEP 42장 aside).
- 일부 장치가 성능을 위해 barrier를 무시한다는 연구도 OSTEP이 소개한다. 이 경우 위 층의 crash consistency 보장이 무너진다.

## crash consistency와 journaling

- 4 KiB append 하나도 data bitmap, inode, data block 세 곳을 바꾼다. 쓰기 도중 전원이 나가면 셋 중 일부만 반영돼 파일시스템이 어긋난다.
- fsck는 재부팅 때 전체 metadata를 훑어 고친다. 디스크가 커질수록 몇 분~몇 시간이 걸리고, 몇 block의 불일치를 고치려 전체를 읽는 셈이라 비효율적이다.
- journaling(write-ahead logging)은 제자리에 쓰기 전에 무엇을 쓸지를 journal에 먼저 적는다. 복구 때는 journal만 다시 재생(replay)하면 된다.
- data journaling 단계:
	- journal write: TxB(transaction begin), 바뀔 metadata·data block을 journal에 쓴다.
	- journal commit: 앞 쓰기가 끝난 뒤 TxE(commit block)를 쓴다. 장치는 512 B 쓰기를 원자적으로 보장하므로 TxE를 512 B 한 block으로 만든다.
	- checkpoint: 내용을 원래 위치에 쓴다. free: 나중에 journal superblock에서 그 transaction을 비운다.
- 단계 사이 순서를 지키려면 앞 쓰기가 실제로 매체에 닿아야 한다. TxB와 TxE에 journal 내용의 checksum을 넣으면 commit 전 대기 한 번을 없앨 수 있다.
- ordered(metadata) journaling은 data를 원래 위치에 먼저 쓰고, metadata만 journal에 넣는다. data를 두 번 쓰지 않으면서도 "가리키는 block에 쓰레기가 든 inode"는 생기지 않는다.
- ext3는 여러 갱신을 5초 정도 하나의 전역 transaction으로 모아 commit한다. journal은 유한하므로 원형으로 재사용하고, 지운 block이 재사용될 때 옛 journal 재생을 막으려 revoke record를 둔다.

### 계산 예 — journaling이 만드는 쓰기량

전제: 4 KiB block, 파일에 data를 append하며 metadata는 inode 1개와 data bitmap 1개만 바뀐다(indirect block 없음).

- 4 KiB(1 block) append: data journaling은 journal에 TxB·I·B·D·TxE 5개, checkpoint에 I·B·D 3개로 8 block을 쓴다. ordered는 D 1개 + journal TxB·I·B·TxE 4개 + checkpoint I·B 2개로 7 block이다.
- 1 MiB(256 block) append: data journaling은 journal $1+2+256+1=260$, checkpoint $258$로 518 block, 즉 $518/256\approx2.02$배다.
- ordered는 data 256 + journal 4 + checkpoint 2 = 262 block, $262/256\approx1.02$배다. 큰 쓰기에서는 data를 두 번 쓰느냐가 증폭을 결정한다.
- 이 배수는 SSD 안 WAF와 곱해진다. 예: ordered 1.02배에 장치 WAF 2.5면 NAND 쓰기는 응용 쓰기의 약 2.55배다([[05-13_SSD_File_Systems]]).

### 계산 예 — fsync 한 번의 지연

전제: ordered journaling, 장치 write cache는 휘발성이라 순서를 지키려면 flush가 필요하다. 예: cache에 받아 완료 보고 10 µs, flush는 die들이 병렬로 program한다고 보고 TLC $t_{PROG}=700\,\mu s$ 한 번(Flash-Cosmos 평가 설정의 TLC 값).

- data와 journal metadata(TxB·I·B)를 함께 내고 끝나기를 기다린다. 10 µs.
- commit 전에 flush 한 번으로 앞 내용을 매체에 고정한다. 700 µs.
- TxE를 쓰고 다시 flush해 commit 자체를 고정한다. $10+700\,\mu s$.
- 합은 약 1.42 ms로 버퍼링된 `write()` 2 µs의 약 700배다. SLC cache에 쓰는 장치($t_{PROG}=200\,\mu s$)면 약 0.42 ms다.
- 예: 전원 손실 보호 capacitor가 있어 flush를 DRAM에서 끝내는(20 µs) 장치라면 약 60 µs로 줄어든다. DB의 commit 지연이 장치 종류에 따라 열 배 이상 달라지는 이유다.

## LFS — 쓰기를 모두 순차로

- LFS는 갱신을 메모리 segment에 모았다가 빈 곳에 통째로 순차 기록한다. 어떤 것도 제자리에 덮어쓰지 않는다.
- inode 위치가 쓸 때마다 바뀌므로 inode 번호 → 위치를 담은 inode map(imap)을 두고, imap 조각의 위치는 디스크 고정 위치의 checkpoint region(CR)에 적는다. CR은 30초 정도마다 갱신한다.
- imap은 recursive update 문제도 없앤다. inode가 옮겨도 디렉터리의 이름 → inode 번호는 그대로이고 imap만 바뀌므로, 갱신이 부모 디렉터리를 타고 끝까지 올라가지 않는다.
- 대가는 garbage다. 옛 판이 디스크에 흩어지므로 cleaner가 segment를 읽어 살아 있는 block만 새 segment로 모아야 하고, segment summary block으로 각 block의 생존 여부를 판정한다.
- cleaning 정책은 hot segment(내용이 자주 바뀜)는 늦게, cold segment는 빨리 청소하는 것이다. SSD FTL의 hot/cold 분리와 같은 문제다([[16-04_GC_Optimizations]]).
- 복구는 두 개의 CR을 번갈아 쓰고 앞뒤 timestamp로 온전한 것을 고른 뒤, 마지막 CR 이후 log를 roll forward해 최근 갱신을 되살린다.
- 이 구조는 FTL과 같다. FTL도 out-of-place로 log처럼 쓰고 GC로 청소하며, mapping table이 imap 역할을 한다([[16-03_FTL_Address_Translation_GC]]). OSTEP도 현대 SSD가 같은 copy-on-write 방식을 쓴다고 정리한다.

### 계산 예 — segment를 얼마나 모아야 하나

OSTEP의 모델: 쓰기마다 위치 맞춤 시간 $T_{position}$, 최대 전송률 $R_{peak}$, 목표 효율 $F$이면 한 번에 모을 양은

$$D = \frac{F}{1-F}\times R_{peak}\times T_{position}$$

- HDD 예(OSTEP): $T_{position}=10\,ms$, $R_{peak}=100\,MB/s$, $F=0.9$이면 $D=9\times100\,MB/s\times0.01\,s=9\,MB$다. $F=0.95$면 19 MB, 0.99면 99 MB다.
- 예: SSD에서 요청당 고정 비용이 20 µs, 전송률 2 GB/s면 $F=0.9$에 $D=9\times2\times10^9\times20\times10^{-6}=360\,KB$다. 위치 맞춤이 없는 장치에서도 큰 묶음이 필요한 이유는 고정 비용과 내부 병렬성이다.

## F2FS — flash에 맞춘 LFS

- F2FS는 LFS의 append-only logging을 바탕으로 하되 flash 특성에 맞춰 크게 고친 Linux 파일시스템이다.
- **배치 단위**: 공간을 segment(512 block × 4 KB = 2 MB), section(연속 segment), zone(연속 section)으로 나눈다. 할당은 segment, cleaning은 section 단위로 하며, 이 단위를 FTL의 동작 단위에 맞춰 불필요한 복사를 피한다.
- **metadata 영역**: superblock, checkpoint(CP), segment information table(SIT), node address table(NAT), segment summary area(SSA), main area로 나뉜다. CP는 두 벌을 번갈아 써 마지막 안정판을 남긴다.
- **NAT와 wandering tree**: LFS에서는 data block이 옮기면 그것을 가리키는 direct·indirect pointer block이 줄줄이 다시 쓰인다(wandering tree). F2FS는 node block을 node ID로 가리키고 ID → 위치는 NAT에 두므로, direct node block 하나와 NAT entry만 바뀐다.
- **multi-head logging**: node와 data를 hot·warm·cold 세 온도로 나눠 기본 6개 log를 동시에 연다. flash는 내부 병렬성이 있어 여러 log를 동시에 써도 손해가 작다.
- **adaptive logging**: 평소에는 순차 append를 하다가 공간 사용률이 높으면 threaded logging으로 바꿔, 더러운 segment의 빈 칸에 바로 쓴다. foreground cleaning의 긴 지연을 피하지만 HDD에서는 맞지 않는 방식이다.
- **fsync 가속**: 작은 동기 쓰기에서 metadata 쓰기를 줄이고 roll-forward 복구로 되살린다. 그래도 fsync가 잦거나 segment cleaning이 필요하면 checkpoint가 일어나고, checkpoint는 다른 I/O를 모두 막는다.

| 종류 | 온도 | 담는 것 |
|---|---|---|
| node | hot | 디렉터리의 direct node block |
| node | warm | 일반 파일의 direct node block |
| node | cold | indirect node block |
| data | hot | 디렉터리 entry block |
| data | warm | 사용자가 쓴 data block |
| data | cold | cleaning으로 옮긴 block, 사용자가 cold로 지정한 block, multimedia 파일 |

### 계산 예 — append 한 번에 다시 쓰는 block

전제(F2FS 논문의 예): 8 MB~4 GB 크기 파일 끝에 4 KB를 append하고 캐시 효과는 무시한다.

- LFS: data 1 + pointer block 2 = 3 block(inode·imap 제외)이다. 4 GB를 넘는 파일이면 pointer가 하나 더 늘어 4 block이다.
- F2FS: data 1 + direct node 1 = 2 block이고, NAT entry는 메모리에서 바뀌었다가 checkpoint에 내려간다. 파일 크기와 상관없이 2 block이다.
- 4 GB 이상 파일에서 쓰기량은 $4/2=2$배 차이다. 이 차이에 FTL의 WAF가 다시 곱해진다.

## 층 사이의 중복과 연결

- **log 위의 log**: LFS·F2FS가 cleaning을 하고, 그 아래 FTL도 GC를 한다. 두 층이 서로의 단위를 모르면 같은 데이터를 두 번 옮기므로, F2FS는 section을 FTL 단위에 맞추고 TRIM(discard)으로 지운 block을 알린다([[16-04_GC_Optimizations]]).
- **배치 정보**: 파일시스템은 data의 수명(hot·cold)을 알고 FTL은 모른다. 이 정보를 multi-stream·FDP로 넘기거나 ZNS처럼 배치를 host가 맡는 방식이 있다([[05-13_SSD_File_Systems]], [[16-06_Mapping_Advanced]]).
- **RAID**: 파일시스템과 장치 사이에 RAID가 끼면 작은 쓰기가 parity read-modify-write로 커지고, journal과 parity 사이 write hole도 생긴다. LFS식 큰 순차 쓰기는 이 small-write 문제를 피한다([[05-12_Storage_Systems_RAID]]).
- **영속 메모리**: NVM을 journal·node log 자리에 두면 fsync 지연이 크게 준다. load/store 영속성의 flush 절차는 블록 경로의 fsync와 다른 규약이다([[05-09_Persistent_Memory]]).
- **host 우회**: GPU가 직접 storage를 읽는 경로는 이 스택의 일부 층(host buffer·page cache)을 건너뛴다. 대신 파일시스템 의미와 권한 확인을 어디서 할지가 새 문제다([[07-04_GPU_Storage]]).

## 설계 선택지와 대가

- **버퍼링 시간**: 오래 모을수록 쓰기는 줄고 처리량은 오르지만, 장애 때 잃는 양이 는다. 5초냐 30초냐는 응용의 손실 허용도로 정한다.
- **journaling 모드**: data journaling은 data까지 원자적이지만 쓰기가 두 배다. ordered는 쓰기가 거의 그대로지만 data 자체의 원자성은 응용이 맡는다.
- **in-place vs log**: in-place 파일시스템은 cleaning이 없지만 작은 무작위 쓰기를 내고, log 구조는 순차 쓰기 대신 cleaning 비용을 낸다. SSD에서는 FTL이 이미 log이므로 두 비용이 쌓일 수 있다.
- **interrupt vs polling**: polling은 CPU 하나를 묶는 대신 µs 단위 지연을 줄인다. 장치 지연이 소프트웨어 지연과 비슷해지면 polling이 유리해진다.
- **queue 수**: CPU별 queue는 lock 경합을 없애지만 queue마다 깊이를 나눠 갖는다. 장치가 지원하는 hardware queue 수가 core 수보다 적으면 여러 CPU가 하나를 공유한다.

## 대표 연구

**F2FS (FAST 2015)**

- 문제: flash는 순차 쓰기를 좋아하고 덮어쓰기를 싫어하는데, 기존 파일시스템은 디스크를 전제로 설계됐다.
- 기존 한계: 원래 LFS는 wandering tree로 pointer block을 줄줄이 다시 쓰고, 단일 log에 hot·cold가 섞여 cleaning 비용이 크다.
- 아이디어: FTL 단위에 맞춘 segment·section·zone, NAT로 갱신 전파 차단, 6개 log로 온도 분리, 사용률에 따른 threaded logging, roll-forward로 fsync 가속.
- 결과: 모바일 시스템에서 EXT4보다 iozone 최대 3.1배, SQLite 최대 2배 빨랐고 실제 작업 시간을 최대 40% 줄였다. 서버에서는 SATA SSD 최대 2.5배, PCIe SSD 최대 1.8배였다.

**F2FS의 NVM 기반 node logging (KSC 2018)**

- 문제: fsync가 잦은 DB 환경에서 F2FS는 data·node log와 NAT를 SSD로 내려야 하고, 잦은 checkpoint가 모든 I/O를 막는다.
- 기존 한계: journaling 파일시스템용 NVM 기법은 많지만 log 구조 파일시스템의 checkpoint 차단은 다루지 않았다.
- 아이디어: data log는 SSD에 두고 node log와 NAT 같은 metadata만 NVM에 쓴다. NVM 쪽은 free block list로 관리해 GC가 필요 없고, 쓰기 순서는 clflush·mfence로 지킨다.
- 결과: FxMark의 fsync 집중 워크로드에서 기존 F2FS 대비 fsync 지연 85% 감소, 처리량 최대 1.7배였다.

## 출처

- Arpaci-Dusseau, *OSTEP* 36장 I/O Devices
- Arpaci-Dusseau, *OSTEP* 40장 File System Implementation
- Arpaci-Dusseau, *OSTEP* 42장 Crash Consistency: FSCK and Journaling
- Arpaci-Dusseau, *OSTEP* 43장 Log-structured File Systems
- Arpaci-Dusseau, *OSTEP* 44장 Flash-based SSDs
- Linux kernel 문서, Multi-Queue Block IO Queueing Mechanism (blk-mq)
- Lee, Sim, Hwang, Cho, "F2FS: A New File System for Flash Storage", FAST 2015
- 변현기, 이창규, 노성현, 김영재, "F2FS에서 NVM 기반 노드 로깅을 통한 fsync 응답시간 향상 기법 연구", 2018 한국소프트웨어종합학술대회
- Park, Azizi, Oliveira, Sadrosadati, Nadig, Novo, Gómez-Luna, Kim, Mutlu, "Flash-Cosmos: In-Flash Bulk Bitwise Operations Using Inherent Computation Capability of NAND Flash Memory", MICRO 2022 (예시 SSD 구성·지연 값)

## TODO(검증 필요)

- `fio`로 4 KiB 무작위 읽기를 page cache 경유(buffered)와 direct I/O, interrupt와 polling(`io_uring` hipri)으로 나눠 측정하고, 위 지연 분해표의 소프트웨어 몫과 비교한다.
- ext4 data·ordered 모드와 F2FS에서 4 KiB append + fsync를 반복하며 `blktrace`로 장치에 내려간 block 수와 flush 횟수를 세어, 계산 예의 7·8 block과 flush 2회를 확인한다.
- 같은 SSD에서 F2FS의 log 수(2·4·6)를 바꿔 마운트하고, SMART가 보고하는 NAND 쓰기량으로 파일시스템 쓰기 × 장치 WAF가 어떻게 달라지는지 본다.
