---
id: 16-06_Mapping_Advanced
title: 주소 변환 최적화 II — 매핑 압축·학습, host 쪽 매핑, ZNS
type: concept
domain: [storage]
status: draft
related: ["16-05_Mapping_Cache", "16-03_FTL_Address_Translation_GC", "16-04_GC_Optimizations", "16-07_Wear_Leveling", "16-09_Cross_Layer_NVMe", "05-13_SSD_File_Systems", "16-01_SSD_Organization"]
source: ["Study/CS/Computer_Architecture/_Papers/pdfs/2023_Sun_LeaFTL.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_FlashBlox.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2009_DFTL.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_F2025/해설_KR/L16_해설.md", "https://nvmexpress.org/wp-content/uploads/NVM-Express-1_4-2019.06.10-Ratified.pdf", "https://nvmexpress.org/wp-content/uploads/NVM-Express-Zoned-Namespace-Command-Set-Specification-1.1-2021.06.02-Ratified-1.pdf", "https://zonedstorage.io/docs/introduction/zoned-storage"]
---

# 주소 변환 최적화 II — 매핑 압축·학습, host 쪽 매핑, ZNS
[[16-05_Mapping_Cache]]의 매핑 캐시는 표를 그대로 두고 DRAM 상주분만 줄인다. 방향은 셋이다: 표 자체를 줄이기(압축·학습), 표를 host 메모리로 옮기기(HMB·host-managed), 표가 거의 필요 없게 인터페이스를 바꾸기(open-channel·ZNS).

## 왜 캐시만으로 부족한가
- **무작위 접근에 약하다**: working set이 CMT보다 크면 hit율이 급락하고, 미스마다 translation page read가 붙는다([[16-05_Mapping_Cache]] 계산 예 3).
- **엔트리 하나가 4 KiB 하나**: 연속으로 쓴 수천 개 page도 엔트리를 수천 개 쓴다. 매핑에 있는 규칙성을 버리는 셈이다.
- **용량은 계속 커진다**: TLC·QLC와 적층으로 용량이 늘면 표도 비례해 커지지만 컨트롤러 DRAM은 그만큼 못 따라간다.
- 남은 선택은 세 가지다. 엔트리를 덜 쓰거나, 더 싼 메모리에 두거나, 장치 안 매핑의 단위를 키우는 것이다.

## 방향 1 — 매핑 압축
- **관찰**: FTL은 쓰기를 열린 block에 순차로 채우므로 연속 LPA는 연속 PPA에 놓이기 쉽다. 이 구간은 (시작 LPA, 길이, 시작 PPA) 하나로 표현할 수 있다.
- **range(extent) 매핑**: 연속 구간을 엔트리 하나로 묶는다. 순차 쓰기에는 효과가 크지만 중간 page 하나만 덮어써도 구간이 쪼개진다.
- **조회 비용**: 1차원 배열 인덱싱이 구간 탐색(이진 탐색 등)으로 바뀐다. 컨트롤러 CPU 연산이 늘어난다.
- **정확한 연속만 잡는 한계**: stride가 있거나 조금 어긋난 패턴은 묶지 못한다. 학습 기반 매핑은 이 틈을 노린다.

## 방향 2 — 학습 기반 매핑(LeaFTL)
- **모델**: LPA → PPA 대응을 구간별 일차식으로 근사한다. 구간 $[S, S+L]$ 안에서 $\text{PPA} = \lceil K \cdot \text{LPA} + I \rceil$이다.
- **segment 크기**: $(S, L, K, I)$를 8 B로 담는다(S 1 B, L 1 B, K 2 B, I 4 B). 연속 패턴뿐 아니라 일정한 stride나 불규칙한 패턴도 오차 한계 $[-\gamma, \gamma]$ 안이면 한 segment로 묶는다.
- **segment 종류**: 오차 없이 맞는 accurate segment와, 오차 한계 안에서만 맞는 approximate segment가 있다. 무작위 패턴은 길이 0짜리 single-point segment가 되어 page-level 엔트리와 같은 크기로 떨어진다.
- **학습 재료는 공짜**: 컨트롤러가 flash 병렬성을 쓰려고 쓰기를 버퍼에 모으므로, 그 묶음의 LPA–PPA 쌍으로 바로 회귀를 돌린다.

