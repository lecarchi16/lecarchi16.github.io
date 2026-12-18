---
title: 검증과 테스팅 MOC
type: moc
updated: 2026-11-21
status: draft
source:
- CS/CS_Core/Languages/_Books/Formal_Methods_Logic/
---
# 검증과 테스팅 MOC

## 개요

소프트웨어의 명세·정확성·테스트 적합성을 다루는 이론 분야다. 정의·정리·증명·판정 알고리즘을 중심으로 공부한다.

검증의 기본과 심화는 소프트웨어 검증만 다룬다. 하드웨어 검증은 이 분야에서 분리해 Computer Architecture 쪽에 둔다.<!-- 지금 자료: Computer_Architecture/_Guides/08_HW_Verification.md -->

이 분야의 토대는 프로그래밍 언어 의미론·논리다. 형식 의미론·프로그램 분석·연역적 검증은 [Programming Languages](/cs/domain/Languages/Programming_Languages)와 직결되고, 모델 체킹은 논리·자동자 이론과 연결된다. 소프트웨어 테스팅(입력 선정·적합성 판정)도 같은 공통 기초(논리·의미론) 위에 서는 독립 이론이라 이 분야에 함께 둔다. 실무 테스팅 실습(코드 작성·커버리지 도구 사용)만 [Software Engineering](/cs/domain/Software_Engineering/Software_Engineering)에 둔다.

- 선수 과목: 이산수학, 프로그래밍언어, 계산이론, 알고리즘

## 단원 구조

| 번호 | 구분 | 단원 | 중심 대상 |
|---|---|---|---|
| 00 | Foundations | Common Foundations | 논리·프로그램 의미·명세 |
| 01 | Testing | Testing Theory | 입력 선정과 판정 관계 |
| 02 | Testing | Test Adequacy | 커버리지와 결함 모델 |
| 03 | Static Analysis | Program Analysis | 실행 의미의 근사 |
| 04 | Reasoning and Proof | Automated Reasoning | 논리식의 판정 절차 |
| 05 | Reasoning and Proof | Model Checking | 전이 시스템과 시간논리 |
| 06 | Reasoning and Proof | Deductive Verification | 정확성의 증명 규칙 |
| 07 | Specification and Concurrency | Formal Specification and Refinement | 모델과 구현의 관계 |
| 08 | Specification and Concurrency | Concurrency Verification | 병행 행동과 동등성 |

### 00 Common Foundations

- **00.1 수학적 기반:** 집합·관계·귀납법·재귀적 정의.
- **00.2 논리:** 명제·술어논리, 구문과 의미론, 충족가능성·타당성.
- **00.3 프로그램 의미론:** 상태·전이, 운영·표시·공리적 의미론.
- **00.4 명세와 정확성:** 사전·사후조건, 불변식, 부분·전체 정확성.
- **00.5 이론적 한계:** 건전성·완전성·결정가능성·복잡도.

**주교재:** Huth–Ryan 1·2·4장, Concrete Semantics Part II.

**관련:** 운영·표시 의미론과 type soundness를 언어 쪽에서 쓰는 내용은 [Programming Languages](/cs/domain/Languages/Programming_Languages)에 있고, 그쪽에서도 이 단원으로 링크한다.

### 01 Testing Theory

- **01.1 테스트의 형식적 구성:** 입력 영역·프로그램·관측 결과·판정 기준.
- **01.2 입력 영역 모델:** 동등 분할·경계·제약.
- **01.3 조합 기준:** 특성의 조합과 조합 범위.
- **01.4 모델 기반 선정:** 상태와 전이·순서·자료 흐름.
- **01.5 Oracle 이론:** 직접 판정·부분 판정·중복 계산·일관성.
- **01.6 관계 기반 판정:** 속성·차등·metamorphic relation.
- **01.7 무작위 선정과 퍼징:** 무작위 입력·피드백 기반 변이(greybox).
- **01.8 탐색 기반 선정:** 적합도 함수와 탐색으로 입력을 만든다.

### 02 Test Adequacy

- **02.1 적합성 기준:** coverage criterion·충족 요구·infeasibility·subsumption.
- **02.2 구조 커버리지:** 구문·분기·그래프·경로 기준.
- **02.3 자료 흐름 커버리지:** 정의·사용 관계와 경로 선정.
- **02.4 논리 커버리지:** predicate·clause·active clause·MC/DC.
- **02.5 문법·결함 기반 기준:** 문법 기반 검사·mutation testing.
- **02.6 동등성과 탐지력:** 동등 mutant·기준의 비교·판정 기준의 역할.

### 03 Program Analysis

- **03.1 분석의 의미론:** 구체 실행·분석 정보·건전성·정밀도.
- **03.2 순서와 고정점:** 격자·단조 함수·고정점 계산.
- **03.3 자료 흐름 분석:** 흐름 방정식·분석 틀·함수 간 분석.
- **03.4 제약 기반 분석:** 제약의 생성과 해결·제어 흐름 분석·포인터 분석.
- **03.5 추상해석:** 추상 도메인(부호·구간·관계형)·갈루아 연결·근사·widening/narrowing.
- **03.6 타입과 효과:** 타입·효과 체계에 의한 분석.
- **03.7 기호 실행:** 기호 상태·경로 조건·제약과 경로 폭발·concolic 실행.

