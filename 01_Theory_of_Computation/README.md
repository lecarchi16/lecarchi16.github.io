# 01. Theory of Computation — 공부방

## 개요

무엇이 계산 가능하고 무엇이 본질적으로 어려운가를 다룬다. 기억할 수 있는 것이 상태뿐인 기계(유한 오토마타)에서 시작해 스택(푸시다운 오토마타), 무한 테이프(튜링 기계)를 차례로 더하며 각 기계가 인식하는 언어의 계층을 세우고, 튜링 기계로도 풀 수 없는 문제와 풀 수 있어도 어려운 문제(P·NP)로 끝난다.

CS 전체의 뼈대다. 여기서 소프트웨어(의미론·프로그래밍 언어·컴파일러)와 하드웨어(유한 상태 기계 → 회로)로 갈라진다.

## 단원 구조

번호는 COSE215 계산이론의 강의 번호와 같다.

| 번호 | 구분 | 단원 | 중심 대상 |
|---|---|---|---|
| 01 | 기초 | Mathematical Preliminaries | 집합·관계·함수, 귀납법, 증명 기법, 문자열과 언어 |
| 03 | 유한 오토마타 | Deterministic Finite Automata (DFA) | 상태, 전이 함수, 수락 |
| 04 | 유한 오토마타 | Nondeterministic Finite Automata (NFA) | 비결정 전이, 부분집합 구성 |
| 05 | 유한 오토마타 | ε-NFA | ε-전이, ε-closure |
| 06 | 유한 오토마타 | Regular Expressions and Languages | 정규식의 문법과 의미 |
| 07 | 유한 오토마타 | Equivalence of Regular Expressions and Finite Automata | 정규식 ↔ 오토마타 변환 |
| 08 | 유한 오토마타 | Closure Properties of Regular Languages | 합집합·연결·스타·여집합·교집합 |
| 09 | 유한 오토마타 | The Pumping Lemma for Regular Languages | 정규 언어가 아님을 증명 |
| 10 | 유한 오토마타 | Equivalence and Minimization of Finite Automata | 상태 동치, 최소 DFA |
| 11 | 푸시다운 오토마타 | Context-Free Grammars and Languages | 생성 규칙, 유도 |
| 12 | 푸시다운 오토마타 | Examples of Context-Free Grammars | 문법 설계 |
| 13 | 푸시다운 오토마타 | Parse Trees and Ambiguity | 파스 트리, 모호성 |
| 14 | 푸시다운 오토마타 | Pushdown Automata (PDA) | 유한 제어 + 스택 |
| 15 | 푸시다운 오토마타 | Examples of Pushdown Automata | PDA 설계 |
| 16 | 푸시다운 오토마타 | Equivalence of PDA and CFG | CFG ↔ PDA 변환 |
| 17 | 푸시다운 오토마타 | Deterministic Pushdown Automata (DPDA) | 결정적 PDA와 파싱 |
| 18 | 푸시다운 오토마타 | Normal Forms of Context-Free Grammars | 촘스키 정규형 |
| 19 | 푸시다운 오토마타 | Closure Properties of Context-Free Languages | 닫히는 연산과 닫히지 않는 연산 |
| 20 | 푸시다운 오토마타 | The Pumping Lemma for Context-Free Languages | 문맥 자유 언어가 아님을 증명 |
| 21 | 튜링 기계 | Turing Machines (TMs) | 테이프·헤드·전이 |
| 22 | 튜링 기계 | Examples of Turing Machines | TM 설계 |
| 23 | 튜링 기계 | Extensions of Turing Machines | 다중 테이프·비결정 TM과의 동치 |
| 24 | 튜링 기계 | The Origin of Computer Science | Hilbert 형식주의, Gödel 불완전성, Church-Turing 명제 |
| 25 | 튜링 기계 | Undecidability | 정지 문제, 대각화, 환원 |
| 26 | 튜링 기계 | P, NP, and NP-Complete Problems | 다항 시간, 환원, NP-완전 |

<!-- 관리: 강의 0(Course Overview), 2(Basic Introduction of Scala), 27(Course Review)은 단원에서 뺐다. 강의 목록 출처는 COSE215 2026_1 강의 페이지(KU/_Sources/Lecture_DB/PLRG_KU/COSE215/2026_1/index.html). -->

### 강의 흐름

