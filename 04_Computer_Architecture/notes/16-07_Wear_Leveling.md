---
id: 16-07_Wear_Leveling
title: Wear Leveling — P/E 수명과 마모 분산
type: concept
domain: [storage]
status: draft
related: ["05-10_NAND_Flash", "16-03_FTL_Address_Translation_GC", "16-04_GC_Optimizations", "16-06_Mapping_Advanced", "16-08_NAND_Reliability_ECC", "16-01_SSD_Organization"]
source: ["Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/NAND_Flash/Cai-Mutlu_Flash-SSD-Errors-Mitigation-Recovery_ProcIEEE.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-ssd.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L21_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m8_address_translation_garbage_collection.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m9_flash_memory_ssds.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_FlashBlox.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2009_DFTL.pdf", "https://nvmexpress.org/wp-content/uploads/NVM-Express-1_4-2019.06.10-Ratified.pdf"]
---

# Wear Leveling — P/E 수명과 마모 분산
flash block은 정해진 횟수만큼만 지우고 다시 쓸 수 있으므로, FTL은 쓰기를 모든 block에 고르게 나눠 block들이 비슷한 시기에 닳게 한다.

## P/E cycle 수명과 셀 마모
- **P/E cycle**: block 하나를 한 번 지우고(erase) 다시 쓰는(program) 것이 1 cycle이다. block이 견디는 cycle 수가 그 block의 endurance다.
- **마모 원리**: program·erase 때 높은 전압으로 전자를 tunnel oxide 너머로 밀어 넣고 뺀다. 이를 반복하면 전자가 oxide 안에 갇히고 oxide 품질이 떨어진다.
- **눈에 보이는 결과**: P/E cycle이 늘수록 각 상태의 threshold voltage 분포가 오른쪽으로 밀리고 넓어진다. 이웃 상태와 겹치는 부분이 커져 raw bit error가 늘고, ECC가 고칠 수 있는 한도를 넘으면 그 block은 수명이 끝난다.
- **retention도 같이 나빠진다**: 닳은 셀은 전하를 더 빨리 잃는다. 오류 종류와 ECC·refresh는 [[16-08_NAND_Reliability_ECC]], 셀 구조와 SLC·MLC·TLC는 [[05-10_NAND_Flash]]에서 다룬다.

| 셀 종류 | endurance(P/E cycle) | 출처의 맥락 |
|---|---|---|
| SLC | 약 100k | OSTEP, ETH 강의 21 |
| 5x-nm MLC | 10k | ETH 강의 21 |
| 2x-nm MLC | 3k | ETH 강의 21 |
| 3-bit MLC(TLC) | 1k | ETH 강의 21 |

- **요구와 공급의 격차**: ETH 강의 21은 칩이 주는 P/E가 "수천 회"인데, 드라이브 전체를 하루 10번씩 5년 쓰는 엔터프라이즈 요구는 50k P/E를 넘는다고 정리한다. $10 \times 365 \times 5 = 18{,}250$회 전체 쓰기에 WAF가 3쯤 곱해지면(예) 이 정도가 된다.
- **실측은 정격보다 길 수 있다**: OSTEP은 제조사가 MLC block을 10,000 P/E로 정격하지만 실제 수명이 그보다 길다는 연구를 인용한다.

## 왜 고르게 닳게 해야 하나
- **수명은 가장 먼저 닳는 곳이 정한다**: 일부 block이 먼저 bad block이 되면 여분 block을 소모하고, 여분이 바닥나면 용량이나 OP를 지킬 수 없다.
- **불균형 지표**: block(또는 channel) $i$의 누적 erase 수를 $\sigma_i$라 하면 FlashBlox는 다음을 쓴다.

$$\xi = \frac{\sigma_{max}}{\sigma_{avg}}$$

- 이상적 wear leveling이면 $\xi = 1$이고, 실제 수명은 대략 이상적 수명의 $1/\xi$다. 수명은 최대 마모가 정하고 이상적 수명은 평균 마모가 정하기 때문이다.
- **로그 구조만으로는 부족하다**: out-of-place 쓰기와 GC가 쓰기를 어느 정도 퍼뜨리지만, 오래 안 바뀌는 cold 데이터가 든 block은 GC 대상이 되지 않아 자기 몫의 쓰기를 받지 않는다.
- **필요한 정보**: FTL은 block마다 erase count(EC)를 DRAM 메타데이터로 들고 있다. 이 값은 retention 관리 같은 신뢰성 기법도 함께 쓴다.