**주교재:** Nielson–Nielson–Hankin, Static Program Analysis.

**관련:** 컴파일러 강의의 의미 분석(부호·구간·옥타곤 추상해석)과 데이터플로우 활용은 [Compilers](/cs/domain/Languages/Compilers)에, 정적 분석으로서의 타입은 [Programming Languages](/cs/domain/Languages/Programming_Languages)에 있고, 두 분야에서도 이 단원으로 링크한다.

### 04 Automated Reasoning

- **04.1 명제논리 판정:** CNF·SAT·DPLL·CDCL.
- **04.2 SMT의 구성:** 이론과 명제 탐색·DPLL(T).
- **04.3 이론별 판정:** 등식·산술·비트벡터·배열.
- **04.4 판정 절차의 결합:** 서로 다른 이론의 연결.
- **04.5 양화사와 귀납:** 양화된 논리식·불변식 생성.
- **04.6 판정과 증명:** 알고리즘의 정확성·종료·적용 가능한 범위.

**주교재:** Bradley–Manna, Decision Procedures.

### 05 Model Checking

- **05.1 시스템 모델:** 전이 시스템·경로·trace·병행 합성.
- **05.2 성질의 종류:** 불변식·안전성·활성·공정성.
- **05.3 시간논리:** LTL·CTL·CTL*의 구문·의미론·표현력.
- **05.4 자동자 기반 검사:** 유한·무한 단어·Büchi 자동자.
- **05.5 기호적 검사:** BDD·SAT 기반 bounded checking.
- **05.6 축소와 추상화:** 행동 동등성·추상화·부분 순서 축소.
- **05.7 확장 모델:** 시간 자동자·확률 시스템.
- **05.8 모델링 도구와 실습:** Promela 모델·SPIN 실행·반례 trail 읽기.

**주교재:** Huth–Ryan 3·6장 → Baier–Katoen 2–10장.

### 06 Deductive Verification

- **06.1 Hoare 논리:** 단언·triple·증명 규칙.
- **06.2 부분 정확성:** 프로그램이 종료한 경우의 성질.
- **06.3 전체 정확성:** 부분 정확성과 종료의 연결.
- **06.4 반복과 불변식:** 초기 성립·보존·사후조건.
- **06.5 최약 전제:** weakest precondition·verification condition.
- **06.6 확장 프로그램:** 재귀·매개변수·객체지향 프로그램의 증명.
- **06.7 증명 체계:** 증명 규칙의 건전성과 명세·의미론의 관계.
- **06.8 계약과 모듈러 검증:** 사전조건은 호출자의 의무, 사후조건은 피호출자의 약속. 호출 단위로 증명한다.
- **06.9 자동 연역 검증 도구:** 중간 언어와 솔버(Viper·Nagini, Silicon·Carbon), 증명 실패 읽기.
- **06.10 모델 체킹과의 비교:** 반례 trace 대 증명 실패, 약한 명세는 나쁜 코드도 통과시킨다.

**주교재:** Huth–Ryan 4장 → Apt–de Boer–Olderog.

### 07 Formal Specification and Refinement

- **07.1 관계적 명세:** 집합·관계·제약으로 구조를 기술한다.
- **07.2 행동 명세:** 상태·행동·시간적 성질.
- **07.3 정제:** 추상 명세와 구체 시스템의 연결.
- **07.4 대응 관계:** simulation·행동 포함·의미 보존.
- **07.5 명세 체계의 비교:** TLA+·관계 논리·프로그램 논리.

**주교재:** Specifying Systems, Software Abstractions.

**관련:** 컴파일러 정확성(의미 보존 증명)은 [Compilers](/cs/domain/Languages/Compilers)에, semantic equivalence 증명은 [Programming Languages](/cs/domain/Languages/Programming_Languages)에 있고, 그쪽에서도 이 단원으로 링크한다.

### 08 Concurrency Verification

- **08.1 병행 의미론:** interleaving·공유 상태·통신.
- **08.2 병행 증명:** 간섭·동기화·합성적 추론.
- **08.3 진행 성질:** 교착·기아·공정성.
- **08.4 행동 동등성:** trace equivalence·bisimulation.
- **08.5 프로세스 계산:** 통신·이동성과 π-calculus.

**주교재:** Apt 교재의 병행·분산 단원, Baier–Katoen, Milner.

## 교재

