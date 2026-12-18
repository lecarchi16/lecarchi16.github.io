---
id: 04-04_Parallelism_ILP_TLP_DLP
title: 병렬성의 세 형태 — ILP · TLP · DLP
type: concept
domain: [fundamentals]
status: draft
related: [기초_파이프라이닝, 00_CPU_마이크로아키텍처, 02_GPU_아키텍처, 01_DSA_도메인특화아키텍처, 12_데이터센터_아키텍처]
---

# 병렬성의 세 형태 — ILP · TLP · DLP

## 왜 이 분류가 필요한가
"병렬성"이라는 말이 CPU 코어 안에서도, 코어 사이에서도, 데이터 레인 사이에서도 다 쓰여서 섞이기 쉽다.
Hennessy & Patterson *Computer Architecture: A Quantitative Approach*는 이 세 형태를 각각 독립된 장으로
나눈다 — **Ch.3 = ILP, Ch.4 = DLP(벡터·SIMD·GPU), Ch.5 = TLP(멀티프로세서)**. 장 구성 자체가 "무엇을
병렬화하는가"에 대한 답이다. [[04-08_CPU_Microarchitecture_OoO]]는 Ch.3의 구현체, [[07-01_GPU_Architecture]]는 Ch.4의
구현체 — 이 노트는 그 앞에 놓이는 분류표다.

| | 병렬화 대상 | 전형적 구현 | 프로그래머가 보는 모습 |
|---|---|---|
| **ILP** (Instruction-Level Parallelism) | 한 명령어 스트림 안의 서로 독립한 명령들 | 파이프라이닝, 슈퍼스칼라, 비순차실행(OoO), VLIW | 순차 코드 1개 — 병렬화는 하드웨어(또는 컴파일러)가 숨겨서 함 |
| **TLP** (Thread-Level Parallelism) | 서로 독립한 명령어 스트림(스레드·프로세스) | 멀티코어, SMT(동시다중스레딩), 멀티프로세서 | 여러 스레드/프로세스 — 병렬화는 OS·프로그래머가 명시적으로 나눔 |
| **DLP** (Data-Level Parallelism) | 같은 연산을 수많은 데이터 원소에 동시 적용 | SIMD 벡터 유닛, GPU의 SIMT(워프), 시스톨릭 어레이 | 배열 전체에 한 연산 — 병렬화는 벡터화(컴파일러/ISA)가 함 |

## 세 형태가 시간축에서 어떻게 다른가
<figure>
<svg viewBox="0 0 860 316" role="img" aria-label="ILP·TLP·DLP가 같은 시간축 위에서 명령어·스레드·데이터를 각각 어떻게 겹치는지 비교">
<defs>
  <marker id="pz1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<text x="16" y="22" font-size="11" fill="var(--sub)">시간 →</text>
<path d="M160 18 H840" fill="none" stroke="var(--sub)" stroke-width="1.2" marker-end="url(#pz1)"/>
<!-- ILP row -->
<text x="16" y="62" font-size="12" font-weight="700" fill="var(--fg)">ILP</text>
<text x="16" y="80" font-size="9" fill="var(--sub)">명령어 스트림 1개</text>
<rect x="160" y="36" width="684" height="76" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="176" y="46" width="100" height="26" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="226" y="63">명령 A</text>
  <rect x="176" y="78" width="100" height="26" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="226" y="95">명령 B</text>
  <rect x="284" y="46" width="100" height="26" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="334" y="63">명령 C</text>
  <rect x="284" y="78" width="100" height="26" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="334" y="95">명령 D</text>
