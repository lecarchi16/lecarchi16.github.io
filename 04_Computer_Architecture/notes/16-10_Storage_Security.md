---
id: 16-10_Storage_Security
title: 저장장치 보안 — 데이터 잔존·안전 삭제·랜섬웨어 방어
type: concept
domain: [storage]
status: draft
related: ["16-03_FTL_Address_Translation_GC", "16-04_GC_Optimizations", "16-08_NAND_Reliability_ECC", "16-02_Advanced_NAND_Commands", "05-10_NAND_Flash", "05-13_SSD_File_Systems", "12-01_Hardware_Security"]
source: ["Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L21_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m2_basics.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_F2025/readings/evanesco-secure-data-sanitization-for-flash-memory_asplos20.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/flash-memory-chip-off-forensics-reliability_dfrws17.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/flash-memory-programming-vulnerabilities_hpca17.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_Huang_FlashGuard.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2022_Reidys_RSSD.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2018_랜섬웨어_방어_SSD에서.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2019_SSD_GUARD.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2019_TC-SSD.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2019_Ahn_KEY-SSD.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2020_Ahn_SGX-SSD.pdf", "Study/CS/CS_Core/Systems/_Books/Wisconsin_OSTEP_book/slides/file-ssd.pdf", "https://nvmexpress.org/specifications/"]
---

# 저장장치 보안 — 데이터 잔존·안전 삭제·랜섬웨어 방어

flash SSD는 덮어쓰기 대신 out-of-place update를 하므로, 지우거나 고친 데이터의 옛 판이 GC가 block을 erase할 때까지 칩에 남는다. 같은 성질이 안전 삭제를 어렵게 만들고, 거꾸로 랜섬웨어 방어에는 복구 자원이 된다.

## 지운 데이터가 남는 원리

- host가 파일을 지우면 파일시스템은 metadata만 바꾸고, SSD 안에서는 L2P mapping table과 page 상태표만 바뀐다. 셀에 저장된 비트는 그대로다.
- 갱신도 같다. 새 판은 빈 page에 쓰이고 옛 page는 invalid로 표시만 되며, GC가 그 block을 victim으로 골라 erase할 때 비로소 사라진다([[16-03_FTL_Address_Translation_GC]]).
- 정상 경로로는 FTL이 invalid PPA로 가는 mapping을 주지 않으므로 옛 데이터를 읽을 수 없다. 문제는 FTL을 거치지 않는 경로다.
- 공격자가 NAND 칩을 떼어 내(de-solder) 자체 controller나 forensic 장비로 raw 칩을 읽으면, 삭제한 파일 전체와 갱신 전 판이 함께 복구된다.
- Evanesco 저자들은 자주 갱신되는 DB 파일 하나를 추적했다. 유효 page는 약 2,500개로 일정한데 invalid page는 free space가 바닥날 무렵 약 2만 개까지 쌓였고, GC 뒤에도 1.4만 개 안팎이 남았다.
- 이 현상을 data versioning problem이라 부른다. HDD는 같은 sector를 덮어쓰면 옛 값이 사라지지만, flash에서는 host가 같은 LBA를 덮어써도 옛 page가 남는다.

## 삭제 수단의 차이 — TRIM·sanitize·crypto erase

| 수단 | 하는 일 | 옛 데이터의 물리 상태 | 적용 범위 |
|---|---|---|---|
| TRIM(discard) | 더 이상 필요 없는 LBA를 장치에 알린다 | GC가 erase할 때까지 남는다 | 지정 LBA |
| host 덮어쓰기 | 같은 LBA에 새 데이터를 쓴다 | 새 page에 쓰이고 옛 page는 invalid로 남는다 | 지정 LBA |
| sanitize Block Erase | 사용자 데이터가 든 block을 erase한다 | 지워진다 | 장치 전체 |
| sanitize Overwrite | 장치가 정해진 패턴으로 매체를 덮어쓴다 | 패턴으로 바뀐다 | 장치 전체 |
| sanitize Crypto Erase | 데이터 암호화 key를 바꾸거나 버린다 | 암호문은 남지만 해독할 수 없다 | 장치 전체 |
| 즉시 block erase(연구) | 지운 page가 든 block을 바로 erase한다 | 지워진다 | 파일 단위 |
| scrubbing(연구) | 해당 wordline을 다시 프로그램한다 | 셀 값이 파괴된다 | page 단위 |
| Evanesco lock(연구) | 칩 안 flag로 접근을 막는다 | 남지만 칩 밖으로 나가지 않는다 | page·block 단위 |

