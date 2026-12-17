---
title: "Semantics"
unit: 2
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../_Books/PL_1996_AbelsonSussman_SICP.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec02_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec03_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec15_handout.pdf
---

# 02. Semantics

의미론은 구문 구조에 어떤 실행과 결과를 허용할지 정한다. 같은 언어를 결과까지의 관계로 기술할 수도 있고, 중간 상태 사이의 전이로 기술할 수도 있으며, 두 기술이 대응하는지는 별도의 명제로 확인한다.

## 02.1 의미를 정하는 방법

- 작동 의미론(operational semantics)은 식이나 기계 상태가 실행되는 과정을 규칙으로 정한다. AE에서는 정수 식의 평가를 big-step과 small-step으로 기술한다.
- 표시 의미론(denotational semantics)은 프로그램을 수학적 대상에 대응시키고, 공리적 의미론(axiomatic semantics)은 실행 전후에 성립하는 성질을 기술한다.
- 표시·공리적 의미론과 Hoare logic의 전개는 [Verification 00.3](../../Verification/notes/00_Common_Foundations.md#00.3-프로그램-의미론)과 [06 Deductive Verification](../../Verification/notes/06_Deductive_Verification.md)에 연결된다.

(COSE212 Lec02; TAPL 3.4)

## 02.2 도출 규칙

- 판단(judgment)은 정의하려는 관계의 한 사례이고, 도출 규칙(inference rule)은 어떤 전제들로 그 판단을 얻는지 정한다.
- 전제가 없는 규칙은 공리다. 전제의 도출을 자식으로, 결론을 부모로 이어 붙이면 도출 트리(derivation tree)가 된다.
- 식의 구문에 대한 귀납과 도출 트리에 대한 귀납은 대상이 다르다. 의미 관계의 성질을 증명할 때는 마지막으로 사용한 규칙과 그 전제들을 확인한다.
- 프로그램 안의 연산 기호와 메타언어에서 실제로 수행하는 계산을 구분한다. 같은 아래첨자를 쓴 메타변수는 규칙 전체에서 같은 대상을 가리킨다.

$$
\dfrac{\text{전제}_1\qquad\text{전제}_2}{\text{결론}}
$$

(COSE212 Lec02; TAPL 2.4, 3.3)

## 02.3 Big-step 의미론

- AE의 판단 $\vdash e\Rightarrow n$은 식 $e$가 정수 $n$으로 평가됨을 나타낸다. 도출 트리에는 하위 식의 결과가 전체 식의 결과를 정하는 관계가 들어간다.

$$
\dfrac{}{\vdash n\Rightarrow n}\quad(\text{Num})
$$

$$
\dfrac{\vdash e_1\Rightarrow n_1\qquad\vdash e_2\Rightarrow n_2}
{\vdash e_1+e_2\Rightarrow n_1+n_2}\quad(\text{Add})
$$

$$
\dfrac{\vdash e_1\Rightarrow n_1\qquad\vdash e_2\Rightarrow n_2}
{\vdash e_1*e_2\Rightarrow n_1\times n_2}\quad(\text{Mul})
$$

- Add·Mul의 전제는 각각 두 하위 식의 평가다. 결론의 오른쪽은 그 정수 결과에 대한 수학적 연산이다.
- 종료하는 계산의 입력과 결과를 직접 연결한다. 결과 도출이 없다는 사실만으로 오류와 무한 실행을 같은 현상이라고 판단하지 않는다.

(COSE212 Lec02–03)

## 02.4 Small-step 의미론

- $e\to e'$는 한 번의 실행 단계를 나타낸다. AE의 규칙은 왼쪽 하위 식을 먼저 줄이고, 왼쪽이 숫자가 된 뒤 오른쪽을 줄인다.

$$
\dfrac{e_1\to e_1'}{e_1+e_2\to e_1'+e_2}
\qquad
\dfrac{e_2\to e_2'}{n_1+e_2\to n_1+e_2'}
$$

- 두 피연산자가 모두 숫자가 되면 실제 산술 연산을 수행한다. 곱셈도 같은 순서로 하위 식을 처리한다.
- 반사 추이 폐포(reflexive transitive closure) $\to^*$는 0번 이상의 단계를 묶는다.

$$
\dfrac{}{e\to^*e}
\qquad
\dfrac{e\to^*e'\qquad e'\to e''}{e\to^*e''}
$$

- 수업의 FAE에서는 big-step의 결과와 continuation·값 스택 기계의 최종 상태를 비교한다. 의미 동등성은 두 정의가 모든 해당 식과 값에서 대응한다는 주장이다.

$$
\emptyset\vdash e\Rightarrow v
\quad\Longleftrightarrow\quad
\langle(\emptyset\vdash e)::\Box\ \|\ \blacksquare\rangle
\to^*
\langle\Box\ \|\ v::\blacksquare\rangle
$$

- 위 대응에서 $\Box$는 빈 continuation, $\blacksquare$는 빈 값 스택이다. 기계의 상태 구성과 전이 규칙은 [08.4 1차 표현](08_Control_and_Continuations.md#08.4-1차-표현)에 있다.

(COSE212 Lec02, Lec15)

## 02.5 Evaluation context

- 평가 문맥(evaluation context)은 현재 계산할 하위 식을 제외한 주변 식이다. 빈자리에 하위 식의 결과를 넣으면 남은 계산이 이어진다.
- 문맥을 정하는 방식에는 평가 순서가 반영된다. 왼쪽을 먼저 평가하는 덧셈에서는 오른쪽 식을 남겨 둔 채 왼쪽 부분을 진행시킨다.
- 수업의 FAE 기계는 주변 계산을 continuation의 작업 목록과 값 스택으로 나타낸다. 문맥을 수학적 표현으로 다루는 관점과 실제 남은 계산을 자료구조에 담는 관점을 연결할 수 있다.

### 정의적 번역

- 편의 구문을 기존 핵심 구문으로 번역해 의미를 줄 수 있다. 번역만 정했다고 두 언어의 동작이 보존되는 것이 자동으로 따라오지는 않는다.
- 표면 구문과 핵심 구문의 대응은 [01.5 Syntactic sugar](01_Syntax_and_Syntactic_Sugar.md#01.5-Syntactic-sugar)에 있다.

(COSE212 Lec15; TAPL 3.5, 11.3)

## 02.6 인터프리터로 본 의미

- interpreter는 AST를 입력받아 의미 규칙에 따라 결과를 계산한다. AE의 Num·Add·Mul 경우가 각각 Scala의 패턴 매칭 경우와 재귀 호출에 대응한다.
- big-step 규칙의 전제는 하위 식에 대한 재귀 호출로, 결론은 그 반환값을 결합하는 계산으로 옮겨진다.
- 구현 언어의 평가 순서나 자료형이 대상 언어에 영향을 주는 지점을 확인해야 한다. 대상 언어의 정수를 표현할 때 수업은 `Int`가 아니라 `BigInt`를 사용한다.

### 메타순환 평가기

- 메타순환 평가기(metacircular evaluator)는 자신이 평가하는 언어와 같은 언어로 작성한 평가기다.
- SICP의 Scheme 평가기는 식을 분류하는 `eval`과 함수 값을 인자에 적용하는 `apply`가 서로 호출하는 구조다. 함수 적용은 함수가 저장한 환경을 인자로 확장한 뒤 본문을 평가한다.
- Scala로 구현한 AE 평가기에서 Scala는 구현 언어, AE는 대상 언어다. 두 언어가 같아야 하는 메타순환 평가기의 조건과 구분한다.

(COSE212 Lec03; SICP 4.1–4.1.1)

## 수업 정리

- [정리본/1_구문과_의미론](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/1_구문과_의미론.md)
- [강의정리본/01_구문과_의미론](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/01_구문과_의미론.md)
- [정리본/6_지속](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/6_지속.md)
- [강의정리본/06_지속](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/06_지속.md)

## 교재 대응

- [Hong & Ryu 6.4, 15.4: 의미론과 small-step](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=72)
- [TAPL 2.4, 3.3–3.5, 4: 귀납·평가·구현](../../_Books/PL_2002_Pierce_TAPL.pdf#page=43)
- [SICP 4.1: 메타순환 평가기](../../_Books/PL_1996_AbelsonSussman_SICP.pdf#page=299)

## 막힌점·다음확인

- [ ]
