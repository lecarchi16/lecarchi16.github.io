# 01. Theory of Computation — 공부방

> 체인 허브 [[Roadmap_Theory_Foundations_Claude]]. 강의 보며 `notes/`에 자기 말 정리, `exercises/`에 직접 풀이. 증명·환원은 백지에 다시 쓸 때까지.

## 개요

무엇이 계산 가능하고 무엇이 본질적으로 어려운가 — 오토마타→튜링기계→결정가능성→복잡도(P/NP). CS 전체의 뼈대: 여기서 소프트웨어(의미론·PL)와 하드웨어(자동자→회로)로 갈라진다.

## 단원 구조

| 번호 | 구분 | 단원 | 중심 대상 |
|---|---|---|---|
| 00 | 기원 | Origins | Hilbert 형식주의·불완전성·Church-Turing 명제 |
| 01 | 언어 계층 | Regular Languages | DFA/NFA·정규식·펌핑 보조정리 |
| 02 | 언어 계층 | Context-Free Languages | CFG·PDA·CFL 펌핑 보조정리 |
| 03 | 언어 계층 | Context-Sensitive Languages | LBA |
| 04 | 계산 가능성 | Turing Machines | 변형 등가·람다 계산과 동치 |
| 05 | 계산 가능성 | Decidability | 정지 문제·대각화·환원 |
| 06 | 복잡도 | Complexity | 시간 계층·P vs NP·NP-완전·PSPACE |

### 학습 순서

색: 초록=커버 · 노랑=부분 · 빨강=공백 · 회색=보류.
<!-- 색 근거: KU/Coursework/2026_Fall/_특강_계산이론/공백_분석.md -->

```mermaid
graph TD
	ORIGIN["0단계 기원 (보충)<br/>Hilbert 형식주의·Entscheidungsproblem<br/>Gödel 불완전성(1931)·Church-Turing 명제(1936)"]
	REG["정규언어 Type3<br/>DFA/NFA·정규식·펌핑보조정리"]
	CS1["문맥의존 Type1<br/>LBA"]
	CF["문맥자유 Type2<br/>CFG·PDA·CFL 펌핑보조정리"]
	TM["튜링기계 Type0<br/>변형 등가·람다계산과 동치"]
	DECIDE["결정가능성<br/>정지문제·대각화·환원"]
	CPLX["복잡도<br/>시간계층·P vs NP·NP-완전(Cook-Levin)·PSPACE"]

	ORIGIN --> REG --> CF --> TM --> DECIDE --> CPLX
	CF --> CS1

	REG --> HW["Computer_Architecture<br/>유한상태기계→회로"]
	REG --> COMPILER["Compilers<br/>Lexer·Parser"]
	CF --> COMPILER
	TM --> PL["Programming_Languages<br/>λ-calculus→의미론·타입시스템"]
	REG --> VERIF["형식검증<br/>Büchi automata·Model Checking"]
	CPLX --> ALGO["Algorithms<br/>NP-완전·환원"]

	classDef covered fill:#d4edda,stroke:#28a745,color:#14532d
	classDef gap fill:#f8d7da,stroke:#dc3545,color:#7f1d1d
	class ORIGIN,REG,CF,TM,DECIDE,CPLX covered
	class CS1 gap
```

### 상태 전이 시스템 안에서의 위치

```mermaid
graph TD
	STS["상태 전이 시스템<br/>S --Event/Action--&gt; S'"]
	STS --> AT["오토마타 이론<br/>DFA·NFA·PDA·TM<br/>= 이 공부방"]
	STS --> DC["디지털 회로<br/>FSM·FSMD<br/>클록·레지스터·제어신호"]
	STS --> PL2["프로그래밍 언어론<br/>Operational Semantics<br/>프로그램 실행 규칙"]
	STS --> FV["형식 검증<br/>Kripke Structure·Model Checking<br/>시스템 성질 검증"]
	STS --> CT["동시성 이론<br/>Petri Net·Process Calculus<br/>병렬·동기화·교착상태"]
	STS --> DS["분산 시스템<br/>I/O Automata·State Machine Replication<br/>통신·합의·장애"]
	STS --> PM["확률 모델<br/>Markov Chain·MDP<br/>확률적 상태 전이"]
	STS --> CO["제어 이론<br/>State-Space Model<br/>연속시간 동적 시스템"]
	STS --> RT["실시간 시스템<br/>Timed Automata<br/>시간 제약"]
	STS --> HY["하이브리드 시스템<br/>Hybrid Automata<br/>이산+연속"]

	classDef covered fill:#d4edda,stroke:#28a745,color:#14532d
	classDef partial fill:#fff3cd,stroke:#ffc107,color:#7c5e10
	classDef gap fill:#f8d7da,stroke:#dc3545,color:#7f1d1d
	classDef deferred fill:#e2e3e5,stroke:#6c757d,color:#343a40
	class AT,PL2 covered
	class FV partial
	class DC gap
	class CT,DS,PM,CO,RT,HY deferred
```

## 교재
- **Michael Sipser, _Introduction to the Theory of Computation_ (3rd ed, 2012)** — 학부 표준 입문서. 오토마타·결정가능성·복잡도를 깔끔한 증명으로.
- **John E. Hopcroft, Rajeev Motwani, Jeffrey D. Ullman, _Introduction to Automata Theory, Languages, and Computation_ (3rd ed, 2006)** — 형식언어·오토마타 고전 레퍼런스. 둘 다 표준 정전, 같이 참조.
- **Charles Petzold, _The Annotated Turing_ (2008)** — 0단계(자기공부용 보충) 1차 자료. Turing 1936 원논문을 한 줄씩 해설, Hilbert·Gödel·Church 맥락 포함. 위 두 교재 다 이 부분은 안 다룸.
- **Ernest Nagel & James R. Newman, _Gödel's Proof_ (1958)** — Gödel 불완전성 정리만 짧고 정확하게. 0단계 2번 보충용.
- **Sanjeev Arora, Boaz Barak, _Computational Complexity: A Modern Approach_ (1st ed, 2009)** — 대학원 복잡도 심화 표준(P/NP 너머). [무료 초안PDF]
- **Christos H. Papadimitriou, _Computational Complexity_ (1st ed, 1994)** — 복잡도 클래스 고전 레퍼런스.

## KU 과목

- **COSE215 계산이론** — 영강, 박지혁/오학주, Hopcroft·Ullman 교재.
- **DATA202 계산복잡도기초** — 영강, COSE215 다음.