## Dynamic wear leveling
- **언제 동작하나**: 지금 쓰는 active block이 가득 차 free list에서 새 block을 고를 때 동작한다.
- **동작 순서**
	1. active block이 가득 차면 free list를 본다.
	2. free block 가운데 EC가 가장 작은 block을 고른다.
	3. 그 block을 erase해(또는 이미 지워져 있으면 바로) 새 active block으로 연다.
	4. GC로 회수한 block은 EC를 1 올리고 free list에 넣는다.
- **장점**: 추가 복사가 전혀 없다. 고르는 순서만 바꾸므로 WAF에 영향이 없다.
- **한계**: free list를 거치는 block 사이에서만 균형을 맞춘다. cold 데이터가 눌러앉은 block은 free list에 들어오지 않으므로 EC가 멈춘 채 남는다.
- **GC 정책과의 관계**: greedy GC는 valid page가 가장 적은 block만 고르므로 hot 데이터 block이 반복해서 뽑힌다. cost-benefit처럼 block 나이를 함께 보는 희생 선택이 마모 분산에 도움이 된다([[16-03_FTL_Address_Translation_GC]]).

## Static wear leveling
- **언제 동작하나**: 주기적으로, 또는 EC 차이가 임계값을 넘을 때 동작한다. 데이터가 안 바뀌어도 일부러 옮긴다.
- **동작 순서(임계값 방식의 예)**
	1. 일정 erase 횟수마다 $EC_{max} - EC_{min}$(또는 $EC_{max} - EC_{avg}$)을 계산한다.
	2. 차이가 임계값 $\Delta$ 이하면 아무것도 하지 않는다.
	3. 넘으면 EC가 가장 작으면서 valid 데이터가 든 block을 고른다. 이 데이터는 대개 오래 안 바뀐 cold 데이터다.
	4. 그 valid page들을 EC가 큰 free block으로 복사하고 매핑을 고친다. cold 데이터는 앞으로 덜 바뀌므로 닳은 block에 두어도 된다.
	5. 비워진 젊은 block을 지워 free list에 넣는다. 이제 hot 쓰기가 이 block을 쓴다.
- **변형**: hot 데이터와 cold 데이터의 위치를 통째로 맞바꾸는 hot/cold swapping이 있다. ETH 강의 20은 wear leveling 방법의 예로 이것을 든다.
- **임계값의 교환 관계**: $\Delta$를 작게 잡으면 $\xi$가 1에 가까워지지만 이동이 잦아 WAF가 커진다. 크게 잡으면 복사는 줄지만 불균형이 남는다.
- **단위**: 마모를 고르게 맞추는 단위가 작을수록 block별 수명의 분산이 작다(DFTL 배경 절). 대신 추적할 메타데이터와 이동 횟수가 늘어난다.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="block 8개의 erase count 막대그래프 두 개. 왼쪽은 dynamic wear leveling만 쓸 때 hot block만 닳고 cold block 세 개는 거의 안 닳는다. 오른쪽은 static wear leveling을 더해 모든 block이 비슷하게 닳는다">
<rect x="16" y="16" width="376" height="268" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="408" y="16" width="376" height="268" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="11" font-weight="700" fill="var(--fg)"><text x="28" y="36">dynamic WL만 — free block 중 EC 최소 선택</text><text x="420" y="36">static WL 추가 — cold 데이터를 옮김</text></g>
<g font-size="9" fill="var(--sub)"><text x="28" y="54">erase count(예)</text><text x="420" y="54">erase count(예)</text></g>
<g stroke-width="1">
	<rect x="40" y="95" width="30" height="135" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="82" y="102.5" width="30" height="127.5" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="124" y="87.5" width="30" height="142.5" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="166" y="98" width="30" height="132" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="208" y="92" width="30" height="138" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="250" y="221" width="30" height="9" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
	<rect x="292" y="224" width="30" height="6" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
	<rect x="334" y="222.5" width="30" height="7.5" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
	<rect x="432" y="140" width="30" height="90" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="474" y="143" width="30" height="87" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="516" y="137" width="30" height="93" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="558" y="144.5" width="30" height="85.5" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="600" y="138.5" width="30" height="91.5" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
	<rect x="642" y="147.5" width="30" height="82.5" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
	<rect x="684" y="146" width="30" height="84" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
	<rect x="726" y="149" width="30" height="81" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
