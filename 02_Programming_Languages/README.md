# 00. Programming Languages (프로그래밍언어) — 공부방

> 체인 척추 [[Roadmap_Languages_Claude]]. 외부강의 보며 `notes/`에 자기 말 정리, `exercises/`에 풀이. 의미규칙은 종이에 도출규칙을 직접 적을 때까지.

## 개요

프로그램이 "무엇을 뜻하는가"와 "왜 안전한가"를 수학으로 규정 — 의미론·타입시스템·람다계산·Hoare논리. 컴파일러와 검증이 모두 이 의미론에 기댄다.

컴파일(PLP 1.4–1.6, 2.2–2.3, 5, 15–17, SICP 5.1–5.2·5.5)은 [Compilers](/cs/domain/Languages/Compilers), 표시·공리적 의미론과 증명·정적 분석은 [Verification](/cs/domain/Languages/Verification), 정규 언어·문법·오토마타 이론(PLP 2.1, 2.4)은 Theory_of_Computation에서 다룬다.

## 단원 구조

단원 순서는 책이나 수업 순서가 아니라 언어가 정하는 것이다. 정의 → 기능 → 타입 → 추상화·패러다임 → 프로그램 추론 순으로, 뒤 단원이 앞 단원 위에 선다.

<!-- 관리 규칙
CS Atlas 프로그래밍 언어 분야의 단원 목록이다. 단원 1개가 `notes/` 노트 1개다. 노트를 만든 뒤에는 번호를 추가만 하고 이미 쓴 번호는 바꾸지 않는다.

- **노트 파일명:** `notes/NN_Name.md`. 두 자리 번호와 밑줄이다(예: `notes/01_Syntax_and_Syntactic_Sugar.md`). 단원이 둘로 갈리면 `NN-M_Name.md`로 쓴다. 하이픈이고, 사이드바에서 부모 번호 밑에 묶인다.
- **절 번호:** 노트 안의 절 번호는 점이다(`01.4`). 점은 파일 이름에 쓰지 않는다. 노트의 `##` 절은 아래 소절의 `NN.M` 항목과 번호·제목·순서가 같다.
- **기준:** 책이나 수업 순서가 아니라 언어가 정하는 것이다. 정의 → 기능 → 타입 → 추상화·패러다임 → 프로그램 추론 순으로, 뒤 단원이 앞 단원 위에 선다.
- **수업:** COSE212 Lec00–27은 00–12단원이 전부 덮는다. Lec27 복습은 전 단원에 걸친다. 13단원부터는 수업 밖이다. 수업 정리는 KU 정리본(과목 `_단원구성.md`)에 있으니 링크로 잇고 복사하지 않는다. 수업 밖 내용은 노트에 직접 쓴다.
- **대조한 자료:** Hong & Ryu, TAPL, Advanced Topics in TAPL(ATTAPL), PLP 5판(Scott & Aldrich 2025), PLAI 3판, EOPL, SICP, Milner, Cornell CS4110. 장 번호는 PDF 북마크·목차 페이지·슬라이드 제목으로 확인했다. TAPL 4·7·10·17·25장은 구현 장이라 해당 이론 단원에 함께 건다.
- **다른 분야로 가는 것:** 컴파일(PLP 1.4–1.6, 2.2–2.3, 5, 15–17, SICP 5.1–5.2·5.5)은 [Compilers](/cs/domain/Languages/Compilers), 표시·공리적 의미론과 증명·정적 분석은 [Verification](/cs/domain/Languages/Verification), 정규 언어·문법·오토마타 이론(PLP 2.1, 2.4)은 Theory_of_Computation이 home이다.
-->

<!-- Harper PFPL, Winskel은 로컬에 없어 장 대조 전 -->

