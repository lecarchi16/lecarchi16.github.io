---
title: Scala Basics
unit: 0
status: draft
source:
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec00_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec01_handout.pdf
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
---

# 00. Scala Basics

Scala에서는 식의 결과를 값으로 다루고, 재귀적인 자료형을 `match`로 분해해 계산을 정의할 수 있다. 불변 자료구조, 함수 값, 패턴 매칭을 함께 쓰면 언어의 구문 구조와 그 구조를 처리하는 함수를 직접 대응시킬 수 있다.

## 00.1 언어 기본

### Scala와 실행 환경

- Scala는 JVM에서 실행되는 정적 타입 언어이며 객체 지향과 함수형 프로그래밍을 함께 지원한다.
- REPL은 입력한 식을 평가하고 결과와 타입을 보여 준다. 하나의 식을 확인하는 과정과 여러 정의를 묶은 프로그램의 실행을 구분한다.

(COSE212 Lec00–01)

### 기본 타입, 변수, 조건식

- 기본 타입에는 `Int`, `Double`, `Boolean`, `Char`, `String`, `Unit`이 있다. `Unit`의 값 `()`는 반환할 정보가 없음을 나타낸다.
- `val`은 이미 정한 바인딩에 다시 대입할 수 없고, `var`는 다시 대입할 수 있다.
- 타입 표기(type annotation)는 `val x: Int = 1`처럼 쓴다. `val y = 1`에서는 초기 식으로부터 `Int`를 추론한다.
- 연산과 함수 적용은 요구하는 타입을 만족해야 한다. `Boolean`을 요구하는 자리에 정수를 놓거나 인자 수를 다르게 주면 타입 검사에서 거부된다.

수업 예제의 메서드 정의와 호출:

```scala
def add(x: Int, y: Int): Int = x + y
add(1, 2)  // 1 + 2 == 3 : Int
add(5, 6)  // 5 + 6 == 11 : Int
```

- `if`는 결과를 갖는 식(expression)이다. 조건식의 결과를 산술식이나 함수의 반환식에 바로 넣을 수 있다.
- 식을 중괄호나 들여쓰기로 묶을 수 있으며, 블록의 마지막 식이 그 블록의 결과가 된다.

```scala
def abs(x: Int): Int = if (x < 0) -x else x
```