</g>
<path d="M36 143 H330" stroke="var(--sub)" stroke-dasharray="4 3"/>
<text x="336" y="146" font-size="9" fill="var(--sub)">평균 58</text>
<g font-size="9" text-anchor="middle" fill="var(--fg)">
	<text x="55" y="91">90</text><text x="97" y="98">85</text><text x="139" y="83">95</text><text x="181" y="94">88</text><text x="223" y="88">92</text><text x="265" y="217">6</text><text x="307" y="220">4</text><text x="349" y="218">5</text>
	<text x="447" y="136">60</text><text x="489" y="139">58</text><text x="531" y="133">62</text><text x="573" y="140">57</text><text x="615" y="134">61</text><text x="657" y="143">55</text><text x="699" y="142">56</text><text x="741" y="145">54</text>
</g>
<g font-size="9" text-anchor="middle" fill="var(--sub)">
	<text x="55" y="246">B0</text><text x="97" y="246">B1</text><text x="139" y="246">B2</text><text x="181" y="246">B3</text><text x="223" y="246">B4</text><text x="265" y="246">B5</text><text x="307" y="246">B6</text><text x="349" y="246">B7</text>
	<text x="447" y="246">B0</text><text x="489" y="246">B1</text><text x="531" y="246">B2</text><text x="573" y="246">B3</text><text x="615" y="246">B4</text><text x="657" y="246">B5</text><text x="699" y="246">B6</text><text x="741" y="246">B7</text>
</g>
<g font-size="10" fill="var(--fg)">
	<text x="28" y="270">B5–B7은 cold 데이터가 눌러앉아 EC가 멈춘다 (ξ = 1.63)</text>
	<text x="420" y="270">cold 데이터를 닳은 block으로 옮겨 고르게 닳는다 (ξ = 1.07)</text>
</g>
</svg>
<figcaption class="figcap">그림 — 같은 총 쓰기량에서 dynamic만 쓴 경우와 static을 더한 경우의 block별 erase count(예시 값). 수명은 최대 마모가 정하므로 왼쪽은 이상적 수명의 약 61%, 오른쪽은 약 93%다.</figcaption>
</figure>

## 계산 예 1 — 용량·P/E·WAF로 TBW·DWPD
- **수명 모델**: Cai 외 서베이가 정리한 제조사 모델이다. $PEC$는 block당 P/E endurance, $OP$는 over-provisioning 비율, $WA$는 쓰기 증폭, $R_{compress}$는 압축률이다.

$$\text{Lifetime(years)} = \frac{PEC \times (1+OP)}{365 \times DWPD \times WA \times R_{compress}}, \qquad OP = \frac{\text{PBA 수} - \text{LBA 수}}{\text{LBA 수}}$$

- 분자는 드라이브가 견디는 전체 쓰기 횟수(full drive writes)이고, 분모는 1년에 쓰는 전체 쓰기 횟수다. 여기서 host 기준 총 쓰기량(TBW)과 DWPD를 끌어낸다($R_{compress}=1$).

$$TBW = \frac{C \times PEC \times (1+OP)}{WA}, \qquad DWPD = \frac{TBW}{C \times 365 \times \text{보증 연수}}$$

- **전제(예)**: 사용자 용량 $C = 1\ \text{TB}$, TLC $PEC = 3000$, $OP = 7\%$, $WA = 2.5$, 보증 5년.
	1. 견디는 전체 쓰기 횟수: $3000 \times 1.07 = 3210$회.
	2. NAND에 쓸 수 있는 총량: $1\ \text{TB} \times 3210 = 3210\ \text{TB}$.
	3. host 기준 TBW: $3210 / 2.5 = 1284\ \text{TB}$.
	4. 5년 DWPD: $1284 / (1 \times 365 \times 5) \approx 0.70$.
	5. 반대로 DWPD 1로 쓰면 수명은 $3210 / (365 \times 1 \times 2.5) \approx 3.5$년이다.
- **OP를 키운 경우(예)**: 같은 1 TB 사용자 용량에 $OP = 28\%$를 주고 그 덕에 $WA = 1.5$가 됐다면 $TBW = 3000 \times 1.28 / 1.5 = 2560\ \text{TB}$, DWPD ≈ 1.40이다. NAND를 더 싣는 원가로 수명을 두 배 산 셈이다.
- **WA = 1이면**: $TBW = 3210\ \text{TB}$다. NVMe의 Endurance Estimate 필드가 바로 이 가정(쓰기 증폭 1)으로 Endurance Group이 견딜 총 쓰기 바이트를 10억 바이트 단위로 보고한다.
- **wear leveling이 불완전하면**: 위 식은 모든 block이 평균만큼 닳는다고 본다. $\xi = 1.25$면 실제 TBW는 약 $1284 / 1.25 \approx 1027\ \text{TB}$다.
- 서베이는 DWPD가 읽기 위주 응용에서 보통 1 미만이고, 쓰기 위주 응용에서는 5를 넘을 수 있다고 적는다.

