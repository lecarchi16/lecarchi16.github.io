---
id: 16-04_GC_Optimizations
title: GC 최적화 — 데이터 배치·스케줄링·TRIM
type: concept
domain: [storage]
status: draft
related: ["16-03_FTL_Address_Translation_GC", "05-13_SSD_File_Systems", "16-02_Advanced_NAND_Commands", "16-06_Mapping_Advanced", "16-07_Wear_Leveling", "16-09_Cross_Layer_NVMe", "16-10_Storage_Security", "03-03_Simulation_Methodology"]
source: ["Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m8_address_translation_garbage_collection.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L21_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_F2025/해설_KR/L16_해설.md", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-ssd.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-lfs.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/warm-flash-write-hotness-aware-retention-management_msst15.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/FLIN-fair-and-high-performance-NVMe-SSD-scheduling_isca18.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/MQSim-SSD-simulation-framework_fast18.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_FlashBlox.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Song_Characterizing_Emulating_FDP.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_FDP_SSD의_Persistently.pdf"]
---

# GC 최적화 — 데이터 배치·스케줄링·TRIM
GC 비용은 victim에 남은 valid page 수와 GC가 사용자 요청을 막는 시간으로 정해진다. 최적화는 셋으로 나뉜다: 수명이 같은 데이터를 모아 victim을 비게 만들기, 쓸모없는 page를 미리 알려 복사를 줄이기, GC를 쪼개고 미뤄 요청 지연을 숨기기다.

## 무엇을 줄이려는가

[[16-03_FTL_Address_Translation_GC]]의 두 식이 출발점이다.

$$\text{WAF}=\frac{1}{1-u},\qquad T_{GC}=n_{valid}\times(t_R+t_{PROG})+t_{BERS}$$

| 줄일 것 | 손잡이 | 이 노트의 절 |
|---|---|---|
| victim valid 비율 $u$ | 수명별 데이터 분리 | hot/cold 분리, multi-stream·FDP |
| 보존할 필요 없는 page | 삭제 사실 통지 | TRIM |
| 요청이 GC 뒤에서 기다리는 시간 | GC 시점·단위 조절 | 지연 꼬리, GC 스케줄링 |
| 한 tenant의 GC가 남에게 주는 피해 | 자원 분리·스케줄러 | 다중 tenant 격리 |

## hot/cold 데이터 분리

<figure>
<svg viewBox="0 0 800 250" role="img" aria-label="hot과 cold page를 한 block에 섞으면 hot 갱신 뒤 valid 절반이 남아 복사가 생기고, 나눠 쓰면 hot block은 전부 invalid가 되어 복사 없이 erase된다">
<text x="16" y="24" font-size="11" font-weight="700" fill="var(--fg)">섞어 쓰기 — hot·cold가 한 block에</text>
<text x="28" y="49" font-size="10" fill="var(--fg)">쓰기 직후</text>
<text x="28" y="79" font-size="10" fill="var(--fg)">hot 갱신 뒤</text>
<rect x="130" y="34" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="142" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="158" y="34" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="170" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="186" y="34" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="198" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="214" y="34" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="226" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="242" y="34" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="254" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="270" y="34" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="282" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="298" y="34" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="310" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="326" y="34" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="338" y="49" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="130" y="64" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="142" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="158" y="64" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="170" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="186" y="64" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="198" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="214" y="64" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="226" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="242" y="64" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="254" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="270" y="64" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="282" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="298" y="64" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="310" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="326" y="64" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="338" y="79" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<text x="370" y="79" font-size="10" fill="var(--sub)">victim valid 4/8 → GC 때 4 page 복사, WAF 2</text>
<text x="16" y="116" font-size="11" font-weight="700" fill="var(--fg)">나눠 쓰기 — hot block과 cold block을 따로</text>
<text x="28" y="141" font-size="10" fill="var(--fg)">쓰기 직후</text>
<text x="28" y="171" font-size="10" fill="var(--fg)">hot 갱신 뒤</text>
<rect x="130" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="142" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="158" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="170" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="186" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="198" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="214" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="226" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="242" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="254" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="270" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="282" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="298" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="310" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="326" y="126" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="338" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<rect x="370" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="382" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="398" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="410" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="426" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="438" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="454" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="466" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="482" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="494" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="510" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="522" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="538" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="550" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="566" y="126" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="578" y="141" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="130" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="142" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="158" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="170" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="186" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="198" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="214" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="226" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="242" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="254" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="270" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="282" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="298" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="310" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="326" y="156" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="338" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<rect x="370" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="382" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="398" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="410" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="426" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="438" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="454" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="466" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="482" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="494" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="510" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="522" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="538" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="550" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<rect x="566" y="156" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="578" y="171" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<text x="614" y="141" font-size="10" fill="var(--sub)">hot block: valid 0 → 복사 0</text>
<text x="614" y="171" font-size="10" fill="var(--sub)">cold block: GC 대상 아님</text>
<rect x="130" y="196" width="24" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="142" y="211" font-size="9" text-anchor="middle" fill="var(--fg)">H</text>
<text x="162" y="211" font-size="9" fill="var(--sub)">valid hot</text>
<rect x="240" y="196" width="24" height="22" rx="4" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/><text x="252" y="211" font-size="9" text-anchor="middle" fill="var(--fg)">C</text>
<text x="272" y="211" font-size="9" fill="var(--sub)">valid cold</text>
<rect x="354" y="196" width="24" height="22" rx="4" fill="var(--inset)" stroke="var(--sub)" stroke-dasharray="3 2"/><text x="366" y="211" font-size="9" text-anchor="middle" fill="var(--fg)">I</text>
<text x="386" y="211" font-size="9" fill="var(--sub)">invalid</text>
<text x="16" y="240" font-size="10" fill="var(--fg)">같은 쓰기라도 수명이 같은 데이터끼리 모으면 victim이 거의 빈 채로 나온다</text>
</svg>
<figcaption class="figcap">그림 — hot과 cold를 섞으면 hot이 갱신된 뒤에도 cold가 valid로 남아 GC가 매번 복사하고, 나눠 쓰면 hot block은 통째로 invalid가 되어 복사 없이 erase된다</figcaption>
</figure>

- **왜 섞으면 손해인가.** hot page는 곧 다시 쓰여 invalid가 되지만, 옆의 cold page는 valid로 남는다. 그 block이 victim이 될 때마다 cold page를 다시 복사한다.
- **계산 예(예: block 256 page, 절반 hot·절반 cold, hot은 모두 갱신됨).**
	- 섞은 경우: victim의 $u=128/256=0.5$라 GC 한 번에 128 page를 복사하고, 이 block에서 WAF는 $1/(1-0.5)=2$다.
	- 나눈 경우: hot block은 $u\approx0$이라 복사 없이 erase하고 WAF는 1에 가깝다. cold block은 갱신이 드물어 victim이 될 일이 거의 없다.
	- 섞은 경우 cold page 하나가 GC를 10번 겪으면 같은 데이터를 10번 다시 쓴다.
- **hot을 어떻게 알아내나.** 최근 쓰기 시점·횟수로 FTL이 스스로 추정하거나(WARM의 queue 방식), host가 수명 힌트를 준다(multi-stream·FDP).
- **분리한 뒤 정책도 나눈다.** cold 영역은 greedy GC, hot 영역은 오래된 block부터 치우는 순서 GC가 잘 맞는다.
	- hot 영역을 block 순서대로 쓰고 순서대로 치우면, 가장 오래된 block은 대부분 invalid이고 P/E도 고르게 쌓인다(WARM).
- **대가.** 잘못 분류하면 cold가 hot block에 섞여 그 block의 $u$가 올라간다. 그룹을 너무 잘게 나누면 열린 block이 늘어 병렬성·공간 활용이 나빠진다([[05-13_SSD_File_Systems]]).
- **cost-benefit victim 선택과 같은 직관이다.** hot block은 기다리면 저절로 비고, cold block은 일찍 치워도 손해가 적다.

## host가 수명을 알려 주는 인터페이스 — multi-stream·FDP

FTL 혼자서는 쓰기 직후에 그 데이터가 얼마나 살지 알기 어렵다. 파일 시스템·DB는 알고 있으므로(예: LSM-tree의 level별 SST 파일), 그 정보를 장치로 넘기는 인터페이스가 생겼다.

| 방식 | host가 주는 것 | GC는 누가 | 특징 |
|---|---|---|---|
| multi-stream | 쓰기에 stream 표식 | 장치 | 가볍지만 물리적 격리를 보장하지 않는다 |
| FDP(NVMe) | reclaim unit handle(RUH) 지정 | 장치 | 기존 block 인터페이스를 유지한다 |
| ZNS | zone에 순차 쓰기·reset | host | WAF를 크게 줄이지만 응용 수정이 크다 |

- **FDP 용어.** reclaim unit(RU)은 여러 NAND block으로 된 쓰기 단위, reclaim group(RG)은 RU를 묶은 단위(보통 die 집합)다. host는 쓰기마다 RUH를 골라 수명이 비슷한 데이터를 같은 RU로 보낸다.
- **GC 때 격리를 유지하느냐가 갈린다.** Initially Isolated는 처음 쓸 때만 나누고 GC 때는 같은 RG의 다른 RU로 섞일 수 있다. Persistently Isolated는 GC로 옮길 때도 원래 RUH의 RU로 보낸다.
- **near-1 WAF는 보장이 아니다.** RUH 구분이 실제 수명과 맞을 때만 WAF가 1 근처로 가고, 오분류·RUH 사이 간섭·불리한 무효화 패턴에서는 깨진다.
- FDP 측정 사례와 ZNS·FDP의 차이는 [[05-13_SSD_File_Systems]], ZNS·open-channel 같은 host 쪽 매핑은 [[16-06_Mapping_Advanced]]에 있다.

## TRIM — 지워진 데이터를 장치에 알리기

- **문제.** 파일을 지워도 파일 시스템이 메타데이터만 고치면, FTL에게 그 LBA의 page는 여전히 valid다. GC는 죽은 데이터를 계속 복사한다.
- **TRIM(ATA)·UNMAP(SCSI)·discard(Linux)는 "이 LBA 범위는 더 이상 안 쓴다"는 통지다.** FTL은 매핑을 지우고 해당 page를 invalid로 바꾼다([[05-10_NAND_Flash]]의 page FSM).
- **계산 예(예: victim block 256 page, page 복사 800 µs).**
	- TRIM 없이: FTL이 보기에 valid 40%라 102 page를 복사한다.
	- 그중 절반이 host가 이미 지운 파일이고 TRIM으로 알렸다면 valid 20%, 51 page만 복사한다.
	- 복사 시간은 $51\times0.8\,\text{ms}=40.8\,\text{ms}$ 줄고, 이 victim에서 WAF는 $1/(1-0.4)\approx1.67$에서 $1/(1-0.2)=1.25$로 내려간다.
- **빈 공간이 OP처럼 동작하게 만든다.** 논리 용량을 다 쓰지 않은 drive라도 TRIM이 없으면 FTL에게는 꽉 찬 drive다.
- **주의.** TRIM은 즉시 erase나 안전 삭제를 보장하지 않는다. 데이터 잔존 문제는 [[16-10_Storage_Security]]에서 본다.

## GC가 지연 꼬리를 만드는 원리

<figure>
<svg viewBox="0 0 800 220" role="img" aria-label="한 번에 하는 GC에서는 읽기가 복사와 erase 전체를 기다리고, 나눠서 하는 GC에서는 page 복사 하나만 기다린 뒤 처리되는 시간축 비교">
<defs><marker id="gco1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="66" font-size="11" font-weight="700" fill="var(--fg)">한 번에 GC</text>
<text x="16" y="146" font-size="11" font-weight="700" fill="var(--fg)">나눠서 GC</text>
<rect x="120" y="48" width="470" height="28" rx="5" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/>
<text x="355" y="66" font-size="10" text-anchor="middle" fill="var(--fg)">valid 29 page 복사 — 23.2 ms</text>
<rect x="594" y="48" width="96" height="28" rx="5" fill="var(--cmp)" stroke="var(--cmp)" fill-opacity="0.3"/>
<text x="642" y="66" font-size="10" text-anchor="middle" fill="var(--fg)">erase 5 ms</text>
<rect x="694" y="48" width="30" height="28" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="709" y="66" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">R</text>
<path d="M170 34 V48" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
<text x="170" y="30" font-size="9" text-anchor="middle" fill="var(--accent)">읽기 도착</text>
<path d="M170 88 H690" fill="none" stroke="var(--sub)" marker-end="url(#gco1)"/>
<text x="430" y="102" font-size="10" text-anchor="middle" fill="var(--sub)">대기 — 남은 GC 전부(최대 28.2 ms)</text>
<rect x="120" y="128" width="40" height="28" rx="5" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/>
<text x="140" y="146" font-size="9" text-anchor="middle" fill="var(--fg)">복사</text>
<rect x="164" y="128" width="24" height="28" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="176" y="146" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">R</text>
<rect x="192" y="128" width="40" height="28" rx="5" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/>
<text x="212" y="146" font-size="9" text-anchor="middle" fill="var(--fg)">복사</text>
<rect x="236" y="128" width="24" height="28" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="248" y="146" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">R</text>
<rect x="264" y="128" width="40" height="28" rx="5" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/>
<text x="284" y="146" font-size="9" text-anchor="middle" fill="var(--fg)">복사</text>
<rect x="308" y="128" width="24" height="28" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="320" y="146" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">R</text>
<text x="351" y="146" font-size="12" text-anchor="middle" fill="var(--sub)">…</text>
<rect x="370" y="128" width="40" height="28" rx="5" fill="var(--mem)" stroke="var(--mem)" fill-opacity="0.25"/>
<text x="390" y="146" font-size="9" text-anchor="middle" fill="var(--fg)">복사</text>
<rect x="414" y="128" width="100" height="28" rx="5" fill="var(--cmp)" stroke="var(--cmp)" fill-opacity="0.3"/>
<text x="464" y="146" font-size="10" text-anchor="middle" fill="var(--fg)">erase 5 ms</text>
<rect x="518" y="128" width="24" height="28" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="530" y="146" font-size="10" text-anchor="middle" font-weight="700" fill="var(--fg)">R</text>
<path d="M282 114 V128" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
<text x="282" y="110" font-size="9" text-anchor="middle" fill="var(--accent)">읽기 도착</text>
<path d="M282 168 H306" fill="none" stroke="var(--sub)" marker-end="url(#gco1)"/>
<text x="294" y="184" font-size="10" text-anchor="middle" fill="var(--sub)">대기 ≤ 0.8 ms</text>
<text x="464" y="184" font-size="10" text-anchor="middle" fill="var(--sub)">erase 중 도착하면 ≤ 5 ms</text>
<text x="16" y="210" font-size="10" fill="var(--fg)">총 GC 일은 같고, 사용자 요청이 끼어들 수 있는 틈만 page 복사 단위로 잘게 만든다</text>
</svg>
<figcaption class="figcap">그림 — 한 번에 하는 GC는 도착한 읽기(R)를 복사와 erase가 다 끝날 때까지 세워 두고, 나눠서 하는 GC는 지금 하던 page 복사 하나만 끝내고 읽기를 처리한다(가로 길이는 축척이 아니다)</figcaption>
</figure>

- **원인.** GC 중인 die는 복사·erase에 묶여 있어, 같은 die로 가는 읽기가 그 작업이 끝날 때까지 기다린다. 평균은 조금 오르지만 꼬리(p99·p99.9)가 크게 늘어난다.
- **계산 모델(예:).** 읽기는 무작위 시점에 도착하고, die는 시간의 $f=2\%$ 동안 GC 중이다. GC 중에 도착한 읽기는 지금 실행 중인 단위 작업의 남은 시간만큼 기다린다(남은 시간은 그 작업 길이 안에서 균등).
- **noisy neighbor.** 쓰기를 많이 하는 tenant가 GC를 일으키면, 같은 die를 쓰는 읽기 위주 tenant가 그 대기를 떠안는다.

**한 번에 하는 GC(atomic).** GC 한 번이 $G$ = 28.2 ms([[16-03_FTL_Address_Translation_GC]]의 예)라면 대기 $W$의 꼬리는 다음과 같다.

$$P(W>x)=f\left(1-\frac{x}{G}\right),\quad 0\le x\le G$$

- p99: $0.02(1-x/28.2)=0.01$에서 $x=14.1$ ms다.
- p99.9: $0.02(1-x/28.2)=0.001$에서 $x\approx26.8$ ms다.
- 읽기 자체 100 µs보다 각각 140배, 270배 길다.

**나눠서 하는 GC(progressive).** 같은 일을 page 복사 29번(각 0.8 ms)과 erase 1번(5 ms)으로 쪼개고 그 사이에 요청을 끼운다.

- 읽기가 복사에 걸릴 확률은 $0.02\times23.2/28.2\approx0.0165$, erase에 걸릴 확률은 $0.02\times5/28.2\approx0.0035$다.
- p99: $0.0035(1-x/5)+0.0165(1-x/0.8)=0.01$을 풀면 $x\approx0.47$ ms다.
- p99.9: 0.8 ms 위로는 erase 구간만 남아 $0.0035(1-x/5)=0.001$에서 $x\approx3.6$ ms다.
- 남은 꼬리는 erase가 만든다. erase suspend로 erase 중에도 읽기를 끼우면 더 줄어든다([[16-02_Advanced_NAND_Commands]]).
- 평균 대기도 atomic $0.02\times14.1\approx0.28$ ms에서 progressive 약 0.015 ms로 줄어든다.

## GC 스케줄링 — background·progressive·preemptive

| 기법 | 동작 | 이득 | 대가 |
|---|---|---|---|
| foreground GC | free block이 바닥나면 쓰기 경로에서 바로 | 구현 단순 | 그 쓰기와 뒤 요청이 GC를 통째로 기다림 |
| background GC | idle 시간에 미리 | 요청과 덜 겹침 | idle 예측이 틀리면 요청과 충돌 |
| progressive GC | page 단위로 쪼개 요청과 번갈아 | 지연 꼬리 감소 | 총 GC 시간이 길어지고 free block이 천천히 회복 |
| preemptive GC | 요청이 오면 GC를 멈추고 먼저 처리 | 읽기 지연 보호 | free 공간이 문턱 아래면 선점할 수 없음 |

- **background GC의 함정은 premature GC다.** 미리 복사한 page를 host가 곧 덮어쓰면 그 복사는 헛일이 된다.
	- 예: idle 시간에 valid 50 page를 옮겼는데 그중 40%가 곧 갱신되면 20 page 쓰기가 낭비다. 기다렸다면 그 block의 $u$가 더 낮아졌을 것이다.
- **preemptive GC는 문턱을 둔다.** FLIN 논문이 비교한 semi-preemptive GC는 free page 수가 문턱(GC_hard)보다 많을 때만 사용자 요청이 GC를 선점하게 한다.
	- 쓰기가 많이 밀려 free 공간이 줄면 선점이 꺼져, 쓰기 위주 상황에서는 효과가 작다.
- **NAND 명령이 받쳐 준다.** program/erase suspend는 긴 작업 중간에 읽기를 끼우고, copyback은 복사 데이터를 컨트롤러로 꺼내지 않는다([[16-02_Advanced_NAND_Commands]]).
- **스케줄러가 GC 트랜잭션을 따로 다룬다.** chip별 queue에 사용자 읽기·쓰기 queue와 GC 읽기·쓰기 queue를 따로 두고 우선순위를 정한다([[16-09_Cross_Layer_NVMe]]).

## 다중 tenant에서 GC 격리

- **GC 수요는 tenant마다 다르다.** 쓰기 강도가 높은 흐름일수록 GC를 많이 일으키고, 그 GC가 다른 흐름의 flash 트랜잭션을 막는다.
- **스케줄링으로 줄이기.** 사용자 queue가 비었을 때만 GC 트랜잭션을 내보내고, 읽기가 오면 GC 쓰기를 선점한다(FLIN).
- **자원 분리로 없애기.** tenant마다 channel·die를 따로 주면 한 tenant의 GC가 다른 tenant의 die를 점유하지 않는다(FlashBlox).
	- 대신 tenant마다 마모 속도가 달라지므로, 수명 균형은 더 긴 주기로 따로 맞춰야 한다([[16-07_Wear_Leveling]]).
- **block을 공유하지 않는 배치도 돕는다.** tenant끼리 block을 나누면 garbage가 소수의 block에 몰려 GC가 효율적이 된다.

## 설계 선택지와 대가

| 선택 | 얻는 것 | 치르는 것 |
|---|---|---|
| FTL 자체 hot/cold 추정 | host 수정 없음 | 추정용 메타데이터, 오분류 위험 |
| host 힌트(multi-stream·FDP) | 수명 정보가 정확해짐 | 응용·파일 시스템 연동, RUH 자원 제한 |
| ZNS | 장치 내부 GC 제거에 가까움 | host가 zone 관리와 compaction을 떠안음 |
| TRIM 적극 사용 | 복사량·WAF 감소 | 명령 처리 비용, 일괄 처리 시 순간 지연 |
| progressive·preemptive GC | p99·p99.9 대폭 감소 | free block 회복이 늦어 쓰기 폭주 때 foreground GC로 밀림 |
| tenant별 channel·die 할당 | GC 간섭 제거 | 대역폭 상한이 할당량에 묶이고 마모 불균형 |
| OP 확대 | 모든 기법의 여유를 키움 | 보이는 용량 감소 |

## 대표 연구

**WARM — write-hot 데이터를 물리적으로 모으기 (2015)**

- 문제: retention time을 줄이면 flash 수명이 늘지만, 데이터 보존을 지키려는 refresh가 추가 P/E를 써서 이득을 깎는다.
- 기존 한계: hot page와 cold page가 한 block에 섞이면 cold page 때문에 block 전체가 긴 retention을 보장해야 한다.
- 아이디어: hot queue와 cooldown window를 둔 두 개의 가상 queue로 write-hot page를 찾아 hot pool block에 모은다. hot pool은 순서대로 쓰고 가장 오래된 block부터 GC하며, cold pool은 greedy GC를 쓴다.
- 결과: refresh 없이 WARM만으로 수명이 평균 3.24배, adaptive refresh와 함께 쓰면 12.9배(refresh만 쓴 경우의 1.21배)였고 성능 손실은 평균 1.3%였다.

**FLIN — GC를 간섭원으로 다루는 SSD 스케줄러**

- 문제: NVMe가 OS의 I/O scheduler를 건너뛰면서 tenant 사이 공정성 장치가 사라졌다.
- 기존 한계: 실제 MQ-SSD 4종에서 찾은 간섭원 넷 중 하나가 GC 수요 차이이고, semi-preemptive GC도 공정성을 조금밖에 높이지 못했다.
- 아이디어: SSD 펌웨어 안의 3단계 스케줄러가 네 간섭원을 모두 다루고, GC 트랜잭션은 사용자 slot이 비었을 때 내보내며 읽기가 오면 GC 쓰기를 선점한다.
- 결과: 최신 스케줄러 대비 공정성 70%, 성능 47% 개선(평균)이고 추가 저장 공간은 0.06% 미만이다.

**FlashBlox — channel·die를 나눠 GC 간섭 없애기 (FAST 2017)**

- 문제: 여러 tenant가 한 SSD를 쓰면 남의 쓰기와 GC 때문에 tail latency가 커진다.
- 기존 한계: 기존 FTL은 모든 영역을 고르게 닳게 하려고 데이터를 전 channel·die에 흩어, 자원 격리와 균일 마모가 충돌한다.
- 아이디어: 가상 SSD마다 전용 channel·die를 주고, 마모 차이는 짧은 시간에는 허용하되 긴 주기로 맞춘다.
- 결과: 마모는 균일하게 유지하면서 99번째 백분위 지연을 software 격리 가상 SSD 대비 최대 3.1배 줄였다.

**WARP — FDP SSD 특성 분석과 에뮬레이터 (FAST 2026)**

- 문제: FDP는 WAF를 줄인다고 하지만 장치마다 결과가 크게 다르다.
- 기존 한계: 실제 장치는 RUH별 증폭·GC victim 선택·자원 공유를 보여 주지 않는다.
- 아이디어: 여러 장치·워크로드를 측정하고, 내부 정책을 설정할 수 있는 공개 FDP 에뮬레이터로 재현한다. GC를 "어느 RUH에서 회수할지"와 "그 안의 어느 RU를 회수할지"로 나눠 정책을 탐색한다.
- 결과: RUH 격리가 객체 수명과 맞으면 WAF가 1 근처로 유지되지만, 오분류·RUH 간섭(Noisy RUH)·불리한 무효화에서는 깨진다.

**FDP 격리 모드 비교 — RocksDB 워크로드 (서강대)**

- 문제: FDP 명세의 Initially Isolated와 Persistently Isolated가 WAF·지연에 주는 차이가 체계적으로 측정되지 않았다.
- 기존 한계: LSM-tree 저장소는 수명이 다른 SST 파일이 같은 block에 섞여 GC 효율이 떨어진다.
- 아이디어: FEMU 기반 FDP 에뮬레이터에 두 GC 모드를 구현하고 RocksDB에서 YCSB로 비교한다.
- 결과: 저부하에서는 차이가 작았고, 고부하에서 Persistently Isolated가 WAF 약 10%, 평균 지연 약 6% 낮았다.

## 출처

- ETH Zürich P&S Understanding and Designing Modern Storage Systems 2026, 모듈 8 — Address Mapping & Garbage Collection.
- ETH Zürich Computer Architecture Fall 2026, L20 — Flash Memory and Solid-State Drives I, L21 — Flash Memory and Solid-State Drives II(한국어 해설 포함).
- ETH Zürich Computer Architecture Fall 2025, L16 — Flash Memory and Solid State Drives(한국어 해설).
- Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*, 44장 Flash-based SSDs, 43장 Log-structured File Systems.
- Y. Luo, Y. Cai, S. Ghose, J. Choi, O. Mutlu, "WARM: Improving NAND Flash Memory Lifetime with Write-hotness Aware Retention Management", IEEE, 2015.
- A. Tavakkol, M. Sadrosadati, S. Ghose, J. S. Kim, Y. Luo, Y. Wang, N. Mansouri Ghiasi, L. Orosa, J. Gómez-Luna, O. Mutlu, "FLIN: Enabling Fairness and Enhancing Performance in Modern NVMe Solid State Drives".
- A. Tavakkol, J. Gómez-Luna, M. Sadrosadati, S. Ghose, O. Mutlu, "MQSim: A Framework for Enabling Realistic Studies of Modern Multi-Queue SSD Devices".
- J. Huang, A. Badam, L. Caulfield, S. Nath, S. Sengupta, B. Sharma, M. K. Qureshi, "FlashBlox: Achieving Both Performance Isolation and Uniform Lifetime for Virtualized SSDs", FAST 2017.
- I. Song, S. A. Qazi, J. González, M. Bjørling, S. H. Noh, H. Li, "Characterizing and Emulating FDP SSDs with WARP", FAST 2026.
- 노태완, 김영재, "FDP SSD의 Persistently Isolated와 Initially Isolated 모드에 대한 RocksDB 워크로드 기반 성능 평가", 서강대학교.

## TODO(검증 필요)

- MQSim에서 장치를 정상 상태(모든 page를 한 번 이상 쓴 뒤)로 만든 다음, 읽기 위주 흐름과 쓰기 위주 흐름을 같이 돌려 preemptible GC를 켜고 끌 때 읽기 p99·p99.9를 잰다([[03-03_Simulation_Methodology]]).
- 위 지연 꼬리 계산 모델($f$ = 2%, atomic vs progressive)을 같은 시뮬레이터의 GC 시간 비율로 다시 넣어, 예측한 p99와 측정값을 비교한다.
- Linux에서 fstrim을 켜고 끈 채 같은 파일 생성·삭제 부하를 오래 걸어, SMART의 NAND 쓰기량으로 WAF와 지속 쓰기 처리량 차이를 기록한다.
