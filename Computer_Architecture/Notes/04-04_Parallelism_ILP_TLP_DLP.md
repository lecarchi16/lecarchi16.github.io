---
id: 04-04_Parallelism_ILP_TLP_DLP
title: 병렬성의 세 형태 — ILP · TLP · DLP
type: concept
domain: [fundamentals]
status: draft
related: [기초_파이프라이닝, 00_CPU_마이크로아키텍처, 02_GPU_아키텍처, 01_DSA_도메인특화아키텍처, 12_데이터센터_아키텍처]
---

# 병렬성의 세 형태 — ILP · TLP · DLP

> AI 초안, 사람 검증 전. "기초" 그룹 — 뒤에 나오는 [[04-08_CPU_Microarchitecture_OoO]]·[[07-01_GPU_Architecture]]가 각각
> 무엇을 "구현"하고 있는지를 미리 분류해두는 노트. 세 형태 각각의 수치·한계는 TODO로 남겨뒀다.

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
<svg viewBox="0 0 860 340" role="img" aria-label="ILP·TLP·DLP가 같은 시간축 위에서 명령어·스레드·데이터를 각각 어떻게 겹치는지 비교">
<defs>
  <marker id="pz1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<text x="16" y="18" font-size="11" fill="var(--sub)">시간 →</text>
<path d="M60 18 H820" fill="none" stroke="var(--sub)" stroke-width="1.2" marker-end="url(#pz1)"/>
<!-- ILP row -->
<text x="16" y="60" font-size="12" font-weight="700" fill="var(--fg)">ILP</text>
<text x="16" y="76" font-size="9" fill="var(--sub)">명령어 스트림 1개</text>
<rect x="60" y="40" width="760" height="56" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="76" y="52" width="110" height="32" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="131" y="72" text-anchor="middle" font-size="10.5" fill="var(--fg)">명령 A</text>
<rect x="150" y="52" width="110" height="32" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="205" y="72" text-anchor="middle" font-size="10.5" fill="var(--fg)">명령 B</text>
<text x="330" y="72" text-anchor="middle" font-size="9" fill="var(--sub)">같은 사이클에 서로 다른 실행 포트로 동시 발행(슈퍼스칼라·OoO)</text>
<!-- TLP row -->
<text x="16" y="138" font-size="12" font-weight="700" fill="var(--fg)">TLP</text>
<text x="16" y="154" font-size="9" fill="var(--sub)">독립 스레드 N개</text>
<rect x="60" y="118" width="760" height="56" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="76" y="126" width="220" height="18" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
<text x="186" y="139" text-anchor="middle" font-size="9.5" fill="var(--fg)">스레드 0 — 코어 0</text>
<rect x="76" y="150" width="340" height="18" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
<text x="246" y="163" text-anchor="middle" font-size="9.5" fill="var(--fg)">스레드 1 — 코어 1</text>
<text x="620" y="150" font-size="9" fill="var(--sub)">서로 다른 코어(또는 같은 코어의 SMT 슬롯)에서 완전히 별개로 진행</text>
<!-- DLP row -->
<text x="16" y="222" font-size="12" font-weight="700" fill="var(--fg)">DLP</text>
<text x="16" y="238" font-size="9" fill="var(--sub)">데이터 레인 M개</text>
<rect x="60" y="202" width="760" height="100" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="76" y="214" width="150" height="24" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="151" y="230" text-anchor="middle" font-size="10" fill="var(--fg)">명령 1개: C = A + B</text>
<path d="M226 226 H260" fill="none" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#pz1)"/>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="266" y="214" width="68" height="24" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="300" y="230">레인0</text>
  <rect x="340" y="214" width="68" height="24" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="374" y="230">레인1</text>
  <rect x="414" y="214" width="68" height="24" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="448" y="230">레인2</text>
  <rect x="488" y="214" width="68" height="24" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="522" y="230">레인3</text>
</g>
<text x="400" y="258" text-anchor="middle" font-size="9" fill="var(--sub)">같은 명령 1개가 레인마다 다른 데이터에 같은 사이클에 적용(SIMD/SIMT)</text>
<text x="400" y="276" text-anchor="middle" font-size="8.5" fill="var(--sub)">레인 분기(branch divergence)가 생기면 레인 일부가 쉬어야 함 — 이 노트의 "DLP 비용"</text>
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
[[04-02_Pipelining]]의 5단계가 ILP의 가장 기초 형태(단계 겹침)다. 거기서 더 나가면:
- **슈퍼스칼라**: 한 사이클에 여러 명령을 디코드·발행(멀티 wide).
- **비순차실행(OoO)**: 독립 명령을 프로그램 순서와 무관하게 먼저 실행 — [[04-08_CPU_Microarchitecture_OoO]]가 이 구현을 다룬다.
- **VLIW**: 하드웨어가 아니라 컴파일러가 미리 독립 명령을 묶어 한 다발로 발행(런타임 스케줄러 없이).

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
이 노트는 분류표일 뿐이다. **진짜 깊이는 vault에 이미 전체 번역돼 있는 원서 장(章)에 있다** —
`_Books/Computer Architecture - A Quantitative Approach/번역_KR/`에 §단위 원문대조로 완결된 상태:
- **ILP 전체(§3.1~3.끝)**: `03_명령어수준병렬성_ILP.md` — 데이터/이름/제어 종속성, 리네이밍, OoO 동적
  스케줄링, speculative disambiguation, ROB를 통한 precise exception 복구, 분기예측기 진화까지
  §단위로 전부 있다. 이 노트의 "ILP wall" 한 줄이 그 원문에서는 몇 섹션 분량이다.
- **DLP 전체**: `04_데이터수준병렬성_벡터SIMD_GPU.md` — 벡터 프로세서·SIMD·GPU(SIMT) 세 갈래를
  원서 기준으로 비교.
- **TLP 전체**: `05_스레드수준병렬성_TLP.md` — 멀티프로세서·캐시 일관성 프로토콜·동기화까지.
- **WSC/DSA**: `06_창고규모컴퓨터_WSC.md`·`07_도메인특화아키텍처_DSA.md` — TLP의 데이터센터 확장,
  DLP의 DSA 극단화를 원서가 직접 다루는 장.

vault 안의 다른 노트는 이 원서 장을 실제 하드웨어 구현·최신 사례로 잇는 다리다:
- [[04-08_CPU_Microarchitecture_OoO]] — ILP를 OoO·리네이밍·ROB로 실제로 추출하는 구현(=03장의 현대 구현체).
- [[07-01_GPU_Architecture]] — DLP를 SIMT·워프 스케줄러로 구현하는 방식(=04장의 최신 세대).
- [[08-01_DSA]]·[[11-05_Datacenter_Architecture]] — 07장·06장의 최신 사례. 단, 이 둘은
  작업표 기준으로도 가장 얕은 템플릿이라 원서 내용을 아직 제대로 반영 못 하고 있다(별도 과제).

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

## 신뢰 가능한 출처와 검증 상태
- 분류 틀: Hennessy & Patterson *Computer Architecture: A Quantitative Approach* Ch.1 개관 + Ch.3(ILP)·
  Ch.4(DLP)·Ch.5(TLP) 장 구성 — 원서 전체 한글 번역이 `_Books/.../번역_KR/03~05_*.md`에 이미 존재.
  이 노트는 그 세 장을 처음 들어가기 전 분류 지도 역할만 하고, 정량 수치·세부 메커니즘은 원문 쪽이
  우선한다. 대조는 아직 안 함 — AI 초안, 사람 검증 전.