- **Michael Huth · Mark Ryan, _Logic in Computer Science: Modelling and Reasoning about Systems_ (2판, 2004)** — 논리 → 시간논리 → 모델 체킹 → Alloy. 00·05 입구.
- **Christel Baier · Joost-Pieter Katoen, _Principles of Model Checking_ (2008)** — 모델 체킹 본체. 시간논리·bisimulation이 안에 있다.
- **Tobias Nipkow · Gerwin Klein, _Concrete Semantics_ (2014)** 또는 **Pierce 외, _Software Foundations_** — 프로그램 의미론과 연역적 검증.
- **Aaron R. Bradley · Zohar Manna, _The Calculus of Computation_ (2007)** — SAT/SMT 판정 엔진. 모델 체킹과 정리 증명이 같이 쓴다.
- **Leslie Lamport, _Specifying Systems_ (2003)** 또는 **Daniel Jackson, _Software Abstractions_** — 형식 명세(TLA+·Alloy).
- **Robin Milner, _Communicating and Mobile Systems: the π-calculus_ (1999)** — 동시성.
- **Møller–Schwartzbach, _Static Program Analysis_**, Nielson 교재 — 프로그램 분석(03). **Apt–de Boer–Olderog** — 연역적 검증 심화(06).

| 경로 | 공통 입문 다음에 읽을 자료 | 심화 방향 |
|---|---|---|
| 공통 | Huth–Ryan 1·2장; 의미론 기초 | 건전성·완전성·결정가능성 |
| 연역적 검증 | Huth–Ryan 4장 → Apt 교재 | 재귀·병행·분산 프로그램의 증명 |
| 모델 체킹 | Huth–Ryan 3장 → Baier–Katoen 2–6장 | 추상화·동등성·시간·확률 |
| 프로그램 분석 | Concrete Semantics의 의미론 → Nielson 교재 | 분석 접근의 비교와 건전성 |
| 자동 추론 | Bradley–Manna Foundations | Algorithmic Reasoning; Decision Procedures |
| 통계적 평가 | 확률·통계 → ISL 2·5·13장 | ESL; 일반화·측정·실험설계 |

테스팅과 형식기법은 공통 개념을 공유하지만 같은 교재 한 권으로 모든 분야를 대체하지는 않는다. 먼저 공통 기반을 잡은 뒤 관심 분야의 주교재를 정해서 읽는다.

<!-- **로컬 보유:** `CS_Core/Languages/_Books/Formal_Methods_Logic/`에 Huth–Ryan, Baier–Katoen, Bradley–Manna, Lamport, Nipkow–Klein, Møller–Schwartzbach, Apt–de Boer–Olderog가 있고, Software Foundations 공개 본문은 `_Books/SoftwareFoundations/`에 있다. Nielson 교재, Decision Procedures는 로컬 본문이 없다. ISL은 저자가 무료 PDF를 제공한다. -->

이 분야 밖인 장: Huth–Ryan 5장(Modal logics and agents). Concrete Semantics의 컴파일러 정확성 장은 Compilers 분야 몫이다.

## KU 과목

COSE419 소프트웨어검증 강의 두 가지를 위 00–08 단원에 대응시켰다.<!-- 강의가 늘면 열을 추가한다. -->

- **COSE419 소프트웨어검증 — 안가빈** — 2026-1R, 영강, 이수 완료. 슬라이드 Lecture 1–23, 강의 변환본 Lec13–23, 과제.<!-- KU/Coursework/2026_Spring/COSE419_소프트웨어검증/ (03_Resources/LectureSlides, 01_Lectures) -->
- **COSE419 소프트웨어검증 — 오학주** — 2024-1R, 공개 자료. 슬라이드 lec0–14, 과제 hw1–5.<!-- KU/_Sources/Lecture_DB/PRL_KU/COSE419/2024/ -->

| 번호 | COSE419 안가빈 | COSE419 오학주 |
|---|---|---|
| 00 Common Foundations | — | Lec4 명제논리, Lec6 1차 논리, Lec8 프로그램 명세 |
| 01 Testing Theory | Lec3 입문, Lec4–5 테스트 설계·블랙박스, Lec6 무작위, Lec7 property-based, Lec11–12 탐색 기반 | Lec2 greybox fuzzing |
| 02 Test Adequacy | Lec4 적합성, Lec9–10 화이트박스(구조·그래프 커버리지) | — |
| 03 Program Analysis | — | Lec3 concolic, Lec11 정적 분석 개요, Lec12 interval, Lec13 relational, Lec14 pointer |
| 04 Automated Reasoning | — | Lec5 SMT solver 활용, Lec7 1차 이론 |
| 05 Model Checking | Lec13–22: 전이 시스템·병행·선형 시간 성질·안전/활성·LTL·SPIN·오토마타 기반 LTL | — |
| 06 Deductive Verification | Lec23 연역 검증(기말 범위) | Lec9 부분 정확성, Lec10 전체 정확성 |
| 07 Formal Specification and Refinement | 강의 없음 | 강의 없음 |
| 08 Concurrency Verification | Lec16 병행·통신(일부) | 강의 없음 |

COSE419 안가빈 Lec1–2(과목 소개·검증이 왜 필요한가)는 단원이 아니라 소개다. COSE212·COSE312에서 쓰는 검증은 각 분야에 두고 여기서는 링크만 건다: [Programming Languages](/cs/domain/Languages/Programming_Languages), [Compilers](/cs/domain/Languages/Compilers).
