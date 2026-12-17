---
id: 04-09_Microarchitecture_In_Real_Chips
title: 마이크로아키텍처 핵심 개념 — 원리→발전→실제 구현 추적
type: concept
domain: [processor]
status: draft
---

# 마이크로아키텍처 핵심 개념 — 원리→발전→실제 구현 추적

> MPD(메커니즘)를 넘어 **실제 현대 코어가 이 개념을 어떻게 구성하는지**(Intel/AMD/Apple/Qualcomm 수치)까지 추적.
> ⚠ **신뢰경계(컴아키=마스터리 과목)**: 현대 코어 엔트리 수치는 대부분 제조사 비공개 → 측정·리버스엔지니어링 추정. 마커로 표기하고 **핵심 수치는 소스에서 직접 확정**할 것.
> 마커: **✓** 다수 소스 교차확인 · **~** 세대의존/근사 · **?** 불확실(검증 필요).

---

## 0. 실제 구현을 파는 소스 스택 (개념 무관, 공통)

| 계층 | 소스 | 주는 것 | 신뢰 |
|---|---|---|---|
| **T1 제조사 1차** | Intel Optimization Reference Manual · AMD Software Optimization Guide(SOG) · Arm SWOG+TRM · Hot Chips/ISSCC 슬라이드 | 공식 width·포트·일부 버퍼크기·latency | 최고(단 일부만 공개) |
| **T2 측정/RE** ★ | **Agner Fog**(microarch+instruction tables) · **Chips and Cheese** · **uops.info** · **dougallj**(Apple) · AnandTech 아카이브(Andrei) · RealWorldTech · 7-cpu.com · stuffedcow(Henry Wong) | 버퍼크기 역추정·명령 latency·BP 거동 | 무문서 코어의 유일 소스 |
| **T3 직접측정** | 포인터체이싱(캐시/TLB) · 종속체인 스윕(ROB) · 패턴실험(BP) | 네가 직접 잼 | 방법론 |

- **Apple·Qualcomm·Broadcom = 공식문서 0.** 전부 T2 리버스엔지니어링. (Broadcom 커스텀 Arm은 Hot Chips 외 거의 전무.)
- 삼각측량 원칙: 공식(SOG) → 측정(uops.info/Agner) → 무문서는 RE(Chips and Cheese/dougallj). 한 소스만 믿지 말 것.

### 0.1 "최신 설계 보려면 뭘 찾나" — 자료 종류 (★ 데이터시트 ≠ 마이크로아키)
혼동 주의: **데이터시트는 마이크로아키 내부를 안 준다.** 자료마다 주는 층이 다르다.
| 자료 | 주는 것 | 안 주는 것 |
|---|---|---|
| **데이터시트 / Product Brief** | *제품* 스펙 — 클럭·TDP·메모리용량·인터페이스·핀아웃·열 | 내부 구조(ROB·파이프·SM 수) |
| **아키텍처 화이트페이퍼** ★ | 블록다이어그램·유닛 수·세대별 변화 (예: *NVIDIA H100/Blackwell Architecture Whitepaper*, Intel/AMD 아키 브리프) | 정밀 엔트리 수치(일부만) |
| **Hot Chips / ISSCC / GTC·아키텍처데이** ★ | **신규 설계 첫 공개** — 다이샷·버퍼크기·결정 근거 | — (가장 최신) |
| **최적화 매뉴얼**(Intel/AMD/Arm) | CPU 파이프·포트·latency | GPU 내부 |
| **측정·RE**(Chips and Cheese 등) | 위가 안 준 수치 역추정 | — |
> 즉 **"최신 설계"=화이트페이퍼 + Hot Chips/GTC 발표**가 1번. 데이터시트는 *보드/시스템 스펙*용. 내부 정밀수치는 측정(T2)으로 보충. (예: Grace=Arm Neoverse라 Arm TRM + NVIDIA Grace 화이트페이퍼 둘 다.)

---

## 1. 분기예측기 (Branch Predictor)

### 원리
- **두 예측을 분리**: ① 방향(taken/not-taken) ② 타깃 주소. + 간접분기(switch/vtable)·리턴(RAS) 별도.
- 구성: **방향예측기**(bimodal→gshare→TAGE/perceptron) · **BTB**(타깃 캐시, 보통 L1/L2 계층) · **RAS**(리턴주소 스택) · **간접예측기**(ITTAGE).
- 푸는 문제: 제어 해저드로 인한 파이프 버블. **깊고 넓은 파이프일수록 misprediction 페널티(15~20+ 사이클)가 IPC를 좌우** → 정확도 0.5%가 큰 차이.