</g>
<text x="404" y="69" font-size="9.5" fill="var(--sub)">한 사이클에 독립 명령 2개를</text>
<text x="404" y="85" font-size="9.5" fill="var(--sub)">서로 다른 실행 포트로 발행(2-wide 슈퍼스칼라)</text>
<!-- TLP row -->
<text x="16" y="150" font-size="12" font-weight="700" fill="var(--fg)">TLP</text>
<text x="16" y="168" font-size="9" fill="var(--sub)">독립 스레드 N개</text>
<rect x="160" y="126" width="684" height="68" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="176" y="136" width="240" height="20" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
<text x="296" y="150" text-anchor="middle" font-size="9.5" fill="var(--fg)">스레드 0 — 코어 0</text>
<rect x="176" y="164" width="300" height="20" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
<text x="326" y="178" text-anchor="middle" font-size="9.5" fill="var(--fg)">스레드 1 — 코어 1</text>
<text x="496" y="157" font-size="9.5" fill="var(--sub)">서로 다른 코어(또는 같은 코어의 SMT 슬롯)에서</text>
<text x="496" y="173" font-size="9.5" fill="var(--sub)">완전히 별개로 진행</text>
<!-- DLP row -->
<text x="16" y="232" font-size="12" font-weight="700" fill="var(--fg)">DLP</text>
<text x="16" y="250" font-size="9" fill="var(--sub)">데이터 레인 M개</text>
<rect x="160" y="208" width="684" height="96" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="176" y="222" width="150" height="26" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="251" y="239" text-anchor="middle" font-size="10" fill="var(--fg)">명령 1개: C = A + B</text>
<path d="M326 235 H360" fill="none" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#pz1)"/>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="366" y="222" width="68" height="26" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="400" y="239">레인0</text>
  <rect x="440" y="222" width="68" height="26" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="474" y="239">레인1</text>
  <rect x="514" y="222" width="68" height="26" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="548" y="239">레인2</text>
  <rect x="588" y="222" width="68" height="26" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="622" y="239">레인3</text>
</g>
<text x="176" y="274" font-size="9.5" fill="var(--sub)">같은 명령 1개가 레인마다 다른 데이터에 같은 사이클에 적용(SIMD/SIMT)</text>
<text x="176" y="292" font-size="9" fill="var(--sub)">레인 분기(branch divergence)가 생기면 일부 레인이 쉰다</text>
</svg>
<figcaption class="figcap">그림 — ILP는 한 스트림 안에서 명령을 겹치고, TLP는 스트림 자체를 여러 개 두고, DLP는 명령 하나를 여러 데이터 레인에 복제한다</figcaption>
</figure>

## 겹침의 단위가 다르면 측정 지표도 다르다
세 형태는 "얼마나 잘 겹쳤는가"를 서로 다른 숫자로 잰다 — 이 숫자가 다르다는 것 자체가 세 형태가
같은 축이 아니라는 증거다.
- **ILP → IPC**(cycles당 commit된 명령어 수). 이상적 스칼라 파이프라인의 상한은 1, 슈퍼스칼라·OoO는
  그 위로 올라가려는 시도.
- **TLP → 코어/스레드 수에 대한 스피드업**. 이론 상한은 Amdahl's law — 전체 작업의 병렬화 가능 비율이
  병목이 된다(순차 구간이 조금만 있어도 코어를 아무리 늘려도 그 구간에서 막힘).
- **DLP → 레인 활용률**(SIMD/SIMT 너비 대비 실제로 일하는 레인의 비율). AVX-512는 레인 16개(32비트
  기준), GPU 워프는 보통 32스레드 — 분기 발산으로 레인이 쉬면 이 비율이 떨어진다.

## ILP — 한 스트림 안에서 겹친다
순차 코드 한 줄기 안에서 서로 독립인 명령을 찾아 동시에 진행한다. 겹치는 방법은 세 축으로 갈린다 — **단계를 얼마나 잘게 나누는가(깊이)**, **한 사이클에 몇 개를 내보내는가(폭)**, **누가 먼저 실행되는가(순서)**.

| 방식 | 한 사이클 발행 수 | 실행 순서 | 스케줄을 정하는 쪽 |
|---|---|---|---|
| 스칼라 파이프라인 | 1 | 프로그램 순서 | 하드웨어 |
| 슈퍼파이프라인 | 1 (사이클이 짧음) | 프로그램 순서 | 하드웨어 |
| 인오더 슈퍼스칼라 | 최대 N | 프로그램 순서 | 하드웨어 |
| 비순차(OoO) 슈퍼스칼라 | 최대 N | 피연산자가 준비된 순서 | 하드웨어 |
| VLIW | 묶음 1개(명령 N개) | 컴파일러가 정한 순서 | 컴파일러 |