## 계산 예 2 — wear leveling이 WAF를 늘리는 대가
- **WAF에 들어가는 항**: static wear leveling의 복사도 NAND 쓰기다. host 쓰기 $H$, GC 복사 $G$, wear leveling 복사 $W$일 때

$$WAF = \frac{H + G + W}{H}$$

- **전제(예)**: $H = 100\ \text{GB}$, $G = 150\ \text{GB}$, $W = 10\ \text{GB}$.
	1. wear leveling 없을 때 $WAF = 250/100 = 2.5$, 있을 때 $260/100 = 2.6$이다.
	2. 계산 예 1의 조건이면 TBW는 $3210/2.6 \approx 1235\ \text{TB}$로 약 4% 준다.
	3. 대신 static wear leveling을 빼서 $\xi$가 2가 되면(예) TBW는 $1284/2 = 642\ \text{TB}$로 절반이 된다.
- 결론은 적은 복사로 큰 불균형을 막는 쪽이 이득이라는 것이다. 다만 cold block이 많고 임계값이 작으면 $W$가 빠르게 커진다.
- **이동 한 번의 지연(예)**: ETH P&S 모듈 8의 가정(block당 576 page, $t_R = 100\ \mu\text{s}$, $t_{PROG} = 700\ \mu\text{s}$, $t_{BERS} = 5\ \text{ms}$)으로 꽉 찬 cold block 하나를 옮기면 $576 \times 800\ \mu\text{s} + 5\ \text{ms} \approx 466\ \text{ms}$다. 한 번에 하면 GC처럼 꼬리 지연을 만들므로 쉬는 시간에 하거나 page 몇 개씩 나눠 한다([[16-04_GC_Optimizations]]).

## 계산 예 3 — NVMe SMART 값으로 마모 읽기
- **Data Units Written**: host가 쓴 512 B 단위 수를 1,000 단위로 올림해 보고한다. 값이 2,500,000이면 $2{,}500{,}000 \times 1000 \times 512\ \text{B} = 1.28\ \text{TB}$다.
- **Percentage Used**: 실제 사용량과 제조사의 수명 예측으로 낸 vendor specific 추정 수명 소모율이다. 100은 추정 endurance를 다 썼다는 뜻이지 고장을 뜻하지 않으며, 100을 넘을 수 있다.
- **실측 DWPD(예)**: 1 TB 드라이브에서 30일 동안 Data Units Written이 1.28 TB 늘었다면 $1.28 / (1 \times 30) \approx 0.043$ DWPD다.
- **WAF는 SMART만으로 안 나온다**: Data Units Written은 host 쪽 쓰기다. NAND 쓰기량은 vendor 로그에 따로 있을 때만 WAF를 계산할 수 있다([[05-13_SSD_File_Systems]]).

## 설계 선택지와 대가
| 선택 | 이득 | 대가 |
|---|---|---|
| dynamic만 | 추가 복사 없음 | cold block 불균형이 남음 |
| static 추가 | $\xi$가 1에 가까워짐 | 복사만큼 WAF·지연 증가 |
| 작은 임계값 $\Delta$ | 고른 마모 | 잦은 이동 |
| 큰 임계값 $\Delta$ | 이동 적음 | 수명 손실 |
| 큰 OP | WA 감소, 여유 block 증가 | NAND 원가 |
| channel·die 전용 배정 | tenant 간 성능 격리 | channel 사이 마모 불균형 |

- **wear leveling과 격리의 충돌**: 데이터를 모든 channel에 흩으면 마모는 고르지만 tenant끼리 GC와 쓰기가 간섭한다. channel을 나눠 주면 간섭은 끊기지만 쓰기 많은 tenant의 channel이 먼저 닳는다.
- **wear leveling과 hot/cold 분리의 관계**: hot/cold 분리([[16-04_GC_Optimizations]])는 GC 복사를 줄이지만 cold block을 더 오래 묶어 둔다. 그래서 분리가 잘될수록 static wear leveling이 더 필요하다.
- **host에 FTL이 있을 때**: open-channel처럼 host가 배치를 정하면 wear leveling도 host가 맡거나 장치와 나눠 맡아야 한다([[16-06_Mapping_Advanced]]).

