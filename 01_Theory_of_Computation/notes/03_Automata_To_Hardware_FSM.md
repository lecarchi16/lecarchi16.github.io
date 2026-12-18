---
title: 유한 오토마타가 회로가 될 때 — DFA, Moore·Mealy, 하드웨어 FSM
source: ["Sipser 3판 1.1절 (DFA 정의)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/MIT_6.004_ComputationStructures/lectures/L06_Finite_State_Machines.html", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/MIT_6.004_ComputationStructures/lectures/L10b_Models_of_Computation.html", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch3.pdf"]
related: ["[[01_Automata_And_Programming_Languages]]", "[[01-03_Sequential_Logic]]", "[[04-03_Branch_Prediction]]"]
domain: [theory, computer-architecture]
status: draft-claude
---

# 유한 오토마타가 회로가 될 때 — DFA, Moore·Mealy, 하드웨어 FSM

**한 줄**: 계산이론의 DFA와 논리설계의 FSM은 같은 기계다. 상태 집합은 플립플롭, 전이 함수는 조합논리, 시작 상태는 reset이 된다. "유한하다"는 한계도 그대로 회로의 한계가 된다.

## 0. 이 노트에서 잡을 것

- DFA를 수학적으로 정확히 쓰고, 거기에 출력을 붙이면 Moore·Mealy 기계가 된다.
- 그 정의의 각 부품이 회로의 어느 부품이 되는지 일대일로 맞춘다.
- 계산이론과 논리설계가 같은 질문을 다른 이름으로 부르는 곳을 짝지어 본다.
- 실제 컴퓨터는 FSM인가 튜링 기계인가에 답한다.

## 1. DFA를 정확히 쓰면

[[01_Automata_And_Programming_Languages]]의 "1이 짝수 개인가" 기계를 수학으로 적으면 다섯 개의 부품이 나온다.

$$M = (Q,\ \Sigma,\ \delta,\ q_0,\ F)$$

| 기호 | 뜻 | 짝수 패리티 기계에서 |
|---|---|---|
| $Q$ | 상태의 유한 집합 | {짝, 홀} |
| $\Sigma$ | 입력 알파벳 | {0, 1} |
| $\delta: Q \times \Sigma \to Q$ | 전이 함수 | δ(짝, 1) = 홀, δ(홀, 1) = 짝, 0이면 제자리 |
| $q_0 \in Q$ | 시작 상태 | 짝 |
| $F \subseteq Q$ | 수락 상태 집합 | {짝} |

- δ가 **함수**라는 점이 "결정적(deterministic)"의 뜻이다. (상태, 글자) 쌍마다 다음 상태가 정확히 하나다.
- 논리설계에서 말하는 "전이도가 올바를 조건"(상태마다 화살표가 서로 겹치지 않고 모든 입력을 덮는다)은 δ가 함수라는 조건을 그림으로 말한 것이다.

## 2. 출력을 붙이면: Moore 기계와 Mealy 기계

DFA는 입력을 **끝까지 다 읽은 뒤** 예/아니오 한 번만 답한다. 회로는 끝이 없다. clock이 뛸 때마다 계속 무언가를 내보내야 한다. 그래서 "수락 여부" 대신 **출력 함수**를 단다.

| 기계 | 정의 | 출력 함수 |
|---|---|---|
| Moore | $(Q, \Sigma, \Lambda, \delta, \lambda, q_0)$ | $\lambda: Q \to \Lambda$ — 상태만 보고 출력 |
| Mealy | $(Q, \Sigma, \Lambda, \delta, \lambda, q_0)$ | $\lambda: Q \times \Sigma \to \Lambda$ — 상태와 지금 입력을 보고 출력 |

- $\Lambda$는 출력 알파벳이다. 입력 문자열 하나를 받아 출력 문자열 하나를 내므로 이런 기계를 **변환기(transducer)**라고도 부른다.
- **DFA는 Moore 기계의 특수한 경우다.** 출력 알파벳을 {0, 1}로 두고 $\lambda(q) = 1 \iff q \in F$로 정하면, 매 순간의 출력이 "지금까지 읽은 문자열을 수락하는가"가 된다.
- **둘은 같은 일을 할 수 있다.** 다만 Moore 출력이 한 단계 늦다.
	- Mealy → Moore로 바꾸려면 상태를 (원래 상태, 직전 출력) 쌍으로 쪼갠다. 상태가 최대 $|Q| \times |\Lambda|$개로 늘 수 있다.
	- 예: "직전 두 입력이 11이면 1"은 Mealy로 2상태, Moore로 3상태다. 회로와 타이밍 비교는 [[01-03_Sequential_Logic]].