### 발전 (논문)
1. **Yeh & Patt (1991~92), *Two-Level Adaptive Branch Prediction*** — 전역/지역 히스토리(GHR)+PHT. 현대 예측기의 골격.
2. **McFarling (1993), *Combining Branch Predictors*** — gshare(GHR⊕PC 해시)+토너먼트 결합.
3. **Seznec, *TAGE* (2006) / *TAGE-SC-L*** — 기하급수 히스토리 길이 태그매칭. CBP 챔피언십 연속 우승 = 사실상 현재 SOTA. 간접용 **ITTAGE**.
4. **Jiménez & Lin (2001), *Perceptron predictor*** — 선형분류기. AMD 초기 Zen 계열에 영향.
5. (확장) **BranchNet (MICRO 2020)** — CNN 오프라인 보조.
- 변화 포인트: bimodal→2-level→TAGE/perceptron 하이브리드. BTB가 **decoupled front-end**(예측이 fetch보다 앞서 달림, FTQ 큐로 분리)로 진화 — 현대 코어의 핵심 변화.

### 현대 코어 구현
- **Intel (Golden Cove~Lion Cove)**: TAGE류 추정(?공식 미공개). **decoupled front-end + 대형 다층 BTB**. BTB ~수천~만 엔트리대 ~. 정확한 종류·크기 비공개 → Chips and Cheese 측정 의존.
- **AMD Zen**: Zen1~2 **해시드 perceptron** → Zen3+ **TAGE 류로 이동** ✓(SOG·분석 정황). **L1 BTB ~1.5K / L2 BTB ~7~8K** ~. Zen5는 **2-block(듀얼) 예측·fetch** ✓ — 사이클당 2 분기 예측.
- **Apple (Firestorm~M4)**: 매우 큰 BTB·매우 높은 정확도(RE). 8-wide fetch를 먹이려 예측 throughput 큼. 수치는 dougallj/AnandTech RE만.
- **Qualcomm Oryon**: Hot Chips 2024 공개 — 대형 예측기, 8-wide. 세부는 Chips and Cheese.
- **차이·이유**: 폭이 넓을수록(8-wide) 사이클당 다중 분기 예측·decoupled fetch가 필수 → 모두 BTB 대형화+다중예측으로 수렴. 종류(TAGE vs perceptron)는 면적/전력 트레이드.

### 확인 소스
Seznec TAGE 논문·CBP 챔피언십 결과 · Chips and Cheese의 BP 측정글 · Agner vol.3 "branch prediction" 절 · Henry Wong(stuffedcow) BP 리버스엔지니어링.

---

## 2. 레지스터 리네이밍 (Register Renaming)

### 원리
- **거짓 의존(WAR·WAW) 제거**: 아키텍처 레지스터(예: x86 16개)를 큰 **물리 레지스터파일(PRF)**에 동적 매핑 → 같은 이름 재사용이 직렬화를 강제하지 않음.
- 구성: **RAT**(map table, arch→phys) · **PRF** · **free list**(빈 물리reg) · **체크포인트/recovery**(misprediction·예외 시 RAT 롤백). 추가로 **move elimination**(레지스터 이동 0사이클)·**zero-idiom elimination**(`xor eax,eax`를 실행 없이 처리).
- 푸는 문제: ILP를 막는 이름 충돌 제거 → OoO 윈도우를 실제로 채움. ROB와 얽힘(in-flight 명령 = PRF·ROB 동시 소모).

### 발전
1. **Tomasulo (1967)** — RS 태그 기반 원형(암묵적 리네이밍).
2. **Smith & Pleszkun (1985)** — precise exception + 리오더.
3. **Sima (2000, IEEE Micro), *The Design Space of Register Renaming Techniques*** — RAT vs merged-PRF vs ROB기반 분류 정리(서베이 정본).
- 변화: ROB기반(값을 ROB에 저장) → **merged PRF**(현대 표준, 값은 PRF에만) 전환. zero-cycle move·zero-idiom이 산업 표준화(Ivy Bridge~).