<figure>
<svg viewBox="0 0 800 326" role="img" aria-label="COSE215 강의 흐름: 수학 기초에서 유한 오토마타, 푸시다운 오토마타, 튜링 기계 순서로 기계의 기억 장치가 늘어나고, 각 부분이 이어지는 분야">
<defs><marker id="tc1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="14" width="768" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="400" y="34" text-anchor="middle" font-size="10.5" fill="var(--fg)">01 수학 기초 — 집합·관계·귀납법·증명·문자열과 언어</text>
<g fill="none" stroke="var(--sub)">
  <path d="M134 44 V54" marker-end="url(#tc1)"/><path d="M400 44 V54" marker-end="url(#tc1)"/><path d="M666 44 V54" marker-end="url(#tc1)"/>
  <path d="M252 160 H278" marker-end="url(#tc1)"/><path d="M518 160 H544" marker-end="url(#tc1)"/>
  <path d="M134 244 V254" marker-end="url(#tc1)"/><path d="M400 244 V254" marker-end="url(#tc1)"/><path d="M666 244 V254" marker-end="url(#tc1)"/>
</g>
<g>
  <rect x="16" y="58" width="236" height="186" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
  <rect x="282" y="58" width="236" height="186" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
  <rect x="548" y="58" width="236" height="186" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
</g>
<g text-anchor="middle">
  <text x="134" y="76" font-size="11" font-weight="700" fill="var(--fg)">1부 유한 오토마타</text>
  <text x="134" y="91" font-size="9" fill="var(--sub)">정규 언어 · 기억 = 상태뿐</text>
  <text x="400" y="76" font-size="11" font-weight="700" fill="var(--fg)">2부 푸시다운 오토마타</text>
  <text x="400" y="91" font-size="9" fill="var(--sub)">문맥 자유 언어 · 상태 + 스택</text>
  <text x="666" y="76" font-size="11" font-weight="700" fill="var(--fg)">3부 튜링 기계 · 계산 가능성</text>
  <text x="666" y="91" font-size="9" fill="var(--sub)">상태 + 무한 테이프</text>
</g>
<g text-anchor="middle" fill="var(--fg)">
  <rect x="28" y="100" width="212" height="40" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="134" y="116" font-size="10" font-weight="700">3–5</text><text x="134" y="131" font-size="9.5">DFA · NFA · ε-NFA</text>
  <rect x="28" y="148" width="212" height="40" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="134" y="164" font-size="10" font-weight="700">6–7</text><text x="134" y="179" font-size="9.5">정규식 ↔ 유한 오토마타</text>
  <rect x="28" y="196" width="212" height="40" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="134" y="212" font-size="10" font-weight="700">8–10</text><text x="134" y="227" font-size="9.5">닫힘 · 펌핑 보조정리 · 최소화</text>
  <rect x="294" y="100" width="212" height="40" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="400" y="116" font-size="10" font-weight="700">11–13</text><text x="400" y="131" font-size="9.5">CFG · 파스 트리 · 모호성</text>
  <rect x="294" y="148" width="212" height="40" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="400" y="164" font-size="10" font-weight="700">14–17</text><text x="400" y="179" font-size="9.5">PDA · CFG와 동치 · DPDA</text>
  <rect x="294" y="196" width="212" height="40" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="400" y="212" font-size="10" font-weight="700">18–20</text><text x="400" y="227" font-size="9.5">정규형 · 닫힘 · 펌핑 보조정리</text>
  <rect x="560" y="100" width="212" height="40" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="666" y="116" font-size="10" font-weight="700">21–23</text><text x="666" y="131" font-size="9.5">TM · 예시 · 확장</text>
  <rect x="560" y="148" width="212" height="40" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="666" y="164" font-size="10" font-weight="700">24–25</text><text x="666" y="179" font-size="9.5">계산의 기원 · 결정 불가능성</text>
  <rect x="560" y="196" width="212" height="40" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="666" y="212" font-size="10" font-weight="700">26</text><text x="666" y="227" font-size="9.5">P · NP · NP-완전</text>
</g>
<g text-anchor="middle" fill="var(--fg)">
  <rect x="16" y="258" width="236" height="54" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="134" y="279" font-size="9.5">디지털 회로 FSM · 컴파일러 렉서</text><text x="134" y="297" font-size="9.5">모델 체킹(Büchi 오토마타)</text>
  <rect x="282" y="258" width="236" height="54" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="400" y="279" font-size="9.5">컴파일러 파서</text><text x="400" y="297" font-size="9.5">LL·LR 파싱 = 결정적 PDA</text>
  <rect x="548" y="258" width="236" height="54" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="666" y="279" font-size="9.5">λ-계산 → 프로그래밍 언어</text><text x="666" y="297" font-size="9.5">정적 분석의 한계 · 알고리즘</text>
</g>
</svg>
<figcaption class="figcap">그림 — 기계에 기억 장치를 하나씩 더하는 순서로 강의가 진행된다(상태뿐 → 스택 → 무한 테이프). 맨 아래는 각 부분이 이어지는 분야</figcaption>
</figure>