| 번호 | 구분 | 단원 | 중심 대상 |
|---|---|---|---|
| 00 | 준비 | Scala Basics | 구현 언어 |
| 01 | 정의 | Syntax and Syntactic Sugar | 프로그램의 모양 |
| 02 | 정의 | Semantics | 프로그램의 뜻 |
| 03 | 언어 기능 | Names and Binding | 이름과 값의 연결 |
| 04 | 언어 기능 | Functions and Lambda Calculus | 함수와 계산 |
| 05 | 언어 기능 | State and Memory | 바뀌는 값 |
| 06 | 언어 기능 | Memory Management | 메모리 수명 |
| 07 | 언어 기능 | Evaluation Strategies | 평가 시점 |
| 08 | 언어 기능 | Control and Continuations | 제어 흐름 |
| 09 | 타입 | Type Systems | 타입 검사와 안전성 |
| 10 | 타입 | Composite Types | 자료의 모양을 나타내는 타입 |
| 11 | 타입 | Polymorphism and Subtyping | 하나의 코드를 여러 타입에 |
| 12 | 타입 | Type Inference | 타입 표기 복원 |
| 13 | 타입 | Advanced Type Systems | 존재·고차·점진 타입 |
| 14 | 타입 | Substructural and Resource Types | 값의 사용 횟수 |
| 15 | 타입 | Dependent Types | 값에 의존하는 타입 |
| 16 | 타입 | Effects and Regions | 부수 효과와 메모리 영역 |
| 17 | 추상화와 패러다임 | Modules and Data Abstraction | 구현 숨기기 |
| 18 | 추상화와 패러다임 | Object Orientation | 객체와 클래스 |
| 19 | 추상화와 패러다임 | Language Paradigms | 언어 계열 지도 |
| 20 | 추상화와 패러다임 | Concurrency | 동시에 도는 계산 |
| 21 | 프로그램 추론 | Program Equivalence and Logical Relations | 프로그램이 같다는 증명 |
| 22 | 프로그램 추론 | Typed Low Level Languages and PCC | 저수준 코드의 안전 보장 |

### 00 Scala Basics

- **00.1 언어 기본:** 변수·함수·조건문·리스트·튜플·맵.
- **00.2 불변성과 재귀:** immutability·재귀·꼬리 호출 최적화.
- **00.3 일급 함수:** 익명 함수·클로저·함수와 리스트.
- **00.4 대수적 자료형과 패턴 매칭:** ADT·패턴 종류·Option.
- **00.5 클래스와 빌드:** class·object·인터프리터·컴파일러·sbt.

**수업:** Lec00–01. **주교재:** Hong & Ryu Scala 장.

### 01 Syntax and Syntactic Sugar

- **01.1 구체 구문:** 문자열의 모양. EBNF·정규식·문맥 무관 문법.
- **01.2 추상 구문:** 식의 트리 구조와 ADT.
- **01.3 파싱:** 구체 구문에서 추상 구문으로.
- **01.4 구문 트리의 구성:** AST·attribute grammar.
- **01.5 Syntactic sugar:** 표면 구문과 핵심 구문·desugaring.
- **01.6 매크로:** 구문 확장.

**수업:** Lec02, Lec08의 syntactic sugar 절. **주교재:** Hong & Ryu Syntax and Semantics, Syntactic Sugar; TAPL 3.2. **보조:** PLP 2.1, 3.7, 4.1–4.2, 4.6; PLAI Parsing, Syntactic Sugar; EOPL 1.

**관련:** 스캐닝·파싱 구현은 [Compilers](/cs/domain/Languages/Compilers)에, 정규 언어·문법 이론은 Theory_of_Computation에 있다.

### 02 Semantics

- **02.1 의미를 정하는 방법:** 작동·표시·공리적 의미론의 구분.
- **02.2 도출 규칙:** 전제와 결론·도출 트리·귀납.
- **02.3 Big-step 의미론:** 식이 한 번에 값이 된다.
- **02.4 Small-step 의미론:** 한 단계씩 줄어든다. 반사 추이 폐포·의미 동등성.
- **02.5 Evaluation context:** 평가 문맥과 정의적 번역.
- **02.6 인터프리터로 본 의미:** 규칙과 인터프리터의 대응·메타순환 평가기.

**수업:** Lec02–03, Lec15. **주교재:** Hong & Ryu Semantics, Small-Step Operational Semantics; TAPL 2.4, 3.3–3.5, 4. **보조:** PLP 4.3; SICP 4.1; CS4110 2–6, 18.

**관련:** 표시·공리적 의미론과 Hoare logic(CS4110 7–12)은 [Verification 00 Common Foundations](/cs/domain/Languages/Verification/00_Common_Foundations)(00.3)과 [06 Deductive Verification](/cs/domain/Languages/Verification/06_Deductive_Verification)에 있고, 그쪽에서도 이 단원으로 링크한다.

### 03 Names and Binding