### 예측이 틀렸을 때
1. 근사 segment로 얻은 $\text{PPA}_{learned}$의 page를 읽는다.
2. 그 page의 OOB에는 이웃 PPA들의 역매핑(어느 LPA가 들어 있는지)이 적혀 있다.
3. 정답 PPA는 오차 한계 덕에 $[\text{PPA}_{learned}-\gamma, \text{PPA}_{learned}+\gamma]$ 안에 있으므로 OOB만 보고 찾는다.
4. 따라서 오예측 한 번의 대가는 추가 flash read 1번으로 묶인다.

### 갱신·GC와의 관계
- **out-of-place 쓰기가 segment를 깬다**: 덮어쓰기와 GC가 PPA를 바꾸면 옛 segment 일부가 틀린 정보가 된다.
- **log-structured 계층**: 새 segment를 맨 위 level에 넣고, 겹치는 옛 segment는 아래 level로 내린다. 조회는 위 level부터 찾아 가장 최신 매핑을 얻는다.
- **compaction**: 주기적으로 level을 합쳐 쓸모없어진 segment를 지운다.
- **할당과 협업**: 연속 LPA에 연속 PPA를 주도록 block 할당을 맞춰 긴 segment가 나오게 한다. GC는 greedy, wear leveling은 기존 정책을 그대로 쓴다.

### 계산 예 — 표 크기
- **전제(예)**: 논리 용량 1 TiB, 4 KiB 단위, $N = 2^{28}$ 매핑. 비교 기준은 캐시용 8 B 엔트리(LPA 4 B + PPA 4 B) 표 $= 2\ \text{GiB}$와 평면 4 B 표 $= 1\ \text{GiB}$다.
- **완전 순차(예)**: segment 하나가 128 매핑을 덮으면 $2^{28}/128 = 2^{21}$ segment $\times 8\ \text{B} = 16\ \text{MiB}$다. 8 B 표 대비 128배 작다.
- **완전 무작위**: 모두 single-point segment라 $2^{28} \times 8\ \text{B} = 2\ \text{GiB}$다. 8 B 표와 같고, 평면 4 B 표보다는 크다.
- **논문의 평균 길이로**: LeaFTL이 여러 워크로드에서 얻은 segment 평균 길이 $avg(L) = 20.3$을 쓰면, 그 구간은 8 B 엔트리 대비 $8 \times 20.3 / 8 \approx 20$배 줄어든다.
- **섞인 경우(예)**: 공간의 70%가 평균 길이 20.3, 30%가 무작위라면

$$\frac{\text{LeaFTL 크기}}{\text{8 B 표}} = 0.7 \times \frac{1}{20.3} + 0.3 \times 1 \approx 0.334$$

- 즉 약 3배 감소다. 무작위 부분이 감소 폭의 상한을 정한다는 점이 핵심이다.

## 방향 3 — host 쪽 매핑

### NVMe Host Memory Buffer(HMB)
- **정의**: 컨트롤러가 host 메모리 일부를 배타적으로 쓰게 해 주는 NVMe의 선택 기능이다(Set Features, Feature Identifier 0Dh). 무엇에 쓸지는 장치 마음(vendor specific)이며, DRAM-less SSD는 주로 매핑 표 캐시로 쓴다.
- **크기 협상**: 컨트롤러는 Identify Controller의 HMPRE(선호 크기)와 HMMIN(최소 크기)을 4 KiB 단위로 알린다. host는 그만큼 못 줄 수도 있고, 컨트롤러는 HMB 없이도 제대로 동작해야 한다.
- **소유권 규칙**: HMB를 켠 뒤에는 host가 그 영역과 descriptor list에 쓰면 안 된다. 끄는 Set Features가 완료돼야 host가 다시 쓸 수 있다.
- **휘발성**: HMB 내용은 컨트롤러 reset을 넘어 유지되지 않는다. 그래서 장치는 HMB를 원본이 아닌 캐시로만 써야 하고, 갑작스러운 분리에도 데이터 손실이 없어야 한다.