## 3. 회로로 옮기기

| 수학 | 회로 | 비고 |
|---|---|---|
| $Q$ | 상태 레지스터(플립플롭 k개) | binary면 $k = \lceil \log_2 \lvert Q\rvert \rceil$, one-hot이면 $k = \lvert Q\rvert$ |
| $\Sigma$ | 입력선 | 한 clock edge에 글자 하나를 읽는다. 글자가 m비트면 입력선 m개 |
| $\delta$ | 다음 상태 논리(조합회로) | 진리표 = 전이표 |
| $q_0$ | reset 값 | reset이 레지스터를 시작 상태 인코딩으로 맞춘다 |
| $F$ 또는 $\lambda$ | 출력 논리(조합회로) | Moore면 레지스터 출력만, Mealy면 입력도 받는다 |
| "문자열을 다 읽었다" | 없음 | 회로는 끝이 없고 매 cycle 출력을 낸다 |

짝수 패리티 기계를 그대로 옮기면 플립플롭 하나와 게이트 두 개가 된다. 상태를 짝=0, 홀=1로 인코딩하면:

- 1을 읽으면 상태가 뒤집히고 0이면 그대로 → $S' = S \oplus A$
- 짝이면 수락 → $\text{수락} = \overline{S}$

<figure style="overflow-x:auto"><svg style="min-width:600px" viewBox="0 0 720 196" role="img" aria-label="짝수 패리티 DFA를 회로로 옮긴 그림. 입력 A와 현재 상태 S가 XOR으로 들어가 다음 상태가 되고, D 플립플롭이 상태를 저장하며, NOT 게이트가 수락 여부를 낸다">
<defs><marker id="toc3A" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="80" font-size="12" fill="var(--sub)">입력 A (Σ)</text>
<path d="M16,95 H148" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#toc3A)"/>
<rect x="150" y="70" width="120" height="50" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="210" y="92" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">XOR</text>
<text x="210" y="110" text-anchor="middle" font-size="11" fill="var(--sub)">δ — 다음 상태</text>
<path d="M270,95 H338" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#toc3A)"/>
<text x="304" y="88" text-anchor="middle" font-size="12" fill="var(--sub)">S′</text>
<rect x="340" y="70" width="130" height="50" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="405" y="92" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">D 플립플롭</text>
<text x="405" y="110" text-anchor="middle" font-size="11" fill="var(--sub)">Q — 짝 = 0, 홀 = 1</text>
<text x="405" y="40" text-anchor="middle" font-size="11" fill="var(--sub)">reset → S = 0 (q₀ = 짝)</text>
<path d="M405,46 V68" stroke="var(--sub)" stroke-width="1.2" stroke-dasharray="3 3" marker-end="url(#toc3A)"/>
<path d="M470,95 H548" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#toc3A)"/>
<circle cx="500" cy="95" r="3" fill="var(--sub)"/>
<rect x="550" y="70" width="74" height="50" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="587" y="92" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">NOT</text>
<text x="587" y="110" text-anchor="middle" font-size="11" fill="var(--sub)">F (λ)</text>
<path d="M624,95 H664" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#toc3A)"/>
<text x="668" y="99" font-size="12" fill="var(--fg)">수락</text>
<path d="M500,95 V158 H210 V122" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#toc3A)"/>
<text x="355" y="178" text-anchor="middle" font-size="11" fill="var(--sub)">현재 상태 S를 다시 δ로</text>
</svg><figcaption>DFA 다섯 부품이 회로 부품 하나씩이 된다. 상태 집합 → 플립플롭, 전이 함수 → XOR, 시작 상태 → reset, 수락 집합 → 출력 논리.</figcaption></figure>

- 이 회로에 `1011`을 한 cycle에 한 비트씩 넣으면 상태는 0 → 1 → 1 → 0 → 1로 바뀌고, 마지막 수락 출력은 0이다. [[01_Automata_And_Programming_Languages]]에서 손으로 돌린 표와 같다.

