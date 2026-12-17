---
id: 01-03_Sequential_Logic
title: 순차 논리 회로 — Sequential Logic
type: concept
domain: [fundamentals]
status: draft
related: ["01-02_Combinational_Logic", "04-02_Pipelining", "04-01_Datapath"]
source: ["DDCA RISC-V edition Ch.3 (Sequential Logic Design)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch3.pdf"]
---

# 순차 논리 회로 — Sequential Logic

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 래치·플립플롭·레지스터

순차회로는 입력과 현재 상태에서 다음 상태·출력을 계산한다. 조합회로에 상태 저장을 더한 모델이다. D latch는 enable이 활성인 동안 D를 통과시키고, 비활성일 때 값을 유지한다. D flip-flop은 지정한 clock edge 주변의 값을 저장한다. 레지스터는 여러 비트를 함께 저장하는 묶음이다. *DDCA RISC-V Ch.3 강의자료*

동기식 회로에서는 `현재 상태 → 조합논리 → 다음 상태`를 clock 경계로 나눈다. reset의 동기/비동기 여부, 활성 극성, 해제 시점도 설계 계약이다. 초기화되지 않은 상태를 시뮬레이터의 0으로 가정하면 실제 회로와 어긋날 수 있다.

## FSM

FSM은 유한한 상태 집합·전이 함수·출력 함수로 구성한다. Moore 출력은 현재 상태로, Mealy 출력은 현재 상태와 입력으로 결정된다. Mealy는 입력 변화에 빠르게 반응할 수 있지만 입력 경로의 glitch·타이밍도 고려해야 한다.

예를 들어 `IDLE → BUSY → DONE` 제어에서 IDLE의 start는 BUSY 전이를, BUSY의 완료 신호는 DONE 전이를 만든다. 상태별 출력과 불법 상태의 복귀 규칙을 정의한다. binary·one-hot encoding은 flip-flop 수와 decode 깊이를 교환한다. [[04-01_Datapath]]의 멀티사이클 제어가 이 FSM의 응용이다.

## setup·hold와 clock skew

launch clock보다 capture clock이 늦는 시간을 $t_{skew}>0$로 정의하자. jitter·uncertainty를 별도로 제외한 단순 register-to-register 경로는 다음 조건을 만족해야 한다.

$$T\ge t_{pcq}+t_{pd}+t_{setup}-t_{skew}$$
$$t_{ccq}+t_{cd}\ge t_{hold}+t_{skew}$$

<figure>
<svg viewBox="0 0 760 180" role="img" aria-label="레지스터 간 경로에서 clock-to-Q 지연, 조합 경로 지연, setup/hold 여유가 한 클럭 주기 안에 어떻게 배치되는지">
<text x="16" y="18" font-size="11" fill="var(--sub)">한 클럭 주기 T</text>
<path d="M16 26 H740" stroke="var(--sub)" stroke-width="1.1"/>
<line x1="16" y1="26" x2="16" y2="150" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<line x1="740" y1="26" x2="740" y2="150" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<rect x="16" y="50" width="130" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="81" y="71" text-anchor="middle" font-size="9.5" fill="var(--fg)">t_pcq (clk→Q)</text>
<rect x="146" y="50" width="400" height="34" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="346" y="71" text-anchor="middle" font-size="9.5" fill="var(--fg)">t_pd (조합 경로 지연)</text>
<rect x="546" y="50" width="110" height="34" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="601" y="71" text-anchor="middle" font-size="9.5" fill="var(--fg)">t_setup</text>
<rect x="656" y="50" width="84" height="34" fill="var(--sub)" fill-opacity="0.15" stroke="var(--sub)" stroke-dasharray="3 3"/>
<text x="698" y="71" text-anchor="middle" font-size="8.5" fill="var(--sub)">여유</text>
<text x="370" y="105" text-anchor="middle" font-size="10.5" fill="var(--fg)">T ≥ t_pcq + t_pd + t_setup (− skew)</text>
<rect x="16" y="130" width="60" height="26" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="46" y="148" text-anchor="middle" font-size="8.5" fill="var(--fg)">t_ccq</text>
<rect x="76" y="130" width="40" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="96" y="148" text-anchor="middle" font-size="8" fill="var(--fg)">t_cd</text>
<rect x="116" y="130" width="40" height="26" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="136" y="148" text-anchor="middle" font-size="8" fill="var(--fg)">hold</text>
<text x="200" y="148" font-size="9.5" fill="var(--sub)">짧은 경로는 최소 지연이 hold 여유를 먼저 넘겨야 함</text>
</svg>
<figcaption class="figcap">그림 — 긴 경로는 clk→Q·조합지연·setup이 한 주기 안에 들어가야 하고(위), 짧은 경로는 반대로 clk→Q·조합지연 최소값이 hold를 넘어야 한다(아래) — 둘은 서로 다른 제약이라 클럭을 늦춘다고 hold 위반이 풀리지 않는다</figcaption>
</figure>

$t_{pcq}/t_{ccq}$는 clock-to-Q의 최대/최소 지연, $t_{pd}/t_{cd}$는 조합 경로의 최대/최소 지연이다. positive skew는 setup을 돕지만 hold를 어렵게 한다. clock을 느리게 하면 setup 위반은 완화할 수 있지만 같은 edge의 hold 위반은 일반적으로 해결되지 않는다.

## 비동기 입력과 metastability

setup/hold 구간에 입력이 변하면 출력이 일정 시간 0/1로 정착하지 않을 수 있다. 2단 synchronizer는 단일 비트 제어 신호의 실패 확률을 낮추지만 0으로 만들지는 않는다. 여러 비트 데이터를 각각 2단으로 통과시키면 서로 다른 시점의 비트가 합쳐질 수 있다. 데이터 전달에는 handshake·Gray code·비동기 FIFO 등 적절한 CDC 방식이 필요하다.

[[04-02_Pipelining]]은 상태 경계로 긴 조합 경로를 나눠 주파수를 높이지만, 레지스터 비용과 단계 간 제어가 추가된다. 현재 COSE221 폴더가 없어 이 노트는 일반 기초를 유지한다.

## TODO(검증 필요)

- 부호를 명시한 skew 예제로 setup/hold 여유를 계산하고 실제 STA 보고서와 대조한다.
- synchronizer의 MTBF는 대상 셀·clock·입력 빈도 값을 확인한 뒤 계산한다.