### 계산 예 — HMB가 덮는 범위와 미스 비용
- **전제(예)**: HMB 64 MiB, 캐시 엔트리 8 B, 매핑 단위 4 KiB. HMB 한 번 접근은 PCIe를 오가므로 1 µs로, flash read는 100 µs로 잡는다.
- **덮는 범위**: $64\ \text{MiB}/8\ \text{B} = 2^{23}$ 엔트리 $\times 4\ \text{KiB} = 32\ \text{GiB}$다. 장치 SRAM이 몇 MiB뿐인 DRAM-less SSD에는 큰 차이다.
- **hit 비용**: 매핑 조회 1 µs + data read 100 µs = 101 µs다.
- **미스 비용**: translation page read 100 µs가 붙어 약 201 µs다. HMB의 이득은 이 미스를 줄이는 데서 나온다.
- **대가**: host DRAM을 SSD가 가져가고, 매핑 조회가 PCIe와 host 메모리 대역폭을 나눠 쓴다. host가 바쁘면 조회 지연이 흔들린다.

### host-managed FTL과 open-channel SSD
- **구조**: 장치는 channel·die·block·page 같은 물리 구조와 read·program·erase 같은 기본 명령만 내놓는다. 매핑·GC·wear leveling은 host 소프트웨어가 한다.
- **매핑의 자리**: 표가 host DRAM에 있으므로 장치 DRAM 문제는 사라진다. 대신 host CPU와 메모리가 FTL 비용을 진다.
- **이득**: 응용이 데이터 배치를 직접 정할 수 있다. 예로 FlashBlox는 tenant마다 channel이나 die를 통째로 나눠 줘 GC 간섭을 물리적으로 끊는다.
- **대가**: 장치 세대마다 다른 NAND 특성(program 순서, 오류 관리)을 host가 알아야 한다. channel별 쓰기량이 갈리면 마모가 한쪽으로 몰려 wear leveling을 host가 따로 풀어야 한다([[16-07_Wear_Leveling]]).
- LeaFTL의 실물 시제품도 host에서 자기 FTL을 돌릴 수 있는 1 TB open-channel SSD(16 KB page, 16 channel)로 만들었다.

## 방향 4 — ZNS(Zoned Namespace)
- **zone**: namespace의 LBA 공간을 고정 크기 구간으로 나눈 것이다. zone마다 다음에 쓸 LBA를 가리키는 write pointer(WP)가 있다.
- **쓰기 규칙**: 일반 Write는 시작 LBA가 그 zone의 WP와 같아야 한다. 다르면 Zone Invalid Write로 거부되고, zone 경계를 넘는 쓰기도 거부된다.
- **덮어쓰기 금지**: 쓴 LBA를 다시 쓰려면 zone 전체를 Reset Zone으로 비워야 한다. NAND의 erase-before-write 제약을 인터페이스로 그대로 올린 셈이다.
- **zone size와 zone capacity**: zone size는 zone의 LBA 수이고, zone capacity는 그중 실제로 쓸 수 있는 수다. capacity는 size 이하이며, 그 뒤 LBA는 물리 block에 매핑되지 않는다.