## 대표 연구 — FlashBlox
- **문제**: 여러 tenant가 SSD를 나눠 쓸 때 성능 격리를 하려고 channel·die를 전용으로 주면, tenant마다 쓰기 속도가 달라 channel이 서로 다른 속도로 닳는다. 원문 측정에서 TPC-C를 맡은 channel은 TPC-E를 맡은 channel보다 12배 빨리 닳았다.
- **기존 한계**: 기존 SSD는 모든 영역을 고르게 닳게 하려고 데이터를 모든 channel에 흩는다. 이 방식은 격리를 깨고, 병렬 구조를 드러내는 인터페이스는 channel 간 wear leveling을 어렵게 만든다.
- **아이디어**: 짧은 시간 단위로는 channel 사이 마모 차이를 허용하고, 긴 주기로 지금까지 가장 많이 닳은 channel과 최근 마모 속도가 가장 낮은 channel을 맞바꾼다. vSSD 안쪽 마모는 기존 장치 wear leveling이, vSSD 사이 마모는 host 쪽 관리자가 맡는다.
- **결과**: open-channel SSD에 구현해 99번째 백분위 지연을 최대 3.1배 줄였다. 모든 쓰기를 한 channel에 몰아넣는 적대적 워크로드에서도 이상적 수명의 95%를 지켰다.

### 계산 예 — channel 교환 주기(원문 분석)
- **최악 조건**: 모든 쓰기가 channel 하나로 가면 교환 전 $\xi = N$이다($N$은 channel 수).
- **분석 결과**: $\xi \le 1 + \delta$를 지키려면 수명의 앞쪽 $\alpha L$ 기간 안에 약 $N/\delta$번 교환하면 된다.
- **원문 수치**: $N = 16$, $\delta = 0.1$, $\alpha = 0.9$, 수명 5년이면 12일에 한 번 교환한다. 한 번 교환에 SSD의 $2/16$을 지우는데, 이는 일반 SSD의 3,000–10,000 P/E 예산에 비하면 무시할 만하다.
- 원문은 이 수치가 최악 조건 기준이며, 실제 워크로드에서는 쓰기 패턴에 맞춰 적응적으로 교환해 횟수를 더 줄인다고 적는다.

## 출처
- ETH Zürich Computer Architecture Fall 2026 강의 20 — Flash Memory and Solid-State Drives I, 강의 21 — Flash Memory and Solid-State Drives II (Mutlu)
- ETH Zürich P&S Modern Storage Systems 2026 모듈 8 — Address Mapping & Garbage Collection, 모듈 9 — Flash Memory SSDs (Nadig, Sadrosadati, Mutlu)
- Arpaci-Dusseau, *OSTEP* 44장 Flash-based SSDs (44.4 Reliability, 44.10 Wear Leveling)
- Yu Cai, Saugata Ghose, Erich F. Haratsch, Yixin Luo, Onur Mutlu, "Error Characterization, Mitigation, and Recovery in Flash-Memory-Based Solid-State Drives", Proceedings of the IEEE 2017
- NVM Express Base Specification Revision 1.4 (2019) — SMART / Health Information 로그, Endurance Group 로그
- Jian Huang, Anirudh Badam, Laura Caulfield, Suman Nath, Sudipta Sengupta, Bikash Sharma, Moinuddin K. Qureshi, "FlashBlox: Achieving Both Performance Isolation and Uniform Lifetime for Virtualized SSDs", FAST 2017
- Aayush Gupta, Youngjae Kim, Bhuvan Urgaonkar, "DFTL: A Flash Translation Layer Employing Demand-based Selective Caching of Page-level Address Mappings", ASPLOS 2009

## TODO(검증 필요)
- MQSim 같은 시뮬레이터에서 cold 데이터 비율과 static wear leveling 임계값 $\Delta$를 바꿔 $\xi$와 WAF를 함께 측정하고, 계산 예 2의 교환 관계를 확인한다.
- 실제 NVMe SSD에서 일정 기간 Data Units Written과 Percentage Used 변화를 기록해, 제조사 TBW 정격과 계산 예 1의 식이 맞는지 비교한다.
- hot/cold가 극단적으로 갈린 트레이스(예: 10% LBA에 90% 쓰기)로 dynamic만 쓴 경우와 static을 더한 경우의 block별 EC 분포를 그려 본다.