타입 검사의 규칙과 보장은 [09. Type Systems](09_Type_Systems.md#09.3-타입-검사)에서 다룬다. (COSE212 Lec01)

### 리스트

- `List[T]`는 `T` 타입의 원소를 순서대로 담는 불변 자료구조다. `Nil`은 빈 리스트이고 `x :: xs`는 머리 `x`와 나머지 `xs`로 이루어진 리스트다.
- `5 :: list`는 `list`를 바꾸지 않고 새 머리를 붙인 리스트를 만든다. 기존 부분을 수정할 수 없으므로 여러 리스트가 그 부분을 공유할 수 있다.
- `Nil`과 `x :: xs`에 대한 패턴 매칭으로 빈 경우와 원소가 있는 경우를 나눌 수 있다.

(COSE212 Lec01)

### 튜플, Map, Set

- 순서쌍(tuple) `(T, U)`는 서로 다른 타입일 수도 있는 두 값을 묶는다. `val (x, y) = pair`로 성분을 분해한다.
- `a -> b`도 순서쌍을 만드는 표기다. `Map[K, V]`의 항목을 작성할 때 이 표기를 쓴다.
- 불변 `Map`의 `+`와 `-`는 항목을 추가·갱신하거나 제거한 새 대응을 반환한다. 원래 `Map`은 유지된다.
- `map.get(k)`의 결과는 `Option[V]`이므로 키가 없는 경우가 반환 타입에 드러난다.

```scala
val map: Map[String, Int] = Map("a" -> 1, "b" -> 2)
```

```scala
map + ("c" -> 3) // Map("a" -> 1, "b" -> 2, "c" -> 3) : Map[String, Int]
map - "a"
// Map("b" -> 2) : Map[String, Int]
map.get("a")
// Some(1) : Option[Int]
map.get("c")
// None : Option[Int]
```

- `Set[T]`는 중복 없는 원소들을 담는다. `contains`는 원소 포함 여부, `++`는 합집합, `intersect`는 교집합을 계산한다.
- 언어의 이름을 값에 대응시키는 환경의 의미는 [03. Names and Binding의 단원 지도](../README.md#단원-구조)로 연결된다.

(COSE212 Lec01)

## 00.2 불변성과 재귀

### 불변 값과 순수 함수

- 순수 함수(pure function)는 같은 입력에 같은 결과를 내며 외부 상태 변화에 의존하지 않는다.
- 수업의 Scala 구현은 불변 값과 재귀를 중심으로 구성한다. `var`, `while`, `null` 대신 불변 자료구조와 `Option`을 사용한다.

(COSE212 Lec01)

### 재귀

- 재귀 함수는 입력을 작은 입력으로 바꾸어 자신을 호출하고, 기저 사례(base case)에서 호출을 끝낸다.
- 조건식은 기저 사례와 재귀 사례를 선택한다. 가변 누적 변수를 갱신하는 반복과 달리 각 호출의 입력과 반환값으로 계산을 표현한다.

```scala
def sum(n: Int): Int =
  if (n < 1) 0
  else sum(n - 1) + n
```

- 이 정의에서는 재귀 호출이 반환한 뒤 덧셈이 남는다. 꼬리 호출 최적화와 호출에 필요한 메모리는 [06. Memory Management의 단원 지도](../README.md#단원-구조)로 연결된다.
- 대상 언어에서 재귀 자체를 어떻게 제공하는지는 [04. Functions and Lambda Calculus의 단원 지도](../README.md#단원-구조)로 연결된다.

(COSE212 Lec01)

### 꼬리 호출 최적화

- 꼬리 호출(tail call)은 함수의 마지막 동작이 다른 함수를 호출하는 경우다. 호출 뒤에 수행할 계산이 없으므로 호출자의 지역 정보를 유지할 필요가 없어진다.
- 꼬리 호출 최적화(tail call optimization)는 이 성질을 이용해 호출자의 실행 공간이 계속 쌓이는 것을 막는다. 중간 결과를 추가 매개변수로 전달하면 반환 뒤의 계산을 다음 호출에 넘길 수 있다.
- 교재에서 설명하는 Scala의 최적화는 자기 자신을 마지막에 호출하는 꼬리 재귀(tail recursion)에 적용된다. 서로 다른 함수 사이의 일반적인 꼬리 호출까지 모두 최적화한다고 가정하지 않는다.
- `@tailrec` 표기는 해당 정의가 꼬리 재귀로 최적화될 수 있는지 컴파일러가 검사하게 한다. 꼬리 재귀가 아닌 정의에 붙이면 컴파일 오류가 난다.
- 호출 공간의 문제와 정수 오버플로는 별개다. 교재의 누적 factorial 예에서는 꼬리 재귀로 호출 공간을 줄인 뒤에도 `Int`의 범위를 넘는 결과를 위해 `BigInt`를 사용한다.

호출 공간과 메모리 관리의 구체적인 동작은 [06. Memory Management의 단원 지도](../README.md#단원-구조)에 연결된다. (Hong & Ryu 3.3)

## 00.3 일급 함수

### 익명 함수와 함수 전달

- 함수는 변수에 저장하고, 인자로 전달하고, 결과로 반환할 수 있는 일급 값(first-class value)이다.
- `Int => Int`는 정수를 받아 정수를 반환하는 함수 타입이다. `(x: Int) => x + 1`은 이름 없이 함수 값을 만드는 식이다.
- 기대하는 함수 타입이 주어지면 매개변수 타입을 생략할 수 있다. `_ + 1`처럼 인자를 생략한 표현도 수업 예제에 쓰인다.

```scala
val inc: Int => Int = (x: Int) => x + 1
```

```scala
// A method `twice` that applies the function `f` twice to `x`
def twice(f: Int => Int, x: Int): Int = f(f(x))
twice(inc, 5)  // inc(inc(5)) = 5 + 1 + 1 = 7 : Int
```

### closure

- closure는 정의될 때 바깥 이름의 값을 담은 환경을 함께 포착하는 함수 값이다. 반환된 함수가 바깥 매개변수를 사용하는 경우에도 그 정의 시점의 값을 참조한다.
- 아래의 `addN(2)`가 반환한 함수는 `n = 2`를 포착한다. `addN(7)`이 반환한 함수는 같은 본문을 사용해도 다른 `n`을 포착한다.

```scala
// A function `addN` returns a function that adds `n`
val addN = (n: Int) => (x: Int) => x + n
val add2 = addN(2)  // add2: Int => Int
add2(3)  // 3 + 2 = 5 : Int
addN(7)(5)  // 5 + 7 = 12 : Int
twice(add2, 5)  // 5 + 2 + 2 = 9 : Int
twice(addN(7), 5)  // 5 + 7 + 7 = 19: Int
```

대상 언어에서 closure를 값으로 표현하고 적용하는 규칙은 [04. Functions and Lambda Calculus의 단원 지도](../README.md#단원-구조)에 연결된다. (COSE212 Lec01; Hong & Ryu 4.3)

### 함수와 리스트

```scala
// Filter odd integers and double them in the list
def filterOddAndDouble(list: List[Int]): List[Int] = list match
  case Nil => Nil
  case x :: xs if x % 2 == 1 => x * 2 :: filterOddAndDouble(xs)
  case _ :: xs => filterOddAndDouble(xs)
```

- `map`은 각 원소를 변환하고, `filter`는 조건을 만족하는 원소만 남긴다.
- `foldLeft`는 초기값에서 시작해 왼쪽부터 누적값을 계산한다. `flatMap`은 각 원소를 리스트로 변환한 뒤 결과들을 이어 붙인다.

```scala
val list: List[Int] = List(3, 1, 2, 4)
```

```scala
list.map(_ * 2)  // List(6, 2, 4, 8) : List[Int]
list.filter(_ % 2 == 1)  // List(3, 1) : List[Int]
list.foldLeft(0)(_ + _)  // 0 + 3 + 1 + 2 + 4 = 10 : Int
```

(COSE212 Lec01)

### for 표현

- `for`는 원소 선택, 조건에 따른 필터링, 결과 생성을 함께 표현한다. `yield` 뒤의 식이 각 결과 원소를 정한다.
- 수업 예제는 두 리스트에서 원소를 하나씩 골라 합이 짝수인 경우의 곱을 만든다.

```scala
val xlist = List(1, 2, 3)
val ylist = List(4, 5, 6)
```

```scala
for {
  x <- xlist
  y <- ylist
  if (x + y) % 2 == 0
} yield x * y
// List(5, 8, 12, 15) : List[Int]
```

- `map`, `flatMap`, 조건 필터링으로 표현을 바꾸는 원리는 [01.5 Syntactic sugar](01_Syntax_and_Syntactic_Sugar.md#01.5-Syntactic-sugar)에 연결된다.

(COSE212 Lec01)

## 00.4 대수적 자료형과 패턴 매칭

### 대수적 자료형

- `enum`은 하나의 타입에 여러 생성자를 둔다. 생성자의 인자가 같은 자료형을 다시 포함하면 재귀적인 구조를 표현할 수 있다.

```scala
// An ADT for natural numbers
enum Nat:
  case Z // Zero
  case S(n: Nat) // Successor of a natural number
```

- `Nat`의 값은 `Z` 또는 다른 `Nat`을 담은 `S(n)`이다. 생성자는 값을 만들고, 패턴은 그 값을 분해한다.
- 구문 트리를 Scala 자료형으로 표현하는 예는 [01. Syntax and Syntactic Sugar](01_Syntax_and_Syntactic_Sugar.md#01.2-추상-구문)에 있다.
- 대상 언어의 곱·합·대수적 자료형에 대한 타입 규칙은 [10. Composite Types의 단원 지도](../README.md#단원-구조)로 연결된다.

(COSE212 Lec01)

### 패턴 종류

- `match`는 값을 패턴과 대조하며, 일치하는 `case`의 식을 계산한다. 생성자의 각 성분은 패턴에 쓴 이름으로 꺼낸다.
- `_`는 해당 성분을 사용하지 않는 패턴이다. `if` 가드(guard)는 구조가 일치한 뒤 만족해야 할 조건을 더한다.
- 중첩 패턴으로 여러 생성자를 한 번에 분해할 수 있다. 포괄적인 패턴을 앞에 놓으면 뒤의 더 구체적인 경우에 도달하지 못할 수 있다.

- 상수 패턴은 정수·문자열 등의 리터럴 값과 같은지 검사한다. `|`로 연결한 대안 패턴은 그중 하나와 일치하면 같은 결과 식을 사용한다.
- `이름 @ 패턴`은 패턴과 일치한 값 전체를 이름에 연결한다. 중첩된 성분을 꺼내는 동시에 그 부분의 값 자체도 사용할 수 있다.
- `이름: 타입` 형태의 타입 패턴은 값이 해당 타입에 속하는지 검사한다. JVM의 타입 소거 때문에 다형 타입의 타입 인자까지 검사할 수 있다고 가정하지 않는다.
- 순서쌍 패턴은 각 성분을 내부 패턴과 대조한다. backtick으로 감싼 이름은 새 변수를 정의하는 대신 바깥에서 정의한 이름의 값과 비교한다.

(Hong & Ryu 5.3.1–5.3.8)

```scala
import Nat.* // Import constructors `Z` and `S` for variants of `Nat`
```

```scala
// A recursive method checks whether a natural number is even
def isEven(x: Nat): Boolean = x match
  case Z => true
  case S(S(y)) => isEven(y) // nested pattern matching
  case _ => false
```

- 자료형의 각 생성자가 처리해야 할 경우를 정하고, 각 `case`가 그 경우의 계산을 정한다. 재귀 필드는 재귀 호출로 처리한다.

(COSE212 Lec01)

### Option과 값의 부재

- `Option[T]`는 값이 있는 경우 `Some(x)`와 없는 경우 `None`을 구분한다. 값의 부재를 결과 자료형의 한 경우로 표현한다.
- `map`은 값이 있을 때만 변환하고 `None`을 그대로 유지한다.
- `getOrElse`는 값이 없을 때 쓸 기본값을 받는다. `fold`는 값이 없는 경우의 결과와 값이 있는 경우의 계산을 함께 받는다.

```scala
val some: Option[Int] = Some(42)
val none: Option[Int] = None
```

```scala
some.map(_ + 1)  // Some(43) : Option[Int]
none.map(_ + 1)  // None : Option[Int]
some.getOrElse(7)  // 42 : Int
none.getOrElse(7)  // 7 : Int
some.fold(7)(_ * 2) // 42 * 2 = 84 : Int
none.fold(7)(_ * 2) // 7 : Int
```

(COSE212 Lec01)

## 00.5 클래스와 빌드

### 클래스와 객체

- 클래스(class)는 같은 구조의 객체를 만들기 위한 정의다. 객체(object)는 필드에 값을 담고 관련 메서드를 제공하는 값이다.
- 교재의 `object Hello` 정의에는 JVM 프로그램의 진입점인 `main` 메서드를 둔다. 객체의 필드·메서드 접근과 프로그램의 진입점 정의를 구분한다.
- `case object`는 하나의 객체로 나타내는 경우에 쓴다. 교재의 `Nil`은 실행 중 한 번만 만들어지는 같은 객체로 모든 빈 리스트를 나타낸다.

(Hong & Ryu 2.3.7, 2.5, 5.1)

- `case class`는 이름과 여러 필드를 갖는 값을 정의한다. 타입 이름과 생성자 이름은 역할이 다르며, 같은 이름을 쓸 수 있다.
- 필드는 기본적으로 불변이다. 필드가 다른 값이 필요하면 새 값을 구성한다.

```scala
case class Point(x: Int, y: Int, color: String):
  // A method that returns a new point moved by (dx, dy)
  def move(dx: Int, dy: Int): Point = Point(x + dx, y + dy, color)
```

(COSE212 Lec01)

### 인터프리터와 컴파일러

- 인터프리터(interpreter)는 입력받은 원본 코드를 실행하는 프로그램이다. 교재의 Scala 실행 예에서는 파일에 저장한 원본 코드를 입력으로 받는다.
- 컴파일러(compiler)는 원본 코드를 다른 언어의 코드로 변환한다. Scala 컴파일러의 출력은 JVM에서 실행할 수 있는 Java bytecode다.
- 컴파일 단계의 오류는 변환 중에 보고되며, 실행 시간 오류는 프로그램을 실행하는 동안 발생한다. 소스가 바뀌면 실행할 bytecode도 다시 생성해야 한다.
- 대상 언어의 AST를 실행하는 Scala 함수와 Scala 프로그램 자체의 실행 도구를 구분한다. 전자의 의미 규칙은 [02. Semantics의 단원 지도](../README.md#단원-구조), 컴파일 과정의 내부 구성은 [Compilers](../../Compilers/README.md)에 연결된다.

(Hong & Ryu 2.4–2.5)

### sbt

- sbt는 Scala 프로젝트의 빌드 도구다. 여러 원본 파일의 의존 관계와 외부 라이브러리를 관리하고 컴파일·실행·테스트를 묶는다.
- `build.sbt`에는 프로젝트의 Scala 버전과 사용하는 라이브러리 등의 설정을 둔다.
- 교재의 프로젝트 구조에서 `src/main/scala`는 프로그램 원본, `src/test/scala`는 테스트 원본을 담는다.
- sbt의 `compile`은 컴파일, `run`은 실행, `test`는 테스트를 수행한다. `run`과 `test`는 필요하면 먼저 다시 컴파일하며, `exit`는 sbt 실행을 끝낸다.

(Hong & Ryu 2.6)

## 수업 정리

- [정리본: 0_Scala](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/0_Scala.md)
- [강의정리본: 00_Scala](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/00_Scala.md)

## 교재 대응

- [Hong & Ryu: Scala](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=11): 2장 Introduction to Scala, 3장 Immutability, 4장 Functions, 5장 Pattern Matching.

- 2.3.7–2.6은 클래스·객체와 실행·빌드, 3.3은 꼬리 호출 최적화, 4.3은 closure에 대응한다.
- 5.1과 5.3은 자료형을 구성하는 생성자·객체와 Scala 패턴 종류에 대응한다.

## 막힌점·다음확인

- [ ]