- **03.1 식별자와 바인딩:** 바인딩된 식별자·자유 식별자.
- **03.2 섀도잉:** 안쪽 바인딩이 바깥 이름을 가린다.
- **03.3 스코프:** 정적 스코프와 동적 스코프.
- **03.4 환경:** 이름을 값에 묶는 표와 환경 기반 평가.
- **03.5 이름 없는 표현:** de Bruijn index.
- **03.6 바인딩 시점:** 이름이 언제 의미를 얻는가.

**수업:** Lec04–05, Lec06의 scope 절. **주교재:** Hong & Ryu Identifiers, Scope, Nameless Representation; TAPL 6, 11.5. **보조:** PLP 3.1, 3.3–3.6; PLAI Evaluating Local Binding; EOPL 2, 3; SICP 1.1.2, 3.2; CS4110 17.

### 04 Functions and Lambda Calculus

- **04.1 1차 함수:** 이름 붙은 정의와 함수 환경.
- **04.2 일급 함수와 클로저:** 함수가 값이 된다. 정의 시점의 환경과 묶은 클로저.
- **04.3 람다 계산:** 구문·치환·평가.
- **04.4 Church 인코딩:** 수와 불리언을 함수로 표현한다.
- **04.5 재귀:** 재귀 함수·새 구문 없는 재귀·고정점.
- **04.6 고차 함수:** 함수를 받고 돌려주는 함수.

**수업:** Lec06–09. **주교재:** Hong & Ryu First-Order Functions, First-Class Functions, Recursion; TAPL 5, 7, 11.11. **보조:** PLP 6.6, 11.6–11.7; PLAI Evaluating Functions; EOPL 3; SICP 1; CS4110 13–16.

### 05 State and Memory

- **05.1 가변 박스:** 생성·읽기·쓰기. 메모리와 주소.
- **05.2 가변 변수:** 대입과 변수의 주소.
- **05.3 호출 방식:** call-by-value와 call-by-reference.
- **05.4 별칭:** 여러 이름이 같은 칸을 가리킨다.
- **05.5 참조와 store typing:** 참조의 타입과 안전성.
- **05.6 평가 순서:** 메모리를 전달하는 의미 규칙·Seq.

**수업:** Lec10–11. **주교재:** Hong & Ryu Boxes, Mutable Variables, Call-by-Reference; TAPL 13. **보조:** PLP 7.5, 8.5, 9.3; EOPL 4; SICP 3.1, 3.3; CS4110 5–6.

### 06 Memory Management

- **06.1 Stack과 힙:** 프레임·도달 불가능한 셀.
- **06.2 수동 관리:** 직접 할당하고 해제한다.
- **06.3 Reference counting:** 장단점.
- **06.4 Mark-and-sweep:** 도달 가능한 셀을 표시한다.
- **06.5 Copying GC:** 두 공간을 오가며 복사한다.
- **06.6 꼬리 호출 최적화:** 마지막 호출이 스택을 늘리지 않는다.
- **06.7 객체 수명과 호출:** 저장소 관리·스택 레이아웃·호출 규약.

**수업:** Lec12. **주교재:** Hong & Ryu Garbage Collection. **보조:** PLP 3.2, 9.1–9.2, 15.4, 16; SICP 5.3.

**관련:** 주소 공간과 런타임·VM은 [Compilers](/cs/domain/Languages/Compilers)에 있다.

### 07 Evaluation Strategies

- **07.1 Eager와 lazy:** 인자를 언제 평가하는가.
- **07.2 Call-by-name:** 쓸 때마다 다시 계산한다.
- **07.3 Call-by-need:** 첫 계산 결과를 저장한다.
- **07.4 상태가 있을 때:** 두 방식이 갈리는 경우.
- **07.5 식의 평가 순서:** 선택·반복·순차 구문.
- **07.6 스트림:** 지연 계산으로 만든 무한 열.

**수업:** Lec13. **주교재:** Hong & Ryu Lazy Evaluation, Call-by-Need. **보조:** PLP 6.1–6.5, 11.5; PLAI Laziness; SICP 3.5, 4.2.

### 08 Control and Continuations