## 4. 같은 질문, 두 이름

| 계산이론 | 논리설계 | 같은 점 |
|---|---|---|
| DFA 최소화 (구별 불가능한 상태 합치기) | 상태 줄이기 (equivalent state 병합) | "어떤 입력열을 넣어도 출력이 같은 두 상태는 하나로 합친다" |
| 두 DFA가 같은 언어를 인식 | 두 FSM이 equivalent | 모든 입력열에 같은 출력열을 내면 내부 구조가 달라도 같은 기계로 본다 |
| 곱 구성 (product construction) | FSM을 나란히 돌리기, factoring | 상태 m개와 n개 기계를 합치면 상태 쌍 m×n개 |
| NFA (여러 상태에 동시에 있음) | one-hot 레지스터에 여러 비트가 동시에 1 | 활성 상태 집합을 비트벡터로 들고 다닌다 |
| NFA → DFA 부분집합 구성 | one-hot NFA 회로를 binary 상태로 다시 인코딩 | 나타날 수 있는 활성 비트 패턴(상태 집합)마다 코드 하나, 최악이면 $2^n$개 |

- 최소화의 판정 기준은 두 분야가 똑같다. 두 상태가 같으려면 (1) 출력이 같고 (2) 모든 입력에 대해 같은 상태로 가야 한다. 계산이론은 이 기준을 "구별하는 입력열이 존재하지 않는다"로 말한다.
- NFA를 one-hot으로 바로 회로로 만들면 DFA로 바꿀 때 생기는 상태 폭발을 피한다. 하드웨어 정규식 매칭 엔진이 이 방식을 쓴다.

## 5. 유한하다는 한계가 회로에서 보이는 곳

**셀 수 없다**

- 괄호 짝 맞추기는 FSM으로 안 된다. 여는 괄호 수에 상한이 없는데 상태 수는 정해져 있기 때문이다([[01_Automata_And_Programming_Languages]] 2절).
- 회로로 말하면 k비트 상태 레지스터는 $2^k$까지만 센다. 그 이상은 같은 상태를 다시 밟는다.

**입력 없이 돌면 반드시 되풀이한다**

- 입력이 없는 FSM(카운터, LFSR)은 상태가 $2^k$개뿐이라 늦어도 $2^k$ cycle 안에 이미 지난 상태로 돌아온다(비둘기집). 그 뒤로는 같은 순서를 영원히 반복한다.
- k비트 카운터의 주기가 $2^k$를 넘을 수 없는 이유이고, 의사난수 생성기가 "의사"인 이유다.

**분기 예측기는 유한한 기억으로 미래를 맞힌다**

- 2비트 포화 카운터는 상태 4개짜리 Moore 기계다. 출력(예측)은 상태의 최상위 비트로 정해진다.
- 카운터의 상태 4개는 "최근에 taken이 얼마나 많았나"를 세는 데 쓰인다. 전이 규칙이 +1/−1뿐이라 "어떤 순서였나"는 상태에 남지 않는다. 그래서 `TNTN...` 같은 주기 패턴을 못 맞힌다.
- 전역 이력 레지스터(GHR)는 "최근 N개 결과"를 그대로 기억하는 FSM이다. 상태가 $2^N$개라서 N개보다 먼 과거에 따라 갈리는 패턴은 구분하지 못한다. 이력을 길게 쓰려고 TAGE 같은 구조가 나온 배경이 이것이다.
- 자세한 구조와 정확도 계산은 [[04-03_Branch_Prediction]].

## 6. 실제 컴퓨터는 FSM인가, 튜링 기계인가