### 현대 코어 구현 (PRF·ROB 크기 = 윈도우)
| 코어 | ROB | Integer PRF | FP/Vec PRF | 비고 |
|---|---|---|---|---|
| **Intel Golden Cove**(Alder Lake P, 2021) | **512** ✓ | ~280 ~ | ~332 ~ | 8-wide rename |
| **Intel Lion Cove**(Lunar Lake, 2024) | ~576 ~ | 더 큼 ~ | 더 큼 ~ | SMT 제거·전반 확대 |
| **AMD Zen 4**(2022) | **320** ✓ | ~224 ~ | ~192 ~ | 6-wide |
| **AMD Zen 5**(2024) | **448** ✓ | ~240 ~ | ~384 ~(512b) | 8-wide·듀얼디코드 |
| **Apple Firestorm**(M1 P, 2020) | **~630** ✓~(AnandTech측정) | ~380+ ~ | 큼 ~ | 8-wide·초대형 윈도우 |
| **Apple M4 P**(2024) | 더 큼 ~ | — | — | 윈도우 더 깊음 |
| **Qualcomm Oryon**(2024) | ~650+ ~ | 큼 | 큼 | 8-wide(Hot Chips) |

- **차이·이유**: Apple/Qualcomm은 **저클럭(~3.x GHz)·초대형 윈도우** 전략(메모리 latency를 윈도우로 가림, MLP↑) → ROB·PRF가 x86 대비 큼. Intel/AMD는 **고클럭(5+ GHz)** 이라 윈도우를 무한정 못 키움(타이밍·전력). PRF 크기는 ROB와 균형(ROB만 키우고 PRF 부족하면 stall) — *얽힘*.

### 확인 소스
Sima 서베이 · Intel Opt Manual(per-core "out-of-order engine") · AMD SOG · **AnandTech Apple M1 deep dive(Andrei Frumusanu)** · Chips and Cheese 구조크기 측정.

---

## 3. RS wake-up / select (이슈 스케줄러)

### 원리
- **이슈큐(RS)** 가 오퍼랜드 대기 중인 uop 보관. 두 동작:
  - **wakeup**: 생산자 완료 시 결과 태그를 브로드캐스트 → 그 태그를 기다리던 소비자의 ready 비트 set.
  - **select**: ready uop 중 실행포트별로 골라 발행(age·우선순위).
- **wakeup→select가 단일 사이클 루프**여야 back-to-back 종속 명령(예: add 체인)이 매 사이클 발행됨 → **타이밍 크리티컬 패스**. 복잡도는 윈도우·issue width에 ~제곱 증가.
- 푸는 문제: 데이터 준비된 명령을 *순서 무관* 즉시 실행(OoO의 엔진).

### 발전
1. **Tomasulo RS** — 원형.
2. **Palacharla, Jouppi, Smith (1997), *Complexity-Effective Superscalar Processors*** — wakeup-select가 width에 따라 어떻게 폭증하는지 정량분석 + **dependence-based steering**(클러스터링) 제안. 이 분야 정본.
3. age-matrix scheduler·distributed RS 등 산업 변형.
- 변화: **unified RS**(인텔 전통) ↔ **distributed RS**(AMD 전통). 폭이 8-wide로 가며 **타이밍 위해 다시 분할**하는 추세.

### 현대 코어 구현
- **Intel**: Skylake **unified RS 97**엔트리(8포트 공유) ✓ → Sunny Cove 160 ~ → Golden Cove ~205 ~. **Lion Cove(2024)에서 처음으로 정수/벡터 스케줄러 분리** ✓ = 통합의 타이밍 한계를 인정한 분기점.
- **AMD Zen**: 전통적 **분산** — 정수 ALU별 스케줄러 + AGU 스케줄러 + FP 스케줄러 분리. Zen4 정수 4개 큐(+AGU) ~ → Zen5 정수 스케줄러 재구성(더 넓고 통합쪽으로) ~.
- **Apple**: 다수 포트(정수 ALU 6개~)·대형 분산 스케줄러(RE). 매우 넓은 발행.
- **Qualcomm Oryon**: 6 ALU·대형(Hot Chips 2024).
- **차이·이유**: **unified**=발행 유연(어느 포트나)·디스패치 단순하지만 wakeup-select 타이밍이 $\text{width}^2$로 악화. **distributed**=타이밍 닫기 쉽고 전력↓이나 포트간 부하불균형·디스패치 복잡. 8-wide 시대엔 양쪽 다 "분할"로 수렴(Intel이 AMD식으로 이동) — Palacharla 논문의 예언대로.