- **08.1 지속:** 나머지 계산을 값으로 나타낸다.
- **08.2 CPS:** 모든 호출이 꼬리 호출이 된다.
- **08.3 일급 지속:** 지속을 값으로 잡아 부른다. return·break·continue.
- **08.4 1차 표현:** 지속을 자료구조로 나타낸다.
- **08.5 예외:** raise와 handler.
- **08.6 제너레이터·코루틴:** 제어를 넘겼다 되찾는 구조.
- **08.7 이벤트와 비동기:** 이벤트·asynchronous 프로그래밍.
- **08.8 지속을 이용한 컴파일:** 저수준 IR로의 변환.

**수업:** Lec14–17. **주교재:** Hong & Ryu Continuations; TAPL 14. **보조:** PLP 9.4–9.7; PLAI Generators, Control on the Web; EOPL 5, 6; SICP 5.4; CS4110 19.

**관련:** 컴파일 구현은 [Compilers](/cs/domain/Languages/Compilers)에 있다.

### 09 Type Systems

- **09.1 실행 시간 오류:** 오류의 종류와 탐지. dynamic·static analysis.
- **09.2 Soundness와 completeness:** 분석이 놓치는 것과 잘못 막는 것.
- **09.3 타입 검사:** 타입 환경·typing 규칙·type checker.
- **09.4 타입 있는 언어:** TFAE와 재귀 함수의 타입.
- **09.5 타입 안전성:** 진행과 보존.
- **09.6 정규화:** 타입이 있으면 계산이 끝난다.
- **09.7 기본 확장:** base type·unit·sequencing·ascription.

**수업:** Lec18–20. **주교재:** Hong & Ryu Type Systems, Typing Recursive Functions; TAPL 1, 8, 9, 10, 11.1–11.4, 12. **보조:** PLP 4.4–4.5, 7.1–7.2; PLAI Introduction to Types, Safety and Soundness; EOPL 7; CS4110 20–22.

**관련:** 건전성·완전성의 한계는 [Verification 00 Common Foundations](/cs/domain/Languages/Verification/00_Common_Foundations)(00.5)에, 타입과 효과에 의한 분석은 [03 Program Analysis](/cs/domain/Languages/Verification/03_Program_Analysis)(03.6)에 있다.

### 10 Composite Types

- **10.1 곱 타입:** 쌍·튜플·레코드.
- **10.2 합 타입:** variant.
- **10.3 대수적 자료형:** 생성자와 재귀 자료형.
- **10.4 패턴 매칭:** 의미 규칙·typing 규칙·빠짐없는 매칭.
- **10.5 리스트와 배열:** 배열·문자열·집합·리스트.
- **10.6 재귀 타입:** iso·equi 재귀 타입·귀납과 공귀납.

**수업:** Lec21–22. **주교재:** Hong & Ryu Algebraic Data Types; TAPL 11.6–11.10, 11.12, 20, 21. **보조:** PLP 8.1–8.4, 8.6; PLAI Algebraic Datatypes; SICP 2.2, 2.3; CS4110 23, 26.

### 11 Polymorphism and Subtyping

- **11.1 매개변수 다형성:** 타입 추상화와 적용·System F.
- **11.2 서브타입 다형성:** 포함 규칙·치환 가능성.
- **11.3 레코드와 함수의 서브타입:** 너비·깊이·반공변·공변.
- **11.4 Top과 bottom 타입.**
- **11.5 한정 정량화:** 타입 변수에 상한을 건다.
- **11.6 서브타이핑 메타이론:** 알고리즘적 서브타이핑·join·meet.
- **11.7 Generic:** generic 서브루틴과 클래스.
- **11.8 명목과 구조:** nominal·structural 서브타이핑.
- **11.9 Coercion 의미론:** 서브타입 관계를 변환 함수로 구현한다.

**수업:** Lec23–24. **주교재:** Hong & Ryu Parametric Polymorphism, Subtype Polymorphism; TAPL 15, 16, 17, 23, 25, 26, 28. **보조:** PLP 7.3; PLAI Nominal Types, Structural Types, and Subtyping; CS4110 24, 27.

### 12 Type Inference

- **12.1 타입 재구성:** 표기가 없는 프로그램에서 타입을 복원한다.
- **12.2 타입 변수와 제약:** 제약 생성.
- **12.3 제약 풀이:** 단일화.
- **12.4 Let 다형성:** `val`로 묶은 이름만 다형이 된다.
- **12.5 HM(X):** 제약 기반 틀·soundness.
- **12.6 Rows:** 레코드 타입의 추론.
- **12.7 추론기 개선:** 수집하며 푸는 방식.