- **글자 그대로면 FSM이다.** 레지스터·캐시·DRAM·디스크를 다 합쳐도 비트 수가 유한하다. 전체 비트가 B개면 상태가 $2^B$개인 거대한 FSM이다.
- **모델로는 튜링 기계가 맞다.** $2^B$는 상상할 수 없이 크고, 프로그램은 메모리를 테이프처럼 쓴다. 메모리가 모자라면 더 붙이면 되고, 그 사이 기계 설계는 바뀌지 않는다. 그래서 "메모리 크기 안에서는 튜링 기계가 할 수 있는 모든 계산을 한다"고 본다.
- **CPU 안의 제어 장치는 진짜 FSM이다.** 튜링 기계 그림의 "유한 제어부"가 바로 이것이고, 테이프 역할은 메모리가 한다.
- **범용 튜링 기계 = 프로그램 내장 컴퓨터.** 범용 튜링 기계는 "다른 기계의 설명"과 "입력"을 테이프에서 함께 읽고 그 기계를 흉내 낸다. 프로그램을 데이터처럼 메모리에 넣고 실행하는 지금의 컴퓨터가 이 구조다.
- ISA가 범용이 되는 문턱은 낮다. **조건 분기와 간단한 산술**만 있으면 범용 튜링 기계를 흉내 낼 수 있다(메모리 크기 한도 안에서).

## 7. FSM이 나오는 곳

| 분야 | 어디서 | 노트 |
|---|---|---|
| 논리설계 | 설계 절차, 인코딩, HDL 코드 | [[01-03_Sequential_Logic]] |
| CPU 제어 | 멀티사이클 제어 장치 (Moore) | [[04-01_Datapath]] |
| 분기 예측 | 2비트 포화 카운터, 이력 레지스터 | [[04-03_Branch_Prediction]] |
| 캐시 일관성 | 캐시 줄마다 MESI 상태 (Mealy 표기) | [[05-02_Cache_Coherence]] |
| 프리페치 | stride 예측 표 항목마다 4상태 | [[05-08_Prefetching_Compression]] |
| DRAM | 뱅크마다 Idle·Active·Precharging, 컨트롤러가 명령을 고름 | [[05-04_DRAM_Organization]] |
| NAND 플래시 | 페이지마다 Free·Valid·Invalid, garbage collection | [[05-10_NAND_Flash]] |
| PCIe | 링크 학습 상태 기계(LTSSM) | [[09-02_PCIe]] |
| 컴파일러 | 렉서의 DFA | [[01_Compiler_Flow]] |
| 프로그래밍 언어 | KFAE 기계: 같은 전이 시스템이지만 상태가 무한 | [[08_Control_and_Continuations]] |
| 검증 | 시스템을 유한 상태 모델로 두고 성질을 검사 | [[02_Formal_Language_Two_Roles]] |

## 8. 스스로 확인

<details><summary>DFA와 Moore 기계는 무엇이 다른가?</summary>
DFA는 입력을 다 읽은 뒤 수락 여부를 한 번 답한다. Moore 기계는 매 단계 출력을 낸다. 출력을 {0, 1}로 두고 "수락 상태면 1"로 정하면 DFA가 곧 Moore 기계다.
</details>

<details><summary>상태가 5개인 FSM을 binary로 인코딩하면 플립플롭이 몇 개인가? 4개로 줄이면?</summary>
⌈log₂5⌉ = 3개, 4개로 줄이면 2개다. 다음 상태 논리를 ROM으로 만든다면 주소 비트가 하나 줄어 표 크기가 절반이 된다.
</details>

<details><summary>8비트 카운터가 입력 없이 돌 때 주기가 256을 넘을 수 없는 이유는?</summary>
상태가 2⁸ = 256개뿐이라 257번째 상태는 반드시 이전 상태와 겹친다. 그 순간부터 같은 순서를 반복한다.
</details>

<details><summary>컴퓨터의 메모리가 유한한데 왜 튜링 기계로 모델링하나?</summary>
상태 수가 2^(전체 비트 수)로 너무 커서 FSM으로 다루는 것이 의미가 없다. 프로그램은 메모리를 테이프처럼 쓰고, 메모리를 늘려도 기계 설계는 그대로다. 그래서 메모리 크기 한도 안에서 튜링 기계와 같은 계산을 한다고 본다.
</details>

<details><summary>2비트 카운터 예측기가 TNTN... 패턴을 못 맞히는 이유를 계산이론 말로 하면?</summary>
카운터의 전이 규칙은 taken이면 +1, not taken이면 −1뿐이라 상태에 "최근 taken 빈도"만 남고 "직전 결과가 무엇이었나"는 남지 않는다. TNTN을 맞히려면 직전 결과를 기억해 반대로 예측해야 한다. 그래서 직전 결과들을 그대로 상태로 기억하는 FSM(이력 레지스터)을 붙인다.
</details>