### 파이프라이닝 — 단계를 겹친다
- [[04-02_Pipelining]]의 5단계가 ILP의 가장 기초 형태다. 명령 하나가 끝나기 전에 다음 명령이 앞 단계에 들어온다.
- 한 사이클에 새로 들어가는 명령은 하나뿐이라 이상적 IPC 상한은 1이다.

### 슈퍼파이프라이닝 — 단계를 더 잘게 쪼갠다
- **정의**: 파이프라인 단계를 더 많이 나눠 단계마다 할 일을 줄이고, 그만큼 클록 주파수를 올린다. 한 사이클에 새로 들어가는 명령은 여전히 1개지만 사이클이 짧아져 단위 시간당 처리하는 명령 수가 늘어난다.
- **예**: MIPS R4000(1991)이 8단계로 쪼개 "슈퍼파이프라인"이라는 이름을 붙였다. Intel Pentium 4(NetBurst, 2000)는 20단계, 후속 Prescott는 31단계까지 갔다.
- **깊게 쪼갤수록 커지는 비용**:
	- 단계 사이 파이프라인 레지스터의 지연은 쪼개도 줄지 않아서, 단계가 짧아질수록 그 고정 지연의 비중이 커진다.
	- 분기 오예측 때 버리는 명령 수가 단계 수에 비례해 늘어난다.
	- 결과가 나오기까지 단계가 길어져, 포워딩으로도 못 숨기는 데이터 해저드 stall이 늘어난다.
	- 클록을 올리면 전력이 급격히 늘어 power wall에 부딪힌다. NetBurst 이후 Intel이 더 짧은 파이프라인의 Core 계열로 돌아간 이유다.
- **슈퍼스칼라와의 차이**: 슈퍼파이프라이닝은 시간축으로 잘게(사이클 단축), 슈퍼스칼라는 공간축으로 넓게(사이클당 여러 개) 겹친다. 현대 코어는 둘을 적당한 선에서 함께 쓴다.

### 슈퍼스칼라 — 한 사이클에 여러 개를 내보낸다
- **정의**: 페치·디코드·발행 폭을 N으로 넓혀, 한 사이클에 독립 명령을 최대 N개까지 서로 다른 실행 유닛에 발행한다. 이상적 IPC 상한 = 발행 폭 N.
- **필요한 하드웨어**: 명령 N개를 한 번에 가져오는 페치, 디코더 N개, 여러 실행 유닛, 늘어난 레지스터 파일 포트(피연산자 2개짜리 명령 N개면 읽기 2N·쓰기 N), 같은 묶음 안의 명령끼리 의존성 검사, 결과를 바로 넘기는 바이패스 경로.
- **비용이 폭보다 빨리 커진다**: 같은 묶음 안 의존성 검사는 명령 쌍마다 비교해야 해서 대략 N²에 비례하고, 바이패스 경로도 실행 유닛 수에 따라 제곱에 가깝게 늘어난다. 그래서 폭을 두 배로 늘리면 면적·전력·사이클 시간 부담이 두 배보다 크다.
- **인오더 슈퍼스칼라**: 프로그램 순서대로 앞에서부터 독립인 명령만 묶어 발행한다. 앞 명령이 막히면 뒤 명령도 같이 멈춘다. 원조 Pentium(1993)의 U·V 두 파이프, ARM Cortex-A53·A55의 dual-issue가 이 방식이다.
- **실제 IPC가 N에 못 미치는 이유**: 진짜 의존성(RAW), 분기 오예측, 캐시 미스. 넓게 만들어도 채울 독립 명령이 없으면 슬롯이 빈다.