**수업:** Lec25–26. **주교재:** Hong & Ryu Type Inference; TAPL 22; ATTAPL 10. **보조:** PLP 7.4; PLAI Type Inference; CS4110 25.

### 13 Advanced Type Systems

- **13.1 존재 타입:** pack과 unpack.
- **13.2 타입 연산자와 종류:** 타입을 받아 타입을 돌려주는 연산자·kind.
- **13.3 고차 다형성:** System Fω·고차 서브타이핑.
- **13.4 교집합·합집합 타입:** union 타입과 retrofitted 타입.
- **13.5 Gradual typing:** 정적 타입과 동적 타입을 섞는다.
- **13.6 Curry-Howard:** 명제와 타입의 대응.

**수업:** 수업 밖. **주교재:** TAPL 9.4, 15.7, 24, 29, 30, 31. **보조:** PLAI Union Types, Gradual Typing; CS4110 28, 29, 31.

### 14 Substructural and Resource Types

- **14.1 구조 규칙:** 구조적 성질.
- **14.2 선형 타입 시스템:** 값을 정확히 한 번 쓴다.
- **14.3 확장과 변형.**
- **14.4 순서 타입 시스템:** 값을 쓰는 순서도 제한한다.
- **14.5 응용:** 자원 관리.

**수업:** 수업 밖. **주교재:** ATTAPL 1. **보조:** CS4110 30.

### 15 Dependent Types

- **15.1 동기:** 값에 의존하는 타입이 필요한 이유.
- **15.2 1차 의존 타입:** 순수 1차 의존 타입과 그 성질.
- **15.3 알고리즘적 typing과 동치.**
- **15.4 의존 합 타입.**
- **15.5 Calculus of Constructions.**
- **15.6 Pure Type Systems:** 추상화 체계의 관계.
- **15.7 의존 타입 프로그래밍과 구현.**

**수업:** 수업 밖. **주교재:** ATTAPL 2. **보조:** CS4110 32.

### 16 Effects and Regions

- **16.1 레이블을 단 타입:** 값의 흐름.
- **16.2 Effect:** 계산이 일으키는 효과를 타입에 적는다.
- **16.3 Region 기반 메모리 관리:** 영역 단위로 할당하고 해제한다.
- **16.4 Tofte–Talpin 타입 시스템.**
- **16.5 Region 추론.**
- **16.6 더 강한 모델과 실제 시스템.**
- **16.7 파일과 입출력:** 외부 세계와의 효과.

**수업:** 수업 밖. **주교재:** ATTAPL 3. **보조:** PLP 8.7.

### 17 Modules and Data Abstraction

- **17.1 데이터 추상화:** 표현을 숨기고 연산만 보인다.
- **17.2 다중 표현:** generic 연산.
- **17.3 ML 모듈:** 기본 모듈성·모듈 계층·시그니처 족·모듈 족.
- **17.4 추상 타입 성분:** phase distinction.
- **17.5 타입 정의:** 타입 문맥과 모듈 인터페이스의 정의·singleton kind.
- **17.6 분리 컴파일과 링크.**
- **17.7 존재 타입으로 본 추상화:** 13단원과 연결한다.

**수업:** 수업 밖. **주교재:** ATTAPL 8, 9; TAPL 24. **보조:** PLP 3.8, 10.2; EOPL 2, 8; SICP 2.1, 2.4, 2.5.

### 18 Object Orientation

- **18.1 객체지향의 기본:** 객체·클래스.
- **18.2 캡슐화와 상속.**
- **18.3 초기화와 소멸.**
- **18.4 동적 메서드 결합:** self와 open recursion.
- **18.5 Trait·mixin과 다중 상속.**
- **18.6 객체의 형식 모델:** 명령형 객체·Featherweight Java·순수 함수형 객체.
- **18.7 표준 객체 모델:** 자기 참조·동적 디스패치.

**수업:** 수업 밖. **주교재:** TAPL 18, 19, 27, 32. **보조:** PLP 10; PLAI Objects; EOPL 9.

### 19 Language Paradigms