### 언어 계층 — 촘스키 위계

<figure>
<svg viewBox="0 0 800 330" role="img" aria-label="촘스키 위계: 정규 언어가 문맥 자유 언어에, 문맥 자유가 문맥 의존에, 문맥 의존이 결정 가능 언어에, 결정 가능이 재귀적 열거 언어에 포함되고, 각 층을 인식하는 기계와 예">
<rect x="16" y="14" width="768" height="282" rx="10" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="34" y="46" width="732" height="236" rx="9" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="52" y="78" width="696" height="190" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="70" y="110" width="660" height="144" rx="7" fill="var(--mem)" fill-opacity="0.2" stroke="var(--mem)"/>
<rect x="88" y="142" width="624" height="98" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<g font-size="10" font-weight="700" fill="var(--fg)">
  <text x="28" y="34">재귀적 열거 언어 — 튜링 기계가 인식 (Type 0)</text>
  <text x="46" y="66">결정 가능 언어 — 항상 멈추는 튜링 기계가 판정</text>
  <text x="64" y="98">문맥 의존 언어 — 선형 유계 오토마타(LBA) (Type 1)</text>
  <text x="82" y="130">문맥 자유 언어 — 푸시다운 오토마타 · CFG (Type 2)</text>
  <text x="100" y="162">정규 언어 — DFA · NFA · 정규식 (Type 3)</text>
</g>
<g font-size="9.5" fill="var(--sub)" text-anchor="end">
  <text x="772" y="34">예: 정지 문제 HALT</text>
  <text x="754" y="66">예: 소수 판별</text>
  <text x="736" y="98">예: aⁿbⁿcⁿ</text>
  <text x="718" y="130">예: aⁿbⁿ, 괄호 짝 맞추기</text>
  <text x="700" y="162">예: a*b*, 1이 짝수 개인 문자열</text>
</g>
<g font-size="9.5" fill="var(--fg)">
  <text x="100" y="192">안쪽 층일수록 기계가 기억할 수 있는 것이 적다:</text>
  <text x="100" y="210">상태뿐 → 스택 하나 → 입력 길이만큼의 테이프 → 무한 테이프</text>
  <text x="100" y="228">바깥 층은 안쪽 층을 모두 포함한다(정규 ⊂ 문맥 자유 ⊂ 문맥 의존 ⊂ 결정 가능 ⊂ 재귀적 열거)</text>
</g>
<text x="16" y="318" font-size="9.5" fill="var(--sub)">정지 문제의 여집합은 가장 바깥 상자 밖에 있다 — 그 언어를 인식하는 튜링 기계도 없다</text>
</svg>
<figcaption class="figcap">그림 — 언어 계층과 각 층을 인식하는 기계. 강의는 정규(1부)·문맥 자유(2부)·튜링 기계(3부)를 다루고, 문맥 의존 층은 위치만 표시했다</figcaption>
</figure>

### 상태 전이 시스템 안에서의 위치