### 비순차 실행(OoO) — 기다리는 명령을 건너뛴다
- **문제**: 인오더 코어는 앞 명령이 캐시 미스로 수백 사이클 막히면, 그 결과와 무관한 뒤 명령까지 같이 기다린다.
- **해법**: 명령을 윈도에 모아두고 피연산자가 준비된 것부터 실행한 뒤, 결과는 프로그램 순서대로 커밋한다. 겉으로는 순차 실행처럼 보인다.
- **세 장치**:
	- **리네이밍**: 아키텍처 레지스터를 물리 레지스터에 다시 대응시켜 가짜 의존성(WAR·WAW)을 없앤다.
	- **스케줄러(예약 스테이션)**: 준비된 명령을 골라 실행 포트에 발행한다.
	- **ROB(리오더 버퍼)**: 결과를 프로그램 순서로 커밋해 정밀 예외와 투기 실행 복구를 보장한다.
- **기원**: Tomasulo 알고리즘(IBM System/360 Model 91, 1967)이 예약 스테이션과 리네이밍의 원형이다. ROB로 순서대로 커밋하는 방식은 Smith·Pleszkun(1985)의 정밀 인터럽트 구현에서 나왔다.
- **슈퍼스칼라와의 관계**: 폭과 순서는 따로 정하는 축이다. 현대 고성능 코어는 둘을 합친 **넓은 비순차 슈퍼스칼라**다. 구현 구조는 [[04-08_CPU_Microarchitecture_OoO]]에 있다.

### VLIW — 컴파일러가 미리 묶는다
- 하드웨어가 아니라 컴파일러가 독립 명령을 미리 찾아 한 다발로 묶어 발행한다. 런타임 스케줄러가 없어 하드웨어는 단순하지만, 컴파일 시점에 모르는 지연(캐시 미스 등)에는 대응하지 못한다.

**한계(ILP wall)**: 한 명령어 스트림에서 짜낼 수 있는 독립 명령 수에는 수확 체감이 온다 — OoO 윈도를
두 배로 키워도 추출되는 ILP가 그만큼 안 늘어난다([[00-02_CPU_Stack]]이 "ILP 한계"로 적어둔 지점). 이게 TLP·
DLP 쪽으로 투자가 옮겨간 이유다.

## TLP — 스트림을 여러 개 둔다
독립적으로 실행 가능한 스레드·프로세스를 물리적으로 다른 자원에 동시에 돌린다.
- **멀티코어**: 완전히 분리된 코어 각각이 자기 스트림을 실행.
- **SMT(동시다중스레딩)**: 한 코어 안의 실행 포트를 여러 스레드가 사이클마다 나눠 써서, ILP로 못 채운
  빈 포트를 다른 스레드의 명령으로 채운다 — 같은 하드웨어에서 ILP의 수확 체감을 TLP로 보완하는 지점.
  **미세(fine-grained) SMT**는 매 사이클 스레드를 전환하고, **거친(coarse-grained) SMT**는 한 스레드가
  긴 지연(캐시 미스 등)을 만났을 때만 전환한다 — Intel Hyper-Threading은 동시발행형(simultaneous)으로
  둘 다와 또 다르게, 매 사이클 여러 스레드의 명령을 섞어 같은 실행 포트에 동시 발행한다.
- **멀티프로세서/데이터센터 규모**: [[11-05_Datacenter_Architecture]]의 "서버 한 대가 아니라 건물 하나가
  컴퓨터"가 TLP를 랙·클러스터 단위로 확장한 것.

프로그래머(또는 OS 스케줄러)가 스레드 경계를 **명시적으로** 나눠야 한다는 게 ILP와의 핵심 차이 — ILP는
순차 코드 1개를 하드웨어가 알아서 겹치지만, TLP는 "이 작업을 N개로 쪼갠다"는 결정이 소프트웨어 쪽에 있다.

## DLP — 명령 하나를 데이터 여럿에 복제한다
같은 연산을 수많은 데이터 원소에 동시 적용. 명령어 하나가 여러 데이터 레인을 동시에 움직인다는 점에서
ILP·TLP와 다른 축이다.
- **SIMD 벡터 유닛**: CPU 안의 고정 폭 레인(예: AVX-512의 512비트 레인).
- **SIMT(워프)**: [[07-01_GPU_Architecture]]의 워프 단위 실행 — [[04-02_Pipelining]]의 "더 깊이" 섹션이 이미
  "제어 해저드가 워프 분기(branch divergence)로 다시 등장한다"고 짚어둔 지점이 바로 여기.