### zone 상태
<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="ZNS zone 상태 기계. Empty에서 쓰기로 Implicitly Opened, Open Zone으로 Explicitly Opened, 두 열린 상태에서 Close Zone으로 Closed, 끝까지 쓰거나 Finish Zone으로 Full, Reset Zone으로 다시 Empty가 된다">
<defs><marker id="zns1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<g font-size="9" fill="var(--sub)"><text x="30" y="50">Read Only·Offline은 장치 결함으로만</text><text x="30" y="64">들어가며 되돌아오지 못한다</text></g>
<rect x="30" y="108" width="140" height="44" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="230" y="40" width="140" height="44" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="230" y="176" width="140" height="44" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="440" y="108" width="140" height="44" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<rect x="630" y="108" width="140" height="44" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<g text-anchor="middle" fill="var(--fg)">
	<text x="100" y="127" font-size="11" font-weight="700">Empty</text><text x="100" y="142" font-size="9" fill="var(--sub)">WP = zone 시작 LBA</text>
	<text x="300" y="59" font-size="11" font-weight="700">Implicitly Opened</text><text x="300" y="74" font-size="9" fill="var(--sub)">쓰기로 열림</text>
	<text x="300" y="195" font-size="11" font-weight="700">Explicitly Opened</text><text x="300" y="210" font-size="9" fill="var(--sub)">Open Zone으로 열림</text>
	<text x="510" y="127" font-size="11" font-weight="700">Closed</text><text x="510" y="142" font-size="9" fill="var(--sub)">자원 반납, WP 유지</text>
	<text x="700" y="127" font-size="11" font-weight="700">Full</text><text x="700" y="142" font-size="9" fill="var(--sub)">더 쓸 수 없음</text>
</g>
<g fill="none" stroke="var(--sub)" stroke-width="1.3">
	<path d="M170 118 L228 72" marker-end="url(#zns1)"/>
	<path d="M170 142 L228 188" marker-end="url(#zns1)"/>
	<path d="M370 72 L438 118" marker-end="url(#zns1)"/>
	<path d="M370 188 L438 142" marker-end="url(#zns1)"/>
	<path d="M510 108 V62 H372" marker-end="url(#zns1)"/>
	<path d="M300 40 V24 H700 V106" marker-end="url(#zns1)"/>
	<path d="M300 220 V246 H700 V154" marker-end="url(#zns1)"/>
	<path d="M770 130 H786 V284 H100 V154" marker-end="url(#zns1)"/>
</g>
<g font-size="10" fill="var(--fg)">
	<text x="196" y="86" text-anchor="end">쓰기</text>
	<text x="196" y="186" text-anchor="end">Open Zone</text>
	<text x="410" y="82">Close Zone</text>
	<text x="410" y="186">Close Zone</text>
	<text x="440" y="56" text-anchor="middle">쓰기</text>
	<text x="500" y="38" text-anchor="middle">WP 끝 도달 또는 Finish Zone</text>
	<text x="500" y="240" text-anchor="middle">WP 끝 도달 또는 Finish Zone</text>
	<text x="440" y="278" text-anchor="middle">Reset Zone — 데이터 무효, WP를 시작 LBA로</text>
</g>
</svg>
<figcaption class="figcap">그림 — 주요 zone 상태와 전이. 두 Opened 상태가 open zone, 여기에 Closed를 더한 것이 active zone이며, 장치는 각각의 최대 개수(MOR·MAR)를 둔다.</figcaption>
</figure>

- **open·active 한도**: open zone은 쓰기 자원(버퍼 등)을 붙잡고 있는 zone이다. 한도에 닿으면 새 zone에 쓰기 전에 다른 zone을 Close·Finish·Reset해야 한다.
- **Finish의 대가**: 덜 쓴 zone을 Finish하면 Full이 되어 남은 capacity를 Reset 전까지 못 쓴다. open 한도를 지키려고 Finish를 자주 쓰면 공간 효율이 떨어진다.

### Zone Append
- **문제**: 일반 Write는 시작 LBA가 WP와 정확히 같아야 하므로, host가 한 zone에 쓰기 여러 개를 동시에 보내기 어렵다. 순서가 바뀌면 거부된다.
- **해법**: Zone Append는 zone 시작 LBA(ZSLBA)만 지정하고, 실제 위치는 컨트롤러가 정해 완료 응답에 실어 돌려준다. 동시에 보낸 Append들 사이의 순서는 정의되지 않는다.
- **결과**: host는 쓰기 뒤에야 데이터의 LBA를 안다. 파일시스템이나 KV store가 그 LBA를 자기 메타데이터에 기록해야 한다.

