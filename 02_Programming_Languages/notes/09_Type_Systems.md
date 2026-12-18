---
title: Type Systems
unit: 9
status: draft
source:
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec18_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec19_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec20_handout.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
---

# 09. Type Systems

타입 시스템(type system)은 식이 사용할 수 있는 값의 종류와 연산 사이의 관계를 정적 규칙으로 제한한다. 타입 검사가 받아들인 프로그램의 실행에서 지정한 타입 오류가 발생하지 않는다는 보장이 type soundness다. 진행·보존은 이 보장을 설명하는 성질이고, 정규화는 실행이 끝나는지에 관한 별도의 성질이다.

## 09.1 실행 시간 오류

### 오류의 종류

- 구문이 올바른 식도 실행 시간 오류(run-time error)를 일으킬 수 있다. 이름이 정의되어 있는지, 연산 대상의 종류가 맞는지는 파싱만으로 결정되지 않는다.

```text
/* FAE */
x * 42          // error: free identifier
0 + (x => x)    // error: cannot add a function
1(2)            // error: cannot apply a number
```

- 위 식들의 오류는 각각 정의되지 않은 이름, 함수에 대한 덧셈, 숫자에 대한 함수 적용이다.

(COSE212 Lec18)

- 타입 오류(type error)는 연산이 기대하는 종류와 맞지 않는 값을 사용하는 경우다. 숫자를 함수처럼 적용하거나 숫자와 함수를 더하는 경우가 여기에 해당한다.

- 실행 시간 오류와 타입 오류의 범위는 언어가 정한다. 수업의 Scala 예에서 정수의 0 나누기는 타입 검사 통과 여부와 별개인 실행 시간 오류다.

(COSE212 Lec18)

### 동적 분석과 정적 분석

- 동적 분석(dynamic analysis)은 프로그램을 실행해 각 입력에서 실제로 나타난 값과 경로를 관찰한다. 관찰하지 않은 입력이나 실행 경로의 오류는 놓칠 수 있다.
- 정적 분석(static analysis)은 프로그램을 실행하지 않고 구문과 연산의 관계를 분석한다. 타입 검사는 값의 종류에 관한 정보를 이용하는 정적 분석의 한 예다.
- 가능한 모든 실행을 포함하도록 근사하는 정적 분석은 실제로 일어나지 않는 경우까지 고려할 수 있다. 관측한 실행의 결과와 모든 실행에 대한 보장을 구분한다.