- TRIM은 성능 기능이다. 장치가 그 LBA의 정보를 더는 추적하지 않아도 되니 GC가 복사할 양이 줄어든다(OSTEP 44장 aside, [[16-04_GC_Optimizations]]).
	- TRIM 직후 데이터가 물리적으로 사라진다는 보장은 없다. Evanesco의 SecureSSD도 TRIM을 "이 LPA를 지워 달라"는 신호로 받아 lock 명령을 따로 건다.
- NVMe sanitize는 장치의 사용자 데이터 전체를 대상으로 하는 장치 명령이다. 동작은 Block Erase, Overwrite, Crypto Erase 셋이고, 명령 완료 뒤에도 background로 진행되므로 끝났는지는 로그로 확인한다([NVM Express 명세](https://nvmexpress.org/specifications/)).
- sanitize는 장치 전체를 지우는 도구라 "이 파일 하나만" 지우는 요구에는 맞지 않는다. 파일 단위 안전 삭제는 FTL과 NAND 명령 수준의 지원이 필요하고, 이것이 아래 연구들의 출발점이다.

### 계산 예 — page 하나를 지우는 비용

전제(Evanesco 평가 설정): block당 576 page, page 16 KiB(block 9 MiB), $t_{READ}=100\,\mu s$, $t_{PROG}=700\,\mu s$, $t_{BERS}=3.5\,ms$. 예: 지울 page가 든 block에 유효 page가 300개 남아 있다.

- 즉시 block erase는 유효 page를 모두 옮긴 뒤 erase한다.

$$t = N_{copy}(t_{READ}+t_{PROG}) + t_{BERS} = 300\times 800\,\mu s + 3.5\,ms = 243.5\,ms$$

- 같은 일을 pLock(page lock) 한 번으로 하면 100 µs다. 약 2,400배 차이이고, 300개 복사만큼 쓰기가 늘어 수명도 줄어든다.
- 1 GiB 영상을 지운다고 하자. page 수는 $2^{30}/2^{14}=65{,}536$이므로 pLock만 쓰면 65,536번, 한 칩에서 직렬로 6.55 s다.
- 같은 파일이 통째로 block을 채우고 있다면 block 수는 $1\,GiB/9\,MiB \approx 114$이고, bLock(block lock, 300 µs) 114번은 약 34 ms다. page 단위 lock과 block 단위 lock을 둘 다 두는 이유다.

## 자체 암호화 SSD와 crypto erase

- 현대 SSD controller는 request handler, ECC·randomizer와 함께 encryption engine을 갖는다. ETH 강의의 예시 SSD(Samsung PM853T 960 GB)도 controller 안에 이 블록이 있다.
- 자체 암호화 SSD는 host가 따로 요청하지 않아도 모든 사용자 데이터를 controller 안의 key로 암호화해 NAND에 쓴다. 이 key가 칩 밖으로 나오지 않는 한, 떼어 낸 칩에서 읽은 비트는 암호문이다.
- crypto erase는 이 key를 새로 만들어 버리는 일이다. 매체 전체를 지우지 않고 key 하나만 지우므로 용량에 상관없이 거의 즉시 끝난다.
- 한계는 key 관리다. key가 새거나(cold boot 공격, 법적 제출 요구 등) 구현이 틀리면 전부 무력해지고, 파일 단위로 쓰려면 key를 파일마다 따로 관리해야 한다.
- Evanesco 저자들은 이 점을 들어 암호화 기반 삭제를 보완재로 본다. key가 샌 경우에도 칩 안 lock은 지운 데이터의 반출을 막는다.

### 계산 예 — 덮어쓰기와 crypto erase

예: 용량 1 TB, 순차 쓰기 2 GB/s, AES-256 key 32 B.

- host가 전 영역을 한 번 덮어쓰면 $10^{12}/(2\times10^{9}) = 500\,s$ 정도 걸린다. 그래도 over-provisioning 영역과 이미 invalid인 page는 host LBA로 닿지 않으므로 남을 수 있다.
- crypto erase가 바꾸는 것은 32 B다. 시간은 key 재생성과 metadata 갱신 수준이고, 남은 암호문은 key 없이는 해독되지 않는다.

## 물리 접근 — chip-off forensics

- 수사관은 기기가 망가졌거나 데이터 추출 인터페이스가 없으면 NAND 칩을 기판에서 떼어 raw 데이터를 읽는다. 이를 chip-off 분석이라 한다.
- raw 데이터를 쓰려면 원래 controller의 ECC와 data randomization(스크램블러)을 역설계해야 한다. ECC는 $n$비트 chunk 안의 오류 $e$개까지만 고치므로, 그보다 오류가 많으면 그 chunk는 복구할 수 없다.
- Fukami 외는 MLC 칩으로 두 가지를 확인했다. 압수부터 추출까지 기다리는 동안 retention 오류가 크게 늘고, 열풍으로 칩을 떼는 과정이 charge leakage를 가속해 오류 수를 두 자릿수(100배) 이상 늘린다.
- 대책은 read-retry다. 읽기 기준 전압을 옮겨 retention·가열로 낮아진 threshold voltage를 따라가면, 사용 이력이 많지 않은 칩에서는 원본을 모두 복구할 수 있었다([[16-08_NAND_Reliability_ECC]], [[16-02_Advanced_NAND_Commands]]).
- 보안 관점에서는 양면이다. 사용자 입장에서는 지운 데이터가 이런 경로로 다시 읽힐 수 있다는 뜻이고, Evanesco의 위협 모델도 칩을 손상 없이 떼어 모든 공개 명령을 쓸 수 있는 공격자를 가정한다.

### 계산 예 — 가열이 ECC를 넘어서는 순간

예: codeword의 데이터 부분 1 KiB(8,192비트), 정정 능력 $e=40$비트, 압수 직후 RBER $10^{-3}$.

- 평균 오류 수는 $8192\times10^{-3}\approx 8.2$개로 $e$보다 훨씬 작아 정정된다.
- 칩을 뗀 뒤 RBER이 100배($10^{-1}$)가 되면 평균 오류는 약 819개다. $e=40$의 20배라 ECC로는 복구할 수 없고, read-retry로 RBER 자체를 낮추는 수밖에 없다.

## 프로그래밍 취약점 — 덜 프로그램된 셀을 노리는 공격

- MLC는 cell-to-cell program interference를 줄이려고 two-step programming을 쓴다. 1단계에서 LSB를 중간 전압까지 올리고, 2단계에서 칩 안 LSB buffer로 LSB 값을 읽어 MSB와 함께 최종 상태로 올린다.
- 두 단계 사이에 이웃 wordline이 프로그램되므로, 그동안 LSB에 오류가 생길 수 있다. 2단계는 칩 안에서 LSB를 읽어 쓰는데 ECC는 controller에만 있으므로, 이 오류가 정정되지 않은 채 최종 전압에 굳는다.
- 원인은 두 가지다. 덜 프로그램된(partially programmed) 셀은 program interference와 read disturb에 훨씬 약하다.
- Cai 외는 1X-nm MLC 칩으로 이를 측정하고 두 가지 공격 경로를 스케치했다.
	- program interference 공격: 최악 패턴(모두 0)을 쓰면 이웃 page에 간섭 없는 page의 4.9배 오류를 넣을 수 있다. 악성 앱이 피해 앱의 page를 사이에 두고 이웃 wordline을 이 패턴으로 채운다.
	- read disturb 공격: 열린 block 안의 자기 파일을 짧은 시간에 반복해 읽어, 아직 쓰이지 않은 wordline까지 threshold voltage를 올려 둔다. 나중에 남의 데이터가 그 자리에 쓰이면서 깨진다.
- 장치가 스크램블러로 데이터를 섞어도, 스크램블 key의 seed가 논리 주소라 공격자가 역으로 패턴을 맞출 여지가 있다고 저자들은 지적한다.
- 같은 열린 block에 여러 응용의 데이터가 쓰이는 것이 공격의 전제다. 파일 권한은 이 물리 수준의 간섭을 막지 못한다.
- 대책 세 가지:
	- 2단계에서 LSB를 칩이 아니라 controller 옆 DRAM의 사본에서 보낸다. 취약점을 완전히 없애지만 program 지연이 4.9% 늘어난다.
	- LSB 읽기 기준 전압을 간섭·disturb에 맞춰 학습한다. 그리고 미프로그램·부분 프로그램 셀용 pass-through 전압을 따로 맞춰 read disturb 오류를 72% 줄인다.
	- 세 기법으로 오류를 줄이면 flash 수명도 16% 늘어난다.

### 계산 예 — read disturb 공격의 속도

- page 읽기 한 번이 100 µs면 공격 앱은 초당 약 10,000번 읽기를 낼 수 있다(저자들의 추정). 몇 초면 한 block에 수만 번의 읽기가 몰린다.
- 기존 refresh는 주·월 단위로 돌고, 기존 read disturb 관리도 완전히 프로그램된 page의 오류율만 본다. 예: 5초 공격이면 50,000번 읽기가 refresh 주기(예: 7일 = 604,800 s)의 0.001% 시간 안에 끝난다.

## 랜섬웨어 방어 SSD

- 암호화 랜섬웨어는 파일을 읽고 암호화한 뒤 원본을 덮어쓰거나 지운다. 커널 권한을 얻으면 백신·백업 소프트웨어도 끄고 백업까지 지울 수 있다.
- SSD firmware는 host OS와 분리돼 있고, out-of-place update 덕에 덮어쓴 원본이 어차피 한동안 남는다. 여기서 "GC가 원본을 지우지 않게만 하면 된다"는 발상이 나온다.
- FlashGuard: 덮어쓰기 전에 읽힌 적이 있는 invalid page(read-then-overwrite 패턴)를 OOB의 RIP(retained invalid page) 비트로 표시한다. GC는 이 page를 유효 page처럼 옮기며 기본 20일 보존하고, 기한이 지나면 회수한다.
	- 1 TB 프로그래머블 SSD 시제품에서 암호화된 4 GB를 30초에 복원했고, 성능 손실은 최대 6%, 수명 영향은 4% 미만이었다.
- 보존 기반 방어는 세 가지 새 공격에 약하다고 RSSD 저자들은 보였다.
	- GC 공격: 쓰레기 데이터를 계속 써서 공간을 압박해, SSD가 보존 중인 원본을 내놓게 만든다.
	- timing 공격: 암호화 속도를 늦추고 I/O 패턴을 숨겨 탐지와 보존 기한을 피한다.
	- trimming 공격: TRIM으로 원본을 물리적으로 지우게 유도한다.
- RSSD: hardware 지원 logging으로 옛 판과 받은 저장 명령을 시간 순서대로 보존하고, hardware로 격리된 NVMe over Ethernet으로 log를 원격 서버에 넘겨 용량 한계를 없앤다. 명령 이력으로 공격 뒤 분석용 증거 사슬도 만든다.
- Amoeba-Div: 랜섬웨어를 탐지해 백업 page를 만드는 SSD(Amoeba)는 백업 page까지 GC가 복사해 비용이 커진다. 감염 데이터를 별도 block에 모아 GC 복사와 erase를 최대 15% 줄이고 최대 program 응답 시간을 13% 낮췄다.
- KEY-SSD: SSD가 block 단위 key를 등록하고, key를 모르는 요청은 읽기부터 거절한다. 파일시스템 접근 제어를 우회한 랜섬웨어도 장치에서 막힌다는 것이 요점이다.
- SGX-SSD: 모든 데이터에 같은 보존 기간(retention time, RT)을 주는 versioning SSD는 공격자가 RT보다 오래 숨어 있으면(dwell time, DT) 원본이 회수된 뒤 공격한다. 저자들이 인용한 통계로는 공격의 절반 이상이 DT 60일 이상이다.
	- 해법은 중요한 파일만 깊게 보존하는 파일별 정책이다. 정책은 Intel SGX enclave에서 관리해 신뢰 채널로 SSD에 전달한다([[12-01_Hardware_Security]]).
- SSD GUARD: SSD firmware를 신뢰 실행 영역으로 보고, SGX 응용과 SSD가 서로 인증한 쓰기만 반영한다. 기존 SGX 보호 파일시스템 대비 쓰기 성능은 최대 33%, 읽기는 2% 떨어졌다.
- TC-SSD: 장치 전체를 보존하는 대신 파일별 보존 기간을 받아 중요한 파일만 백업한다. 파일의 20%만 선택 백업할 때 전부 백업하는 경우보다 쓰기 성능이 1.71배였다.

### 계산 예 — GC 공격이 보존을 무너뜨리는 시간

예: 1 TB SSD, 빈 공간 300 GB, 랜섬웨어가 200 GB를 암호화하고 원본은 모두 보존 대상이 된다.

- 보존 원본 200 GB가 빈 공간을 차지하므로 실제 여유는 100 GB다.
- 공격자가 2 GB/s로 쓰레기를 쓰면 $100\,GB/(2\,GB/s)=50\,s$ 만에 여유가 바닥난다. FTL은 원본을 버리거나 쓰기를 거절해야 하고, 로컬 용량만으로는 어느 쪽도 안전하지 않다.
- RSSD가 log를 원격으로 넘기는 이유가 이 계산이다. 보존 기한(예: 20일)을 늘리면 timing 공격엔 강해지지만 같은 용량에서 GC 공격엔 더 빨리 무너진다.

## 공격 → 원인 → 방어

| 공격 | 원인 | 방어 |
|---|---|---|
| 칩을 떼어 지운 파일을 읽는다 | out-of-place update로 invalid page가 남는다 | 즉시 erase, scrubbing, Evanesco lock, 암호화 |
| 장치를 버리기 전 전체 삭제 | 덮어쓰기가 옛 page에 닿지 않는다 | sanitize(Block Erase·Overwrite·Crypto Erase) |
| 암호화 key 유출 | key 관리와 cold boot 공격 | 칩 안 접근 차단을 함께 쓴다 |
| 열풍 chip-off로 증거 손상 | 가열이 charge leakage를 가속한다 | read-retry로 기준 전압을 옮겨 읽는다 |
| 최악 패턴으로 남의 LSB를 깬다 | 부분 프로그램 셀과 칩 안 LSB buffer에 ECC가 없다 | DRAM의 LSB 사본으로 2단계를 수행한다 |
| 반복 읽기로 열린 block을 망친다 | 부분·미프로그램 셀이 read disturb에 약하다 | pass-through 전압 조정, 읽기 기준 전압 학습 |
| 랜섬웨어가 원본을 덮어쓴다 | host 소프트웨어 방어는 커널 권한에 뚫린다 | FlashGuard식 GC 보존, versioning SSD |
| GC 공격·trimming 공격 | 보존 공간이 로컬 용량에 묶인다 | RSSD식 시간 순서 log와 원격 offload |
| 보존 기한보다 오래 잠복 | 모든 데이터에 같은 보존 기간을 준다 | SGX-SSD·TC-SSD식 파일별 정책 |
| 커널 권한으로 파일시스템 우회 | block 장치는 요청을 거절할 수단이 없다 | KEY-SSD 접근 제어, SSD GUARD 상호 인증 |

## 설계 선택지와 대가

- 삭제를 즉시 할수록 안전하지만 비싸다. 즉시 erase는 복사와 erase를 늘려 성능·수명을 깎고, 3D NAND는 erase 뒤 오래 열어 두면 신뢰성이 떨어지는 open-block 문제도 있다.
- 모든 데이터를 같은 강도로 지울 필요는 없다. SecureSSD는 보안 비민감 파일에 표시를 받아 lock을 생략하고, 민감 데이터 비율 60%에서 최악 성능 손실을 6%로 줄였다.
- 보존과 삭제는 서로 반대 방향이다. 같은 invalid page가 랜섬웨어 복구에는 자원이고 프라이버시에는 위험이므로, 파일별 정책으로 어느 쪽을 택할지 나눠야 한다.
- 장치 안 방어의 신뢰 기반은 firmware다. firmware 서명·secure boot가 무너지면 방어도 같이 무너진다.
- 파일 의미를 모르는 block 장치에 파일 단위 정책을 주려면 host에서 힌트를 보내야 한다. 그 힌트 경로 자체가 공격면이 되므로 SGX 같은 신뢰 채널이 붙는다.

## 대표 연구

**Evanesco (ASPLOS 2020)**

- 문제: flash는 덮어쓸 수 없어 지운 파일의 옛 page가 남고, raw 칩 접근으로 복구된다.
- 기존 한계: 즉시 erase는 유효 page 복사로, scrubbing은 MLC 셀 공유와 간섭으로 성능·수명·신뢰성이 모두 나쁘다.
- 아이디어: 데이터를 파괴하지 않고 칩 안에서 접근을 막는다. pLock은 spare cell flag와 bridge transistor로 page 출력을 끊고, bLock은 3D NAND의 SSL을 프로그램해 block 전체를 bitline에서 끊는다.
- 결과: 실제 3D NAND 칩 160개로 신뢰성을 검증했고, 수정 안 한 SSD 대비 94.5% 성능, 최악 11% 손실, WAF 1을 보였다.

**FlashGuard (CCS 2017)**

- 문제: 랜섬웨어를 탐지했을 때는 이미 일부 파일이 암호화됐고, 커널 권한 랜섬웨어는 소프트웨어 백업도 지운다.
- 기존 한계: 탐지 기반 방어는 늦고, 주기 백업은 저장 공간을 따로 쓰며 역시 공격받는다.
- 아이디어: out-of-place update로 남는 옛 page 중 읽힌 뒤 덮어쓰인 것만 GC가 보존하게 바꾼다.
- 결과: 4 GB를 30초에 복원했고, 성능 손실 최대 6%, 수명 영향 4% 미만이었다.

**MLC 프로그래밍 취약점 (HPCA 2017)**

- 문제: two-step programming의 부분 프로그램 셀은 간섭과 read disturb에 약하다.
- 기존 한계: 칩 안 LSB buffer는 ECC를 거치지 않고, refresh와 read disturb 관리는 완전히 프로그램된 page만 본다.
- 아이디어: 실측으로 오류원을 규명하고, 악성 앱의 공격 경로를 스케치한 뒤 DRAM 사본·읽기 전압 학습·pass-through 전압 조정을 제안한다.
- 결과: 첫 기법은 취약점을 없애며 program 지연 4.9% 증가, 셋째 기법은 read disturb 오류 72% 감소, 수명 16% 증가였다.

## 출처

- ETH Zürich Computer Architecture Fall 2026 L20·L21 — Flash Memory and Solid-State Drives I·II (한국어 해설 포함)
- ETH Zürich P&S Modern Storage Systems 2026 모듈 2 — Basics (SSD 구조, encryption engine)
- Arpaci-Dusseau, *OSTEP* 44장 Flash-based SSDs (aside: TRIM)
- NVM Express Base Specification — Sanitize 명령(Block Erase·Overwrite·Crypto Erase)
- Kim, Park, Cho, Kim, Orosa, Mutlu, Kim, "Evanesco: Architectural Support for Efficient Data Sanitization in Modern Flash-Based Storage Systems", ASPLOS 2020
- Fukami, Ghose, Luo, Cai, Mutlu, "Improving the Reliability of Chip-Off Forensic Analysis of NAND Flash Memory Devices", DFRWS EU 2017
- Cai, Ghose, Luo, Mai, Mutlu, Haratsch, "Vulnerabilities in MLC NAND Flash Memory Programming: Experimental Analysis, Exploits, and Mitigation Techniques", HPCA 2017
- Huang, Xu, Xing, Liu, Qureshi, "FlashGuard: Leveraging Intrinsic Flash Properties to Defend Against Encryption Ransomware", CCS 2017
- Reidys, Liu, Huang, "RSSD: Defend against Ransomware with Hardware-Isolated Network-Storage Codesign and Post-Attack Analysis", ASPLOS 2022
- 민동현, 안진우, 김영재, "랜섬웨어 방어 SSD에서의 감염 데이터 분리 및 고속 쓰레기 수집 연구", 2018 한국소프트웨어종합학술대회
- Ahn, Park, Lee, Min, Lee, Park, Chen, Kim, "KEY-SSD: Access-Control Drive to Protect Files from Ransomware Attacks", arXiv 2019
- Ahn, Lee, Lee, Ko, Min, Lee, Kim, "SGX-SSD: A Policy-based Versioning SSD with Intel SGX", arXiv 2020
- 안진우, 이중희, 김영재, "SSD GUARD: 높은 권한의 데이터 변조 공격으로부터 파일 보호", 2019 한국소프트웨어종합학술대회
- 채지원, 안진우, 민동현, 이중희, 김영재, "TC-SSD: 파일 버전 관리를 위한 타임캡슐 SSD", 2019 한국소프트웨어종합학술대회

## TODO(검증 필요)

- 실제 NVMe SSD에서 파일을 지우고 TRIM을 보낸 뒤, 같은 LBA를 읽은 결과(0·옛 값·오류)와 sanitize 뒤 결과를 비교해 장치별 동작을 기록한다.
- MQSim 같은 시뮬레이터에서 FlashGuard식 보존(기한 20일)을 켜고, 빈 공간 비율별로 GC 공격이 보존을 무너뜨리는 시간을 앞의 계산과 비교한다.
- 즉시 block erase와 page lock의 비용 차이를 block 안 유효 page 수(0~576)에 따라 계산·시뮬레이션해 손익분기점을 그린다.
