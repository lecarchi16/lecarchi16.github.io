---
title: Syntax and Syntactic Sugar
unit: 1
status: draft
source:
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec02_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec08_handout.pdf
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/Programming_Languages/Scott Michael, Aldrich Jonathan - Programming Language Pragmatics, 5th Edition - 2025(2).pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
---

# 01. Syntax and Syntactic Sugar

구문(syntax)은 프로그램의 표기와 구조를 정한다. 구체 구문은 유효한 문자열을, 추상 구문은 계산에 필요한 구조를 나타내며, syntactic sugar는 기존 구조로 변환할 수 있는 표현을 더한다. 파싱과 desugaring을 구분하면 표기 방식의 변화와 언어의 핵심 구조 변화를 따로 볼 수 있다.

## 01.1 구체 구문

- 구체 구문(concrete syntax)은 어떤 문자열이 프로그램인지를 정한다. 키워드, 연산자, 괄호 같은 표면의 요소도 여기에 포함된다.
- 문법의 단말 기호(terminal)는 실제 문자열이고, 비단말 기호(nonterminal)는 문법이 정의하는 문자열 부류다.
- 수업의 확장 BNF(EBNF)는 단말을 따옴표로, 비단말을 `<expr>`처럼 적는다. `?`는 선택, `*`는 0회 이상 반복, `+`는 1회 이상 반복이다.

수업 AE의 정수와 식에 대한 문법:

```bnf
<digit> ::= "0" | "1" | "2" | "3" | "4" | "5" | "6" | "7" | "8" | "9"
<number> ::= "-"? <digit>+
```

```bnf
<expr> ::= <number>
         | <expr> "+" <expr>
         | <expr> "*" <expr>
         | "(" <expr> ")"
```

- 이 문법에서 `-42`와 `0012`는 모두 정수 표기로 허용된다. 선행 0을 금지하는 조건은 위 규칙에 없다.
- AE는 정수와 덧셈·곱셈으로 식을 구성한다. `*`가 숫자 반복을 뜻하는 EBNF 표기인지 실제 곱셈 기호인지는 따옴표로 구분한다.

(COSE212 Lec02)

### 모호성, 우선순위, 결합성

- 위 문법만으로는 `1 + 2 * 3`의 묶임을 하나로 정할 수 없다. 하나의 문자열에 서로 다른 구문 구조가 가능하면 모호성(ambiguity)이 생긴다.
- AE에서는 곱셈이 덧셈보다 높은 우선순위(precedence)를 갖는다. 따라서 `1 + 2 * 3`은 `1 + (2 * 3)`으로 묶인다.
- 덧셈과 곱셈은 왼쪽 결합(left-associative)이다. `1 + 2 + 3`은 `(1 + 2) + 3`으로 묶인다.
- 괄호는 기본 묶임을 바꿀 수 있다. `(1 + 2) * 3`과 `1 + 2 * 3`은 서로 다른 구조다.

(COSE212 Lec02)

### 정규식과 문법

- 수업의 숫자 파서는 정규식(regular expression) `-?[0-9]+`로 정수 표기를 인식한다.
- 문맥 무관 문법(context-free grammar)은 파싱과 구문 트리 구성의 출발점이 된다. 정규식·문법의 형식 정의와 표현력은 [Theory of Computation](../../../Theory_Math/Theory_of_Computation/README.md)에 연결된다.

(COSE212 Lec03; PLP 4.1)

## 01.2 추상 구문

- 추상 구문(abstract syntax)은 표현의 본질적 구성 요소만 남긴다. 추상 구문 트리(AST)는 구성 요소를 노드로, 하위 식을 자식으로 표현한다.
- AE의 노드는 정수 `Num`, 덧셈 `Add`, 곱셈 `Mul`이다. 괄호는 묶임을 결정한 뒤 별도의 노드로 남지 않는다.
- 수업의 정수는 수학적 정수이며 Scala 표현은 `BigInt`다. 구체 구문의 숫자 문자열과 AST에 저장되는 정숫값을 구분한다.

$$
\begin{aligned}
n &\in \mathbb{Z} &&(\text{BigInt})\\
e &::= n &&(\text{Num})\\
  &\mid e+e &&(\text{Add})\\
  &\mid e*e &&(\text{Mul})
\end{aligned}
$$

- 서로 다른 문자열이 같은 AST가 될 수도 있다. `1+2*3`과 `1+(2*3)`은 같은 묶임을 표현한다.
- 하나의 AST를 중위·전위 표기 등 여러 구체 구문으로 표현할 수도 있다. 표기만 달라지는 경우와 묶임 자체가 달라지는 경우를 구분한다.