### 확인 소스
Palacharla 1997 · Chips and Cheese의 scheduler depth 측정 · Intel Opt Manual(스케줄러 엔트리) · AMD SOG(scheduler 구성도).

---

## 4. 메모리 서브시스템 — LSQ·포워딩·디스앰비규에이션

### 원리
- **Load Queue(LQ)+Store Queue(SQ)** 가 in-flight 메모리 op 추적, 메모리 순서 보존.
- **store-to-load forwarding**: 아직 커밋 안 된 older store의 데이터를 younger load가 SQ에서 직접 받음(주소·크기 일치 시).
- **memory disambiguation**: 주소 모르는 older store를 앞질러 load를 **투기 실행** → 나중에 충돌나면(같은 주소였으면) flush·재실행. 예측기로 충돌 가능성 판단.
- 푸는 문제: 메모리 순서를 지키면서 **MLP(메모리 병렬성)** 최대화. 잘못된 투기는 비쌈(파이프 flush).

### 발전
1. **Chrysos & Emer (1998), *Memory Dependence Prediction using Store Sets*** — store-set 예측기. load↔충돌 store 짝을 학습 → 산업 표준.
2. **Henry Wong(stuffedcow), *Store-to-Load Forwarding and Memory Disambiguation*** — 실제 코어 거동 리버스엔지니어링 방법론.
3. NoSQ·speculative memory bypassing 등 학술 확장.
- 변화: 단순 in-order check → store-set 예측 → **투기 강도↑**(주소 부분일치·뱅킹). load 포트 수 증가(3+/사이클)가 핵심 추세.

### 현대 코어 구현
| 코어 | Load Q | Store Q | load/store 포트 | 비고 |
|---|---|---|---|---|
| **Intel Golden Cove** | ~192 ~ | ~114 ~ | 3 load + 2 store/사이클 ✓ | |
| **Intel Lion Cove** | 더 큼 ~ | 더 큼 ~ | 더 넓음 ~ | |
| **AMD Zen 4** | ~88 ~ | ~64 ~ | 3 load + 2 store(AGU) ~ | |
| **AMD Zen 5** | 더 큼 ~ | 더 큼 ~ | 4 AGU·512b ~ | |
| **Apple Firestorm~M4** | 매우 큼 ~ | 매우 큼 ~ | 3~4 load ~ | RE만 |
| **Qualcomm Oryon** | 큼 | 큼 | 다중 load | Hot Chips |

- **차이·이유**: 대형 윈도우(Apple)일수록 LQ/SQ도 비례 확대(안 그러면 윈도우가 메모리op에서 막힘). load 포트 수 = 데이터공급 대역폭 = IPC 직결 → 모두 3+ load/사이클로 수렴. 디스앰비규에이션 공격성은 flush 비용과 트레이드.
- **★ 네 메모리 해자와 직결**: 이 LQ/SQ·포워딩이 곧 코어↔캐시↔DRAM 경계. PIM·메모리컨트롤러 설계 시 이 위층 거동을 알아야 트래픽을 이해.

### 확인 소스
Chrysos & Emer store sets · **Henry Wong stuffedcow.net**(포워딩 RE) · 7-cpu.com(메모리 latency) · Agner vol.3 메모리 절 · Chips and Cheese 메모리 서브시스템 측정.

---

## 공부 경로 (이 노트를 굴리는 법)
1. **책으로 구조**: González/Latorre/Magklis *Processor Microarchitecture: An Implementation Perspective*(리네이밍·issue·LSQ 구현) → Mike Johnson *Superscalar Microprocessor Design* → MPD/H&P 3장.
2. **강의**: Onur Mutlu Advanced Comp Arch(실제 코어 예시).
3. **수치는 소스에서**: 위 각 §의 "확인 소스"로 표의 ~/? 마커를 ✓로 확정 → 이 노트 갱신(신뢰경계: 마스터리 과목 핵심수치는 사람이 확정).
4. **직접 측정 1건**: 종속체인 스윕으로 네 PC의 ROB 용량 역추정 → "교과서→측정"을 손에 박기.

> 한 줄: **책=원리·구조, 소스(Agner·Chips and Cheese·uops.info·dougallj·제조사 최적화매뉴얼)=현재 수치.** 둘을 합쳐야 "실제 어떻게 구성되는지"가 닫힌다.