### 매핑과 GC가 어디로 가나
- **장치 매핑이 작아진다**: zone 안에서는 순차 쓰기만 하므로 zone을 erase block 묶음에 대응시키고 zone 안 위치는 WP 오프셋으로 계산할 수 있다. 장치는 page 단위 표 대신 zone 단위 표를 들면 된다.
- **장치 GC가 사라진다**: 덮어쓰기가 없으니 zone 안에 invalid page가 생기지 않는다. Reset Zone이 오면 장치는 그 zone의 block들을 통째로 지워 재사용하면 되므로 valid page 복사가 없다.
- **GC는 host로 간다**: host 파일시스템(예: ZenFS·F2FS)이 살아 있는 데이터를 다른 zone으로 복사하고 옛 zone을 Reset한다. 장치 WAF가 1에 가까워지는 대신 그 복사량이 host 쪽 쓰기 증폭이 된다.
- **wear leveling은 장치에 남는다**: zone이 어느 물리 block에 대응할지는 장치가 Reset 때마다 다시 정할 수 있다. ZNS는 host가 물리 주소를 고르는 인터페이스가 아니다([[05-13_SSD_File_Systems]]).

### 계산 예 — zone 단위 표와 host 쪽 cleaning
- **전제(예)**: 4 TiB 장치, zone size 1 GiB, zone 하나에 물리 묶음 ID 4 B + WP 4 B.
- **장치 매핑**: zone 수 $= 4\ \text{TiB}/1\ \text{GiB} = 4096$, 표 $= 4096 \times 8\ \text{B} = 32\ \text{KiB}$다. 같은 용량의 4 KiB page-level 표 4 GiB와 비교하면 약 13만분의 1이다.
- **host cleaning 한 번(예)**: Full zone 하나에 유효 데이터가 25% 남았다. 256 MiB를 새 zone으로 옮기고 Reset하면 768 MiB가 새로 생긴다.

$$WAF_{host} = \frac{768 + 256}{768} \approx 1.33 = \frac{1}{1-u},\quad u = 0.25$$

- 장치 GC의 greedy 식과 같은 꼴이다([[16-03_FTL_Address_Translation_GC]]). 달라지는 것은 누가 희생 zone을 고르고, 그 판단에 응용의 수명 정보를 쓸 수 있느냐다.
- **open zone 한도의 이유(예)**: 열린 zone마다 program 단위만큼 쓰기 버퍼를 든다고 하자. 4 plane × 16 KiB × TLC 3 page = 192 KiB라면 open zone 256개에 48 MiB가 든다.

## 방식 비교
| 방식 | 매핑 표의 자리 | GC 주체 | 장치 DRAM 부담 | 주된 대가 |
|---|---|---|---|---|
| 장치 FTL + 전체 표 | 장치 DRAM | 장치 | 용량의 약 0.1% | DRAM 원가·전력 |
| 장치 FTL + 매핑 캐시 | 캐시는 장치, 원본은 flash | 장치 | 캐시 크기 | 미스마다 flash 접근 |
| 압축·학습 매핑 | 장치 DRAM | 장치 | 패턴에 따라 감소 | 조회 연산, 무작위에 약함 |
| HMB | 캐시는 host DRAM | 장치 | 거의 없음 | PCIe 왕복, host 메모리 점유 |
| open-channel·host FTL | host DRAM | host | 없음 | host가 NAND 특성까지 관리 |
| ZNS | zone 표는 장치, 세부 배치는 host | host | zone 단위 표 | 순차 쓰기 강제, 응용 수정 |

- FDP처럼 일반 쓰기에 배치 힌트만 붙이는 방식은 장치 FTL을 그대로 두므로 위 표의 첫 두 행에 속한다([[16-04_GC_Optimizations]], [[05-13_SSD_File_Systems]]).
- host–SSD 협업 전반과 NVMe 큐 구조는 [[16-09_Cross_Layer_NVMe]]에서 다룬다.

## 대표 연구