Scala에서는 생성자마다 하위 식을 필드로 두어 이 구조를 표현한다. Scala의 자료형과 패턴 매칭 문법은 [00.4 대수적 자료형과 패턴 매칭](00_Scala_Basics.md#00.4-대수적-자료형과-패턴-매칭)에 있다. (COSE212 Lec02–03; Hong & Ryu 6.2; TAPL 3.2)

## 01.3 파싱

- 파싱(parsing)은 구체 구문의 문자열에서 AST를 구성하는 과정이다. 구문이 잘못된 문자열의 거부와 유효한 문자열의 구조 결정을 함께 맡는다.
- 파서는 공백·괄호·숫자 표기의 세부를 처리하면서 우선순위와 결합성을 반영한다. AST를 사용하는 계산은 그 결과 구조에서 시작한다.
- 수업의 parser combinator에서 작은 파서는 입력 문자열을 읽어 결과와 남은 문자열을 반환한다. 순차 결합, 선택, 결과 변환으로 더 큰 파서를 구성한다.
- AE 파서의 덧셈 단계는 곱셈 단계를 하위에 둔다. 곱셈 단계는 숫자나 괄호식을 하위에 두어 곱셈이 먼저 묶이도록 한다.
- 파싱은 식의 결과를 계산하지 않는다. AST의 실행 규칙과 interpreter는 [02. Semantics의 단원 지도](../README.md#단원-구조)로 연결된다.

컴파일러의 구문 분석 구현은 [Compilers](../../Compilers/README.md), 형식 언어·문법·오토마타 이론은 [Theory of Computation](../../../Theory_Math/Theory_of_Computation/README.md)에 연결된다. (COSE212 Lec03; Hong & Ryu 6.3)

## 01.4 구문 트리의 구성

### AE의 노드 구성

- `(1+2)*3`의 구조는 `Mul(Add(Num(1), Num(2)), Num(3))`이다.
- `1+2*3`의 구조는 `Add(Num(1), Mul(Num(2), Num(3)))`이다.

(COSE212 Lec02–03)

### 구문 트리에서 AST로

- 파싱에 쓰는 구문 트리에는 `expr`·`term`·`factor` 같은 문법상의 단계와 괄호가 나타날 수 있다. AST를 만들 때는 의미 처리에 필요하지 않은 문법상의 단계를 걷어 낸다.
- 연산은 내부 노드가 되고 피연산자에 해당하는 하위 AST는 그 자식이 된다. 괄호는 노드로 남기는 대신 자식들을 어떻게 묶을지 결정하는 데 쓰인다.

(PLP 4.1)

### AST 조각의 결합

- 동작 루틴(action routine)은 문법의 특정 부분을 인식했을 때 실행하는 함수다. 인식한 부분에 해당하는 AST 조각을 구성해 반환할 수 있다.
- 부모 구문을 처리할 때는 하위 구문에서 받은 AST 조각들을 결합한다. 정수는 `Num`으로, 덧셈·곱셈은 두 하위 식을 담는 `Add`·`Mul`로 구성하는 식이다.
- 이 방식은 완성된 구문 트리를 만든 뒤 변환하는 대신, 파싱하는 동안 AST를 점진적으로 만들 수 있다.

(PLP 4.2; COSE212 Lec03)

### 속성 문법

- 속성 문법(attribute grammar)은 문법의 각 구성 요소에 속성을 붙여 그 구성 요소의 의미 정보를 연결하는 방식이다.
- PLP는 AST를 만드는 동작 루틴의 생각을 속성 문법으로 일반화한다. AST 조각의 구성뿐 아니라 구문 요소에 관한 의미 정보를 다루는 관점으로 확장된다.
- 속성 규칙은 구문 트리나 AST를 순회하면서 평가할 수 있다. 문법이 정하는 구조와 그 구조에 연결해 계산할 정보를 구분한다.

속성 평가 순서와 파서 내부의 구현은 [Compilers](../../Compilers/README.md)에 연결된다. (PLP 4.6)

## 01.5 Syntactic sugar

- syntactic sugar는 기존 구문 요소의 조합으로 표현할 수 있는 구문이다. desugaring은 그 표현을 기존 구문으로 바꾸는 변환이다.
- 표면 언어에서 sugar를 허용해도, 핵심 언어에는 별도의 실행 규칙을 추가하지 않고 기존 규칙을 사용할 수 있다.
- 수업의 FVAE에서 `val x = e1; e2`는 함수를 만들고 적용하는 표현으로 바꿀 수 있다. 이 변환으로 `val`을 제거한 핵심 언어가 FAE다.

$$
\mathcal{D}[\![\text{val }x=e_1;\,e_2]\!]
= (\lambda x.\mathcal{D}[\![e_2]\!])(\mathcal{D}[\![e_1]\!])
$$

- 초기 식과 본문에도 sugar가 있을 수 있으므로 둘 다 재귀적으로 변환한다. 덧셈처럼 sugar가 아닌 노드에서도 자식으로 변환을 전파한다.

$$
\begin{aligned}
\mathcal{D}[\![n]\!] &= n\\
\mathcal{D}[\![x]\!] &= x\\
\mathcal{D}[\![e_1+e_2]\!] &= \mathcal{D}[\![e_1]\!]+\mathcal{D}[\![e_2]\!]\\
\mathcal{D}[\![e_1*e_2]\!] &= \mathcal{D}[\![e_1]\!]*\mathcal{D}[\![e_2]\!]\\
\mathcal{D}[\![\lambda x.e]\!] &= \lambda x.\mathcal{D}[\![e]\!]\\
\mathcal{D}[\![e_1(e_2)]\!] &= \mathcal{D}[\![e_1]\!](\mathcal{D}[\![e_2]\!])
\end{aligned}
$$

수업의 변환 예:

```scala
val expr: Expr = Expr("val x = 1; 2 + (val y = 3; x * y)")
desugar(expr) == Expr("(x => 2 + (y => x * y)(3))(1)")
```

- 바깥 `val`만 바꾸면 덧셈 안의 `val y`가 남는다. 모든 하위 식을 변환하면 결과는 FAE의 구문만으로 이루어진다.
- 함수 정의·적용의 실행과 closure는 [04. Functions and Lambda Calculus의 단원 지도](../README.md#단원-구조)로 연결된다.
- Scala의 `for`도 중첩된 `map`, `flatMap`, 조건 필터링의 조합으로 표현할 수 있다. 해당 Scala 표현은 [00.3 일급 함수의 for 표현](00_Scala_Basics.md#00.3-일급-함수)에 있다.
- 파싱과 desugaring은 개념상 다른 변환이지만 구현에서는 함께 수행할 수 있다. 수업의 파서는 `val` 표기를 읽을 때부터 이를 제거한 AST를 만들 수 있다.

(COSE212 강의정리본 03_함수, Syntactic Sugar 절; Hong & Ryu 6.5, 9.4)

## 01.6 매크로

- 매크로(macro)는 사용자가 정의하는 구문 확장이다. 사용 지점의 표기를 기존 표현으로 확장한다는 점에서 사용자가 정의한 syntactic sugar로 볼 수 있다.
- 함수는 호출 시 인자를 전달해 실행하지만 매크로는 구문을 변환한다. 구문 확장 결과에 따라 인자 표현이 여러 번 나타나거나 일부 표현이 실행되지 않을 수 있다.
- C의 텍스트 치환 매크로에서는 괄호가 없으면 연산자 우선순위가 달라질 수 있다. 치환된 인자와 매크로 내부 이름 사이에 의도하지 않은 이름 포획(variable capture)도 생길 수 있다.
- 인자 표현을 여러 곳에 복제하면 부수 효과도 반복될 수 있다. 구문을 바꾸는 것만으로 함수 호출과 같은 평가 횟수가 보장되지는 않는다.
- 위생적 매크로(hygienic macro)는 구조에 맞게 구문을 다루고 필요한 이름을 구별해 의도하지 않은 포획을 막는다. 이름 포획 방지와 인자 평가 횟수 보장은 서로 다른 문제다.

이름의 바인딩 규칙 자체는 [03. Names and Binding의 단원 지도](../README.md#단원-구조)로 연결된다. (Hong & Ryu 6.5; PLP 3.7)

## 수업 정리

- [정리본: 1_구문과_의미론](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/1_구문과_의미론.md)
- [강의정리본: 01_구문과_의미론](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/01_구문과_의미론.md)
- [정리본: 3_함수, Syntactic sugar 절](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/3_함수.md#10.-Syntactic-sugar)
- [강의정리본: 03_함수, syntactic sugar](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/03_함수.md#Lec08_handout)

## 교재 대응

- [Hong & Ryu](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=64): 6.1 구체 구문, 6.2 추상 구문, 6.3 파싱, 6.5 syntactic sugar, 9.4 함수 언어의 syntactic sugar.
- Hong & Ryu의 AE는 덧셈·뺄셈을 사용한다. 위 구문과 생성자 표기는 덧셈·곱셈을 사용하는 COSE212의 AE를 따른다.
- [TAPL 3.2](../../_Books/PL_2002_Pierce_TAPL.pdf#page=50): 항의 집합을 문법·추론 규칙·단계별 집합 구성으로 정의하는 방식.
- [PLP 3.7](../../_Books/Programming_Languages/Scott%20Michael,%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics,%205th%20Edition%20-%202025%282%29.pdf#page=191): 매크로 확장, 텍스트 치환의 문제, hygienic macro.
- [PLP 4.1–4.2](../../_Books/Programming_Languages/Scott%20Michael,%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics,%205th%20Edition%20-%202025%282%29.pdf#page=211): 구문 트리의 단순화와 동작 루틴을 이용한 AST 구성.
- [PLP 4.6](../../_Books/Programming_Languages/Scott%20Michael,%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics,%205th%20Edition%20-%202025%282%29.pdf#page=251): 구문 요소에 의미 정보를 연결하는 속성 문법.
- PLP 2.1, PLAI Parsing·Syntactic Sugar, EOPL 1장은 지도의 보조 대응이다.

## 막힌점·다음확인

- [ ]