- **19.1 언어 설계와 계열:** 언어의 스펙트럼과 설계 원칙.
- **19.2 함수형:** 개념·역사·Scheme·OCaml.
- **19.3 논리형:** 논리 프로그래밍의 개념과 Prolog.
- **19.4 비결정 계산:** 선택과 백트래킹.
- **19.5 스크립트:** 문제 영역·웹 스크립팅·고유 기능.
- **19.6 반응형:** reactivity.

**수업:** 수업 밖. **주교재:** PLP 1.1–1.3, 11.1–11.4, 11.8, 12, 14. **보조:** PLAI Relations, Reactivity; SICP 4.3, 4.4.

### 20 Concurrency

- **20.1 배경과 동기.**
- **20.2 병행 프로그래밍의 기초.**
- **20.3 동기화 구현.**
- **20.4 언어 수준 구성:** 언어가 제공하는 병행 구문.
- **20.5 메시지 전달.**
- **20.6 비결정성.**
- **20.7 π-계산:** 통신과 이동성의 계산 모델.

**수업:** 수업 밖. **주교재:** PLP 6.7, 13; Milner _Communicating and Mobile Systems_. **보조:** SICP 3.4.

**관련:** 병행 프로그램의 검증은 [Verification 08 Concurrency Verification](/cs/domain/Languages/Verification/08_Concurrency_Verification)에 있다.

### 21 Program Equivalence and Logical Relations

- **21.1 동치 문제.**
- **21.2 타입을 쓰지 않는 동치 검사.**
- **21.3 타입 기반 동치와 알고리즘.**
- **21.4 Logical relation:** 단조 logical relation·주 보조정리·기본 정리.
- **21.5 Contextual equivalence.**
- **21.6 Operational extensionality.**

**수업:** 수업 밖. **주교재:** ATTAPL 6, 7.

### 22 Typed Low Level Languages and PCC

- **22.1 TAL-0:** 제어 흐름 안전성.
- **22.2 TAL-1:** 단순 메모리 안전성.
- **22.3 TAL로의 컴파일과 확장.**
- **22.4 Proof-Carrying Code:** 안전 정책의 형식화.
- **22.5 검증 조건 생성과 건전성 증명.**
- **22.6 증명의 표현과 검사, 생성.**

**수업:** 수업 밖. **주교재:** ATTAPL 4, 5.

## 교재
- **Benjamin C. Pierce, _Types and Programming Languages_ (2002)** — 타입시스템·람다계산 표준 정전, 이 클러스터의 척추.
- **Benjamin C. Pierce 편, _Advanced Topics in Types and Programming Languages_ (2005)** — TAPL 후속, 선형·의존 타입, effect와 region, 논리 관계, 모듈, ML 타입 추론.
- **Harold Abelson · Gerald Sussman, _Structure and Interpretation of Computer Programs_ (2nd ed, 1996)** — 추상화·상태·메타순환 평가기·레지스터 기계. [무료]
- **Glynn Winskel, _The Formal Semantics of Programming Languages_ (1993)** — operational·denotational 의미론 표준 입문.
- **Michael L. Scott · Jonathan Aldrich, _Programming Language Pragmatics_ (5th ed, 2025)** — 언어 설계·구현 전반 개론.
- **Daniel P. Friedman · Mitchell Wand, _Essentials of Programming Languages_ (3rd ed, 2008)** — 인터프리터로 익히는 언어 핵심 요소(상태·지속·타입·모듈·객체).
- **Robert Harper, _Practical Foundations for Programming Languages_ (2nd ed, 2016)** — 타입론 기반 심화. [무료PDF 초안]
- **Shriram Krishnamurthi, _Programming Languages: Application and Interpretation_ (3rd ed)** — 인터프리터로 익히는 의미론 입문. [무료]
- **Jaemin Hong, _Introduction to Programming Languages_** — COSE212 PLRG 연계 온라인 교재. [온라인 https://hjaem.info/itpl]

## KU 과목

- **COSE212 프로그래밍언어** — Lec00–27이 00–12단원을 덮는다. Lec27 복습은 전 단원에 걸치고, 13단원부터는 수업 밖이다. 단원별 강의 번호는 위 각 단원의 **수업** 줄에 있다.
<!-- 해외 강의 기출 교차참고(UPenn CIS 500·Stanford CS242, 겹치는 문제만 발췌): KU/Coursework/2026_Fall/COSE212_프로그래밍언어/06_Refs/해외_유명문제집.md -->