### LeaFTL — 학습 기반 FTL
- **문제**: 매핑 표가 SSD DRAM에서 가장 큰 자료구조인데, DRAM은 원가·전력 때문에 용량만큼 못 늘린다.
- **기존 한계**: 기존 매핑 최적화는 사람이 만든 규칙이라 실행 중 바뀌는 다양한 접근 패턴을 잡지 못한다.
- **아이디어**: 쓰기 버퍼에 모인 LPA–PPA 쌍을 구간별 선형 회귀로 학습해 8 B segment로 묶고, 오예측은 OOB 역매핑으로 추가 read 1번 안에 바로잡는다. segment는 log-structured 계층과 compaction으로 관리한다.
- **결과**: 검증된 SSD 시뮬레이터와 실제 open-channel SSD에서 최신 FTL 대비 매핑 표 메모리를 평균 2.9배 줄이고 성능을 평균 1.4배 높였다. $\gamma=16$에서 대부분 워크로드의 오예측률은 10% 미만이었고, WAF는 DFTL·SFTL과 비슷했다.

### FlashBlox — open-channel 위의 하드웨어 격리
- **문제**: 여러 tenant가 SSD를 나눠 쓰면 서로의 GC와 쓰기 때문에 꼬리 지연이 커진다.
- **기존 한계**: 기존 FTL은 모든 데이터를 모든 channel에 흩어 마모를 고르게 하므로 격리가 안 된다. 병렬 구조를 host에 드러내는 인터페이스는 격리는 쉽지만 channel 간 wear leveling이 어려워진다.
- **아이디어**: open-channel SSD 위에서 tenant마다 channel이나 die를 전용으로 배정한다. 짧은 시간에는 마모 불균형을 허용하고, 긴 주기로 channel을 맞바꿔 균형을 맞춘다([[16-07_Wear_Leveling]]).
- **결과**: 소프트웨어 격리 대비 99번째 백분위 지연을 최대 3.1배 줄이고 처리량을 최대 1.6배 높였으며, SSD는 고르게 마모됐다.

## 출처
- ETH Zürich Computer Architecture Fall 2026 강의 20 — Flash Memory and Solid-State Drives I, Fall 2025 강의 16 (Mutlu)
- NVM Express Base Specification Revision 1.4 (2019) — 8.9 Host Memory Buffer, 5.21.1.13 Host Memory Buffer Feature
- NVM Express Zoned Namespace Command Set Specification Revision 1.1 (2021)
- Zoned Storage 문서, "Zoned Storage Devices" — https://zonedstorage.io/docs/introduction/zoned-storage
- Jinghan Sun, Shaobo Li, Yunxin Sun, Chao Sun, Dejan Vucinic, Jian Huang, "LeaFTL: A Learning-based Flash Translation Layer for Solid-State Drives", arXiv:2301.00072, 2022
- Jian Huang, Anirudh Badam, Laura Caulfield, Suman Nath, Sudipta Sengupta, Bikash Sharma, Moinuddin K. Qureshi, "FlashBlox: Achieving Both Performance Isolation and Uniform Lifetime for Virtualized SSDs", FAST 2017
- Aayush Gupta, Youngjae Kim, Bhuvan Urgaonkar, "DFTL: A Flash Translation Layer Employing Demand-based Selective Caching of Page-level Address Mappings", ASPLOS 2009

## TODO(검증 필요)
- LeaFTL 공개 코드로 순차·stride·무작위 트레이스를 돌려 segment 평균 길이와 표 크기를 재고, 계산 예의 섞인 경우 식과 비교한다.
- HMB를 지원하는 DRAM-less SSD에서 HMB 크기를 바꿔(리눅스 nvme 드라이버 설정) 4 KiB 무작위 읽기 지연이 어떻게 변하는지 측정한다.
- QEMU·FEMU 같은 ZNS 에뮬레이션에서 open zone 한도와 Finish 사용 여부에 따라 host 쪽 복사량과 처리량이 어떻게 바뀌는지 본다.