<figure>
<svg viewBox="0 0 800 256" role="img" aria-label="상태 전이 시스템이라는 공통 틀 아래 오토마타 이론, 디지털 회로, 프로그래밍 언어, 형식 검증, 동시성, 분산 시스템, 확률 모델, 제어 이론, 실시간 시스템, 하이브리드 시스템이 놓이는 지도">
<rect x="200" y="12" width="400" height="48" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="400" y="32" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">상태 전이 시스템</text>
<text x="400" y="50" text-anchor="middle" font-size="9.5" fill="var(--sub)">상태 S —사건·동작→ 다음 상태 S'</text>
<text x="400" y="80" text-anchor="middle" font-size="9.5" fill="var(--sub)">아래는 모두 같은 틀의 특수한 경우다</text>
<g text-anchor="middle">
  <rect x="16" y="92" width="144" height="70" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
  <text x="88" y="112" font-size="10" font-weight="700" fill="var(--fg)">오토마타 이론</text><text x="88" y="130" font-size="9" fill="var(--fg)">DFA · NFA · PDA · TM</text><text x="88" y="146" font-size="9" fill="var(--sub)">이 분야</text>
  <rect x="172" y="92" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="244" y="112" font-size="10" font-weight="700" fill="var(--fg)">디지털 회로</text><text x="244" y="130" font-size="9" fill="var(--fg)">FSM · FSMD</text><text x="244" y="146" font-size="9" fill="var(--sub)">클록마다 레지스터 갱신</text>
  <rect x="328" y="92" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="400" y="112" font-size="10" font-weight="700" fill="var(--fg)">프로그래밍 언어</text><text x="400" y="130" font-size="9" fill="var(--fg)">연산 의미론</text><text x="400" y="146" font-size="9" fill="var(--sub)">프로그램 실행 한 단계</text>
  <rect x="484" y="92" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="556" y="112" font-size="10" font-weight="700" fill="var(--fg)">형식 검증</text><text x="556" y="130" font-size="9" fill="var(--fg)">Kripke 구조 · 모델 체킹</text><text x="556" y="146" font-size="9" fill="var(--sub)">모든 경로에서 성질 확인</text>
  <rect x="640" y="92" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="712" y="112" font-size="10" font-weight="700" fill="var(--fg)">동시성</text><text x="712" y="130" font-size="9" fill="var(--fg)">Petri net · 프로세스 대수</text><text x="712" y="146" font-size="9" fill="var(--sub)">병렬 · 동기화 · 교착</text>
  <rect x="16" y="174" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="88" y="194" font-size="10" font-weight="700" fill="var(--fg)">분산 시스템</text><text x="88" y="212" font-size="9" fill="var(--fg)">I/O 오토마타 · 상태 복제</text><text x="88" y="228" font-size="9" fill="var(--sub)">메시지 · 합의 · 장애</text>
  <rect x="172" y="174" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="244" y="194" font-size="10" font-weight="700" fill="var(--fg)">확률 모델</text><text x="244" y="212" font-size="9" fill="var(--fg)">Markov 체인 · MDP</text><text x="244" y="228" font-size="9" fill="var(--sub)">확률로 다음 상태</text>
  <rect x="328" y="174" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="400" y="194" font-size="10" font-weight="700" fill="var(--fg)">제어 이론</text><text x="400" y="212" font-size="9" fill="var(--fg)">상태 공간 모델</text><text x="400" y="228" font-size="9" fill="var(--sub)">연속 시간 동역학</text>
  <rect x="484" y="174" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="556" y="194" font-size="10" font-weight="700" fill="var(--fg)">실시간 시스템</text><text x="556" y="212" font-size="9" fill="var(--fg)">timed automata</text><text x="556" y="228" font-size="9" fill="var(--sub)">시계 변수로 시간 제약</text>
  <rect x="640" y="174" width="144" height="70" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="712" y="194" font-size="10" font-weight="700" fill="var(--fg)">하이브리드 시스템</text><text x="712" y="212" font-size="9" fill="var(--fg)">hybrid automata</text><text x="712" y="228" font-size="9" fill="var(--sub)">이산 전이 + 연속 흐름</text>
</g>
</svg>
<figcaption class="figcap">그림 — 상태와 전이라는 같은 틀이 회로·언어·검증·동시성·확률·제어로 퍼져 있다. 오토마타 이론은 그중 입력 기호마다 상태를 옮기는 경우다</figcaption>
</figure>

### 이어지는 노트

단원 사이를 잇는 노트다.

- [[01_Automata_And_Programming_Languages]] — 오토마타 사다리(유한 오토마타 → 스택 → 튜링 기계)에서 프로그래밍 언어로 넘어가는 길
- [[02_Formal_Language_Two_Roles]] — "형식 언어"가 분석 대상(형식언어이론)과 기술 도구(형식명세언어) 두 뜻으로 쓰이는 문제
- [[03_Automata_To_Hardware_FSM]] — DFA가 Moore·Mealy 기계를 거쳐 하드웨어 FSM이 되는 과정

## 교재
- **John E. Hopcroft, Rajeev Motwani, Jeffrey D. Ullman, _Introduction to Automata Theory, Languages, and Computation_ (3rd ed, 2006)** — COSE215 교재. 형식언어·오토마타 고전 레퍼런스.
- **Michael Sipser, _Introduction to the Theory of Computation_ (3rd ed, 2012)** — 학부 표준 입문서. 오토마타·결정가능성·복잡도를 깔끔한 증명으로.
- **Charles Petzold, _The Annotated Turing_ (2008)** — Turing 1936 원논문을 한 줄씩 해설, Hilbert·Gödel·Church 맥락 포함. 24단원(계산의 기원) 보충.
- **Ernest Nagel & James R. Newman, _Gödel's Proof_ (1958)** — Gödel 불완전성 정리만 짧고 정확하게. 24단원 보충.
- **Sanjeev Arora, Boaz Barak, _Computational Complexity: A Modern Approach_ (1st ed, 2009)** — 대학원 복잡도 심화 표준(P/NP 너머). [무료 초안PDF]
- **Christos H. Papadimitriou, _Computational Complexity_ (1st ed, 1994)** — 복잡도 클래스 고전 레퍼런스.

## KU 과목

- **COSE215 계산이론** — 영강, 박지혁/오학주, Hopcroft·Motwani·Ullman 교재.
- **DATA202 계산복잡도기초** — 영강, COSE215 다음.