- **시스톨릭 어레이**: [[08-01_DSA]]의 행렬곱 전용 PE 그리드 — 데이터가 레인 사이를
  흐르며 재사용되는 DLP의 극단형.

**비용**: 레인 중 일부가 분기(branch divergence)나 불균등 작업량으로 쉬면 그만큼 레인 활용률이 떨어진다
— SIMD/SIMT 전용 성능 손실 패턴으로, ILP의 파이프라인 스톨·TLP의 로드 불균형과는 별개 문제다.

## 세 형태는 겹쳐서 쓰인다
현대 고성능 CPU 한 코어는 ILP(OoO)와 DLP(SIMD 유닛)를 동시에 품고 있고, 그 코어가 TLP로 여러 개 묶여
칩을 이룬다. [[00-02_CPU_Stack]]이 "층마다" 보여주는 CPU 한 장이 사실 이 세 형태의 중첩이다 — 어느
층에서 어떤 형태의 병렬성을 쓰는지 구분하는 게 이 노트의 목적.

## 더 깊이 — 이 위에 쌓이는 심화 노트
Hennessy & Patterson *Computer Architecture: A Quantitative Approach*의 장 구성이 이 분류를 그대로 따른다:
- **3장 ILP**: 데이터/이름/제어 종속성, 리네이밍, OoO 동적 스케줄링, speculative disambiguation, ROB를 통한
  precise exception 복구, 분기예측기 진화.
- **4장 DLP**: 벡터 프로세서·SIMD·GPU(SIMT) 세 갈래 비교.
- **5장 TLP**: 멀티프로세서·캐시 일관성 프로토콜·동기화.
- **6장 WSC·7장 DSA**: TLP의 데이터센터 확장, DLP의 DSA 극단화.

각 장을 실제 하드웨어 구현·최신 사례로 잇는 노트:
- [[04-08_CPU_Microarchitecture_OoO]] — ILP를 OoO·리네이밍·ROB로 실제로 추출하는 구현(3장의 현대 구현체).
- [[07-01_GPU_Architecture]] — DLP를 SIMT·워프 스케줄러로 구현하는 방식(4장의 최신 세대).
- [[08-01_DSA]]·[[11-05_Datacenter_Architecture]] — 7장·6장의 최신 사례.

## 여기서 겹치는 과목
- COSE222(컴퓨터구조) — 이 분류 자체가 과목 초반 개관(Flynn 분류·Amdahl's law)의 핵심 틀
- COSE222 후반/COSE321(컴퓨터시스템설계) — ILP 파트는 [[04-08_CPU_Microarchitecture_OoO]]·[[04-02_Pipelining]]로,
  DLP 파트는 [[07-01_GPU_Architecture]]로 이어짐
- DCSS301(운영체제) — TLP의 소프트웨어 쪽 절반(스레드·프로세스 스케줄링)이 여기서 다뤄짐 — 이 노트는
  하드웨어가 TLP를 "받는" 쪽(코어·SMT 슬롯)만 다룬다

## TODO(검증 필요)
- Flynn의 분류(SISD/SIMD/MISD/MIMD)와 이 ILP/TLP/DLP 분류의 정확한 대응 관계 — 완전히 같은 축인지,
  Flynn은 하드웨어 구조 분류이고 이쪽은 "무엇을 병렬화하는가" 분류라 다른 차원인지 확인.
- Amdahl's law를 TLP(코어 수 확장)와 DLP(레인 수 확장)에 각각 적용했을 때 수확 체감 곡선이 왜 다른지
  수치 예시.
- ILP wall의 구체적 수치(OoO 윈도 크기 대 IPC 증가율 실측 그래프).

## 출처
- 분류 틀: Hennessy & Patterson, *Computer Architecture: A Quantitative Approach* Ch.1 개관, Ch.3(ILP)·Ch.4(DLP)·Ch.5(TLP)
- 정밀 인터럽트와 ROB: Smith & Pleszkun(1985)
- 예약 스테이션·리네이밍의 원형: Tomasulo, "An Efficient Algorithm for Exploiting Multiple Arithmetic Units"(IBM Journal, 1967)