타입과 효과를 이용한 분석은 [Verification 03.6](../../Verification/notes/03_Program_Analysis.md#03.6-타입과-효과)에 연결된다. (COSE212 Lec18)

## 09.2 Soundness와 completeness

- 건전성(soundness)은 타입 검사가 받아들인 프로그램에서 해당 타입 시스템이 배제하는 실행 시간 타입 오류가 생기지 않는다는 방향의 보장이다.
- 완전성(completeness)을 실행 안전성에 대해 말하면, 그 타입 오류 없이 실행되는 프로그램을 모두 받아들이는 방향의 보장이다.
- soundness가 성립해도 안전한 프로그램 일부를 거부할 수 있다. 다음 수업 예에서는 실행되지 않는 분기의 타입까지 요구하므로 거부가 일어난다.

```scala
val x: Int = if (true) 42 else "hello"   // error: type mismatch
```

- 이 예의 실행에서는 `else`에 도달하지 않지만, 타입 검사는 조건문의 두 결과 타입이 맞는지 확인한다. 이는 실제 실행의 안전성과 규칙으로 도출 가능한 타입이 일치하지 않을 수 있음을 보여 준다.
- 검사 알고리즘의 완전성과 실행 안전성에 대한 완전성은 기준이 다르다. 규칙으로 도출 가능한 타입을 알고리즘이 모두 찾아도, 그 규칙이 모든 안전한 실행을 표현할 필요는 없다.

일반적인 건전성·완전성의 구분은 [Verification 00.5](../../Verification/notes/00_Common_Foundations.md#00.5-이론적-한계), 정적 분석에서 타입과 효과의 위치는 [Verification 03.6](../../Verification/notes/03_Program_Analysis.md#03.6-타입과-효과)에 연결된다. (COSE212 Lec18; TAPL 9.3)

## 09.3 타입 검사

- 수업에서는 타입(type)을 값의 집합으로 설명한다. 숫자 타입, Boolean 타입, 함수 타입은 각각 허용되는 값의 종류를 구분한다.

- 타입 검사(type checking)는 실행 전에 구문을 따라 식의 타입을 구하거나 식을 거부하는 과정이다. 실제 입력을 넣어 실행한 결과를 관찰하는 과정과 구분된다.

(COSE212 Lec18)

### 타입 환경

- 타입 환경(type environment) $\Gamma$는 이름을 타입에 대응시킨다. 실행 환경 $\sigma$가 값을 저장하는 것과 구분한다.
- 판단 $\Gamma\vdash e:\tau$는 환경 $\Gamma$ 아래에서 식 $e$에 타입 $\tau$를 부여할 수 있음을 나타낸다.
- $\Gamma[x:\tau]$는 $x$의 타입 정보를 추가하거나 갱신한 환경이다. 이를 본문에 전달해 바인딩된 이름의 타입을 추적한다.

```scala
type TypeEnv = Map[String, Type]
```

### TFAE의 typing 규칙

수업의 규칙 이름 $\tau$-Num, $\tau$-Add, $\tau$-Mul, $\tau$-Val, $\tau$-Id, $\tau$-Fun, $\tau$-App을 사용한다.

**숫자와 산술식**

$$
\dfrac{}{\Gamma\vdash n:\text{num}}
\quad(\tau\text{-Num})
$$

$$
\dfrac{\Gamma\vdash e_1:\text{num}\qquad\Gamma\vdash e_2:\text{num}}
{\Gamma\vdash e_1+e_2:\text{num}}
\quad(\tau\text{-Add})
$$

$$
\dfrac{\Gamma\vdash e_1:\text{num}\qquad\Gamma\vdash e_2:\text{num}}
{\Gamma\vdash e_1*e_2:\text{num}}
\quad(\tau\text{-Mul})
$$

- 숫자의 구체적인 크기는 타입을 바꾸지 않는다. 덧셈과 곱셈은 두 하위 식이 모두 숫자 타입인지 확인한다.

**불변 변수와 이름 조회**

$$
\dfrac{\Gamma\vdash e_1:\tau_1\qquad\Gamma[x:\tau_1]\vdash e_2:\tau_2}
{\Gamma\vdash\text{val }x=e_1;\,e_2:\tau_2}
\quad(\tau\text{-Val})
$$

$$
\dfrac{x\in\operatorname{dom}(\Gamma)}{\Gamma\vdash x:\Gamma(x)}
\quad(\tau\text{-Id})
$$

- 초기 식은 기존 $\Gamma$에서 검사하고 본문은 확장한 환경에서 검사한다. 이름이 환경에 없으면 $\tau$-Id를 적용할 수 없다.

**함수 정의와 적용**

$$
\dfrac{\Gamma[x:\tau]\vdash e:\tau'}
{\Gamma\vdash\lambda x{:}\tau.e:\tau\to\tau'}
\quad(\tau\text{-Fun})
$$

$$
\dfrac{\Gamma\vdash e_0:\tau_1\to\tau_2\qquad\Gamma\vdash e_1:\tau_1}
{\Gamma\vdash e_0(e_1):\tau_2}
\quad(\tau\text{-App})
$$

- 함수 정의에서는 매개변수 타입을 추가해 본문을 검사한다. 함수 적용에서는 함수 부분의 입력 타입과 인자 타입이 일치하는지 확인한다.
- 함수 본문은 정의를 검사할 때 이미 검사된다. 적용을 검사할 때는 함수 부분에서 얻은 화살표 타입을 사용한다.
- 실행에서 함수 본문을 계산하는 시점과 타입 검사에서 본문을 검사하는 시점을 구분한다. closure의 생성과 적용은 [04. Functions and Lambda Calculus의 단원 지도](../README.md#단원-구조)에 연결된다.

(COSE212 Lec19)

### 검사 알고리즘

- TFAE에서는 식의 가장 바깥 생성자가 사용할 typing 규칙을 정한다. 타입 검사기(type checker)는 그 규칙의 전제를 하위 식에 재귀적으로 적용한다.
- `Num`은 `NumT`를 반환하고, `Id`는 타입 환경을 조회한다. `Add`와 `Mul`은 두 결과가 모두 `NumT`인지 확인한다.
- `Val`은 초기 식의 타입으로 환경을 확장한다. `Fun`은 매개변수 타입과 본문의 타입으로 `ArrowT`를 만든다.
- `App`은 함수 부분이 `ArrowT`인지 검사하고 인자 타입과 매개변수 타입이 같으면 반환 타입을 돌려준다.
- 환경에는 타입만 있으면 된다. 함수 본문에 실제 인자를 넣어 실행하거나, 함수 호출이 끝날 때까지 기다려 타입을 결정하지 않는다.
- TAPL의 단순 타입 체계도 주어진 문맥과 항에 타입이 존재하면 그 타입이 유일하다. 이 성질을 이후의 모든 타입 시스템에 일반화하지 않는다.

타입 표기를 생략한 식에서 타입을 찾는 문제는 [12. Type Inference의 단원 지도](../README.md#단원-구조)에 연결된다. (COSE212 Lec19; TAPL 9.3.3)

## 09.4 타입 있는 언어

### TFAE

- TFAE는 FAE에 타입을 더한 언어다. 함수 매개변수에는 타입을 적고, 불변 변수의 타입은 초기 식에서 구한다.
- 구체 구문에서는 `Number`, `Number => Number`처럼 적는다. 수업의 추상 구문에서는 각각 $\text{num}$과 $\tau_1\to\tau_2$로 적는다.
- 함수 타입의 화살표는 오른쪽으로 결합한다. `Number => Number => Number`와 `(Number => Number) => Number`는 다르다.

$$
\tau ::= \text{num}\mid\tau\to\tau
$$

- `val`을 직접 구문으로 다루면 초기 식에서 타입을 구할 수 있다. 타입이 적힌 함수 적용으로 변환하는 방식과의 차이는 타입 정보가 필요한 위치에 있다.
- 구문 변환 자체는 [01.5 Syntactic sugar](01_Syntax_and_Syntactic_Sugar.md#01.5-Syntactic-sugar), 일반적인 이름과 환경은 [03. Names and Binding의 단원 지도](../README.md#단원-구조)에 연결된다.

(COSE212 Lec19)

### TRFAE의 비교와 조건문

- TRFAE는 재귀 함수를 지원하는 RFAE에 타입을 더한다. 숫자 타입과 함수 타입에 Boolean 타입 $\text{bool}$을 포함한다.
- 미만 비교 `Lt`는 숫자 두 개를 요구하고 Boolean 결과를 만든다.

$$
\dfrac{\Gamma\vdash e_1:\text{num}\qquad\Gamma\vdash e_2:\text{num}}
{\Gamma\vdash e_1\lt e_2:\text{bool}}
\quad(\tau\text{-Lt})
$$

- 조건문 `If`는 조건식의 타입이 Boolean인지 확인한다. 두 분기의 결과 타입은 같은 $\tau$여야 한다.

$$
\dfrac{\Gamma\vdash e_0:\text{bool}\qquad\Gamma\vdash e_1:\tau\qquad\Gamma\vdash e_2:\tau}
{\Gamma\vdash\text{if }(e_0)\ e_1\ \text{else }e_2:\tau}
\quad(\tau\text{-If})
$$

- 실행에서는 선택한 분기만 계산하지만 타입 검사에서는 두 분기를 모두 검사한다. `if (true) 1 else true`도 이 규칙에서는 거부된다.
- 합 타입·union 타입으로 서로 다른 결과를 다루는 체계와 구분한다. 해당 확장은 [10. Composite Types](../README.md#단원-구조)와 [13. Advanced Type Systems의 단원 지도](../README.md#단원-구조)에 연결된다.

(COSE212 Lec20)

### TRFAE의 재귀 함수

- 재귀 함수에는 매개변수 타입과 반환 타입을 모두 적는다. 본문을 검사하는 동안 자기 자신의 호출에도 이미 타입을 부여할 수 있어야 하기 때문이다.
- 함수 이름 $x_0$의 타입은 $\tau_1\to\tau_2$이고 매개변수 $x_1$의 타입은 $\tau_1$이다. 본문 $e_2$는 선언한 반환 타입 $\tau_2$를 가져야 한다.

$$
\dfrac{
\begin{gathered}
\Gamma[x_0:\tau_1\to\tau_2,x_1:\tau_1]\vdash e_2:\tau_2\\
\Gamma[x_0:\tau_1\to\tau_2]\vdash e_3:\tau_3
\end{gathered}
}{
\Gamma\vdash\text{def }x_0(x_1{:}\tau_1){:}\tau_2=e_2;\,e_3:\tau_3
}
\quad(\tau\text{-Rec})
$$

- 본문에는 함수 이름과 매개변수의 타입을 함께 추가한다. 뒤따르는 식 $e_3$에는 함수 이름만 추가한다.
- 전체 식의 타입은 뒤따르는 식의 타입 $\tau_3$이다. 함수의 선언된 반환 타입과 전체 식의 타입을 혼동하지 않는다.
- 본문을 검사할 때 자기 함수의 타입을 가정하더라도 실행을 미리 수행하는 것은 아니다. 본문의 결과 타입이 선언과 맞는지를 확인한다.
- 수업의 `mkRec`에 쓰인 자기 적용은 TFAE의 유한한 단순 함수 타입으로 검사할 수 없다. 재귀 함수에 명시적인 typing 규칙을 추가하는 방식과 구분한다.

(COSE212 Lec20)

- 재귀 때문에 끝나지 않는 프로그램도 타입을 가질 수 있다. 타입 검사를 통과했다는 사실만으로 종료나 모든 종류의 오류 부재가 보장되지는 않는다.

## 09.5 타입 안전성

- 진행(progress)은 닫힌 well-typed 항이 값이거나 다음 실행 단계로 갈 수 있다는 성질이다. 자유 변수가 있는 항까지 같은 문장으로 확장하지 않는다.
- 보존(preservation)은 well-typed 항이 한 단계 실행된 뒤에도 같은 타입을 갖는다는 성질이다.
- 값도 아니고 실행 규칙도 적용할 수 없는 상태를 stuck이라고 한다. 진행과 보존을 함께 적용하면 well-typed 항의 실행이 그런 상태에 도달하지 않음을 얻는다.

TAPL의 단순 타입 람다 계산에서 확인한 두 정리의 형태:

$$
\vdash t:T
\quad\Longrightarrow\quad
t\text{는 값}\ \lor\ \exists t'.\ t\to t'
$$

$$
\Gamma\vdash t:T\ \land\ t\to t'
\quad\Longrightarrow\quad
\Gamma\vdash t':T
$$

- 진행 증명은 typing 도출에 대한 귀납법과 canonical forms를 사용한다. 함수 타입의 값은 함수 추상화이고 Boolean 타입의 값은 `true` 또는 `false`라는 사실이 실행 규칙 선택에 쓰인다.
- 함수 적용의 보존에는 치환 보조정리(substitution lemma)가 필요하다. 변수 자리에 같은 타입의 항을 넣어도 본문의 타입이 유지되어야 한다.

$$
\Gamma,x:S\vdash t:T\ \land\ \Gamma\vdash s:S
\quad\Longrightarrow\quad
\Gamma\vdash[x\mapsto s]t:T
$$

- 위 정리는 TAPL의 치환 기반 단순 타입 계산에 대한 것이다. 수업의 환경·closure 기반 TFAE·TRFAE에 대한 증명과 동일한 증명으로 간주하지 않는다.
- 실행 단계의 정의는 [02. Semantics의 단원 지도](../README.md#단원-구조), 함수 적용과 치환의 계산 구조는 [04. Functions and Lambda Calculus의 단원 지도](../README.md#단원-구조)에 연결된다.

(TAPL 8.3, 9.3.4–9.3.9)

## 09.6 정규화

- 정규화(normalization)는 well-typed 항의 평가가 유한 단계 뒤 끝나는 성질이다. TAPL 12.1은 기초 타입 하나를 둔 순수한 단순 타입 람다 계산을 다룬다.
- 해당 체계에서 닫힌 항에 대해 $\vdash t:T$이면 call-by-value 평가가 종료한다. type soundness가 보장하는 stuck의 부재와 종료 보장을 구분한다.
- 타입별 술어로 귀납 가정을 강화하는 것이 증명의 핵심이다. 함수는 자신이 종료하는 것뿐 아니라 조건을 만족하는 인자에 적용한 결과도 그 조건을 만족해야 한다.
- 일반 재귀를 더하면 이 정규화 보장은 그대로 유지되지 않는다. 재귀 호출이 같은 타입을 반환하도록 검사해도 호출 횟수가 유한하다고 결론 내릴 수 없다.
- TRFAE는 재귀 함수의 타입을 검사하면서도 끝나지 않는 재귀 정의를 허용한다. 재귀를 허용하는 것과 실행 중 타입 오류를 배제하는 것은 함께 성립할 수 있다.
- 논리 관계를 이용한 증명의 일반적인 구조는 [21. Program Equivalence and Logical Relations의 단원 지도](../README.md#단원-구조)에 연결된다.

(TAPL 12.1.2–12.1.6; COSE212 Lec20)

## 09.7 기본 확장

### 기초 타입

- 기초 타입(base type)은 숫자·Boolean·문자처럼 타입 시스템에서 더 분해하지 않는 값의 종류를 나타낸다. 구체적인 기초 타입을 추가할 때는 그 값과 기본 연산도 함께 정한다.
- TAPL은 `Bool`·`Nat` 외에 `String`·`Float`를 예로 든다. 이 절의 타입 이름은 TAPL의 기본 확장에 대한 것이며, 앞의 수업 언어가 사용하는 $\text{num}$·$\text{bool}$과 구분한다.
- 해석을 정하지 않은 기초 타입 $A$도 둘 수 있다. 그 타입의 상수나 기본 연산이 없어도 $A$ 타입의 변수를 받아 반환하는 $\lambda x{:}A.x$ 같은 함수를 표현할 수 있다.

(TAPL 11.1)

### Unit

- `Unit`은 값 `unit` 하나를 갖는 타입이다. 계산의 결과로 전달할 정보가 없는 경우를 표현하며, 타입의 값이 전혀 없는 경우와 구분한다.
- `unit`은 값이므로 평가 결과가 될 수 있다. 타입 규칙에는 별도의 전제가 없다.

$$
\dfrac{}{\Gamma\vdash\mathrm{unit}:\mathrm{Unit}}
\quad(\text{T-Unit})
$$

- Scala에서 정보 없는 결과를 나타내는 `()`와 `Unit`의 사용 예는 [00.1 언어 기본](00_Scala_Basics.md#00.1-언어-기본)에 있다.

(TAPL 11.2)

### 순차 실행

- 순차 실행(sequencing) $t_1;t_2$는 먼저 $t_1$을 평가하고 그 결과를 버린 뒤 $t_2$를 평가한다. TAPL의 이 형식은 첫 식의 타입으로 `Unit`을 요구하고, 전체 식의 타입으로 두 번째 식의 타입을 사용한다.

$$
\dfrac{\Gamma\vdash t_1:\mathrm{Unit}\qquad\Gamma\vdash t_2:T_2}
{\Gamma\vdash t_1;t_2:T_2}
\quad(\text{T-Seq})
$$

- $t_1$이 한 단계 진행하면 순차 실행의 첫 부분도 진행한다. 첫 부분이 `unit`이 되면 두 번째 식으로 넘어간다.

$$
\dfrac{t_1\to t_1'}{t_1;t_2\to t_1';t_2}
\quad(\text{E-Seq})
$$

$$
\dfrac{}{\mathrm{unit};t_2\to t_2}
\quad(\text{E-SeqNext})
$$

- 순차 실행은 별도의 핵심 구문 없이 함수 추상화와 적용으로도 표현할 수 있다. 아래 변환에서 $x$는 $t_2$의 자유 변수에 속하지 않는 새 이름으로 고른다.

$$
t_1;t_2\ \overset{\mathrm{def}}{=}\ (\lambda x{:}\mathrm{Unit}.t_2)\ t_1
\qquad x\notin FV(t_2)
$$

- call-by-value에서는 인자 $t_1$을 먼저 평가한 뒤 본문 $t_2$로 들어간다. 새 이름을 쓰는 조건은 변환하면서 $t_2$의 이름을 의도치 않게 포획하지 않기 위해 필요하다.
- 이처럼 기존 구문에서 유도되는 형식의 변환 원리는 [01.5 Syntactic sugar](01_Syntax_and_Syntactic_Sugar.md#01.5-Syntactic-sugar)에 연결된다.

(TAPL 11.3)

### 타입 명시

- 타입 명시(ascription) $t\ \mathrm{as}\ T$는 식 $t$가 타입 $T$라는 주장을 프로그램에 적는 형식이다. 검사기는 $t$의 타입이 실제로 $T$인지 확인한다.

$$
\dfrac{\Gamma\vdash t_1:T}
{\Gamma\vdash t_1\ \mathrm{as}\ T:T}
\quad(\text{T-Ascribe})
$$

- 평가에서는 안쪽 식을 진행시키고, 값이 되면 타입 명시를 제거한다. 값 자체를 다른 종류의 값으로 바꾸는 연산이 아니다.

$$
\dfrac{t_1\to t_1'}
{t_1\ \mathrm{as}\ T\to t_1'\ \mathrm{as}\ T}
\quad(\text{E-Ascribe1})
$$

$$
\dfrac{}{v_1\ \mathrm{as}\ T\to v_1}
\quad(\text{E-Ascribe})
$$

- 부분 식에 타입을 명시하면 그 위치에서 확인할 타입을 드러낼 수 있다. 타입 명시를 지워도 안쪽 식이 수행하는 계산은 유지된다.

(TAPL 11.4)

## 09.8 손으로 풀기

### 타입 유도 트리 채우기

**순서**

1. 맨 아래 결론의 가장 바깥 구문이 쓸 규칙을 정한다. `val`이면 $\tau$-Val, 적용이면 $\tau$-App이다.
2. 그 규칙의 전제마다 환경이 어떻게 바뀌는지 먼저 적는다. 바뀐 환경에 $\Gamma_0$, $\Gamma_1$처럼 이름을 붙인다.
3. 전제를 하나씩 위로 올라가며 같은 일을 반복한다. 잎은 $\tau$-Num이나 $\tau$-Id다.
4. 빈칸 타입은 위쪽에서 확정된 값을 끌어온다. 함수의 타입은 본문 타입을 구해야 정해진다.

**예**: $\varnothing\vdash\text{val }g=\lambda(y{:}\text{num}).y+1;\ g(2)<5:\text{bool}$

$\Gamma_0=[y:\text{num}]$, $\Gamma_1=[g:\text{num}\to\text{num}]$로 두고 두 부분 트리를 만든다.

$$
D_1=\dfrac{\dfrac{\dfrac{y\in\operatorname{dom}(\Gamma_0)}{\Gamma_0\vdash y:\text{num}}\qquad\dfrac{}{\Gamma_0\vdash 1:\text{num}}}{\Gamma_0\vdash y+1:\text{num}}}{\varnothing\vdash\lambda(y{:}\text{num}).y+1:\text{num}\to\text{num}}
$$

$$
D_2=\dfrac{\dfrac{\dfrac{g\in\operatorname{dom}(\Gamma_1)}{\Gamma_1\vdash g:\text{num}\to\text{num}}\qquad\dfrac{}{\Gamma_1\vdash 2:\text{num}}}{\Gamma_1\vdash g(2):\text{num}}\qquad\dfrac{}{\Gamma_1\vdash 5:\text{num}}}{\Gamma_1\vdash g(2)<5:\text{bool}}
$$

$$
\dfrac{D_1\qquad D_2}{\varnothing\vdash\text{val }g=\lambda(y{:}\text{num}).y+1;\ g(2)<5:\text{bool}}\quad(\tau\text{-Val})
$$

- $D_1$의 결론 타입 $\text{num}\to\text{num}$이 그대로 $\Gamma_1$에서 $g$의 타입이 된다. $\tau$-Val이 초기 식의 타입으로 환경을 넓히기 때문이다.
- 실행하면 `true`, 타입은 Boolean이다. 유도한 타입과 같다.

### 규칙을 바꾸면 여전히 sound한가

**판단 순서**

1. 원래 규칙과 비교해 전제가 **강해졌는지, 약해졌는지** 본다.
2. 강해지기만 했다면(전제를 더하거나 타입을 더 좁게 요구하면), 통과하는 프로그램이 원래 통과하던 것의 일부가 된다. 원래 체계가 sound하므로 **여전히 sound하다.** 대신 거부하는 안전한 프로그램이 늘어 덜 complete해진다.
3. 약해졌다면 그 틈으로 "타입은 $\tau$라고 주장하지만 실제 값은 다른 종류인" 식을 만든다.
4. 그 식을 $\tau$를 기대하는 연산에 넣고 실행해 실행 시간 타입 오류를 보인다. 이 식이 반례다.

**예**: 조건문 규칙에서 두 분기 타입이 같아야 한다는 조건을 빼고, 결과 타입을 then 분기의 타입으로 정했다고 하자.

$$
\dfrac{\Gamma\vdash e_0:\text{bool}\qquad\Gamma\vdash e_1:\tau_1\qquad\Gamma\vdash e_2:\tau_2}
{\Gamma\vdash\text{if }(e_0)\ e_1\ \text{else }e_2:\tau_1}
$$

- 약해진 곳: else 분기가 무엇이든 then 분기 타입을 결과 타입이라고 주장한다.
- 반례: `(if (false) 1 else true) + 1`
	- 바뀐 규칙: if 식이 $\text{num}$이라 덧셈 규칙을 통과한다.
	- 실행: 조건이 false라 else로 가서 `true + 1`이 되고, 실행 시간 오류가 난다.
	- 원래 규칙: 두 분기가 $\text{num}$과 $\text{bool}$이라 거부한다.
- 반대로 "결과 타입은 반드시 $\text{num}$"이라는 전제를 더하는 개정은 통과하는 프로그램만 줄이므로 sound하다.

### 타입 검사기 코드를 규칙으로 읽기

타입 검사기의 한 `case`가 규칙 하나다. 코드의 각 줄을 다음처럼 옮긴다.

| 코드 | 규칙에서 |
|---|---|
| `typeCheck(e, env)` 호출 하나 | 전제 하나 $env\vdash e:\tau$ |
| `env + (x -> ty)` | 넓힌 환경 $\Gamma[x:\tau]$ |
| `mustSame(a, b)` | 두 자리에 같은 메타변수를 쓴다 |
| `if (...) error(...)` | 옆 조건 ($x\notin\operatorname{dom}(\Gamma)$ 등) |
| 반환값 | 결론의 타입 |

```scala
case If(c, t, e) =>
  mustSame(typeCheck(c, tenv), BoolT)
  val thenTy = typeCheck(t, tenv)
  mustSame(typeCheck(e, tenv), thenTy)
  thenTy
```

- 전제 셋: $\Gamma\vdash e_0:\text{bool}$, $\Gamma\vdash e_1:\tau$, $\Gamma\vdash e_2:\tau$. 마지막 `mustSame`이 두 분기에 같은 $\tau$를 쓰게 한다. 결론 타입은 `thenTy`, 즉 $\tau$다. 원래 $\tau$-If 그대로다.
- 이 `case`에서 마지막 `mustSame` 한 줄만 지우고 `typeCheck(e, tenv)`만 남기면 바로 위의 unsound한 규칙이 된다. 코드에서 검사 한 줄이 빠진 것과 규칙에서 전제가 약해진 것은 같은 일이다.

## 수업 정리

- [정리본: 7_타입시스템](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/7_타입시스템.md)
- [강의정리본: 07_타입시스템](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/07_타입시스템.md)

## 교재 대응

- [Hong & Ryu: Type Systems](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=208), [Typing Recursive Functions](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=222): 타입 검사·TFAE·재귀 함수의 타입.
- [TAPL 8.3](../../_Books/PL_2002_Pierce_TAPL.pdf#page=119), [9.3](../../_Books/PL_2002_Pierce_TAPL.pdf#page=128): 진행·보존, canonical forms, 치환 보조정리.
- [TAPL 12.1](../../_Books/PL_2002_Pierce_TAPL.pdf#page=173): 순수 단순 타입 계산의 정규화와 일반 재귀를 추가했을 때의 보장 범위.
- [TAPL 11.1–11.4](../../_Books/PL_2002_Pierce_TAPL.pdf#page=141): 기초 타입, Unit, 순차 실행, 타입 명시.
- TAPL 1, 8, 9, 10은 타입 시스템의 배경·기본 계산·구현에 대응한다.
- PLP 4.4–4.5, 7.1–7.2, PLAI Introduction to Types·Safety and Soundness, EOPL 7, CS4110 20–22는 지도의 보조 대응이다.

## 막힌점·다음확인

- [ ]
