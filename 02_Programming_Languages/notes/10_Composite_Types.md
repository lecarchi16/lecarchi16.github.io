---
title: "Composite Types"
unit: 10
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../_Books/Programming_Languages/Scott Michael, Aldrich Jonathan - Programming Language Pragmatics, 5th Edition - 2025(2).pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec21_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec22_handout.pdf
---

# 10. Composite Types

복합 타입은 여러 값을 함께 담는 구조와 여러 경우 중 하나를 담는 구조를 구분한다. 생성자와 패턴 매칭은 값의 모양을 드러내고, 재귀 타입은 그 모양 안에 같은 자료형이 다시 나타나도록 한다.

## 10.1 곱 타입

- 곱 타입(product type)은 각 성분의 값을 함께 담는다. 쌍은 두 성분, 튜플은 여러 성분을 위치로 구분한다.
- $(\tau_1,\ldots,\tau_n)$의 값 $(v_1,\ldots,v_n)$에서 각 $v_i$는 대응하는 $\tau_i$의 값이다.
- 레코드(record)는 성분을 필드 이름으로 구분한다. 필드 조회는 레코드가 갖는 필드와 그 타입에 의존한다.
- 곱 타입 값의 구성과 분해를 구분한다. Scala의 튜플·case class 표현은 [00. Scala Basics](00_Scala_Basics.md)에 있다.

(COSE212 Lec21; TAPL 11.6–11.8)

## 10.2 합 타입

- 합 타입(sum type)은 서로 다른 경우 중 하나를 생성자로 표시해 담는다. 값에는 어느 경우인지 나타내는 태그와 그 경우의 데이터가 함께 있다.
- $x_1(\tau_1)+\cdots+x_n(\tau_n)$의 생성자 $x_i$는 $\tau_i$의 값을 받아 그 경우의 값 $x_i(v)$를 만든다.
- variant의 태그 덕분에 두 경우가 같은 종류의 내부 값을 담아도 구별할 수 있다. 단순히 값의 집합을 합치는 union 타입과 구분한다.
- 교집합·합집합 타입은 [13.4](13_Advanced_Type_Systems.md#13.4-교집합·합집합-타입)에 있다.

(COSE212 Lec21; TAPL 11.9–11.10)

## 10.3 대수적 자료형

- ATFAE는 TRFAE에 대수적 자료형과 패턴 매칭을 더한다. `enum` 정의는 타입 이름과 각 생성자가 받는 필드 타입들을 정한다.
- 생성자 자체의 값 `ConstrV`와 생성자를 실제 인자 값에 적용한 `VariantV`를 구분한다.
- TypeDef의 실행에서는 생성자 이름들을 환경에 추가하고 이어지는 본문을 평가한다. 타입 정보는 실행 시 값 계산에 직접 쓰이지 않는다.
- 정적 검사에서는 타입 이름의 정의와 생성자 타입이 필요하다. 타입의 정형성 판단 $\Gamma\vdash\tau$로 사용한 타입 이름과 하위 타입이 유효한지 확인한다.
- 생성자의 필드에 정의 중인 타입이 다시 나타나면 재귀 자료형을 만들 수 있다. 유한한 리스트나 트리 값을 그 구조로 표현한다.

(COSE212 Lec21–22)

## 10.4 패턴 매칭

- Match는 대상 식을 variant 값으로 평가한 뒤 그 생성자에 해당하는 경우를 고른다. 필드 값들을 패턴의 변수에 바인딩한 환경에서 선택한 본문을 평가한다.
- 실행 규칙은 먼저 일치한 경우를 선택한다. 수업의 타입 검사는 중복 경우·없는 생성자·누락된 생성자·필드 인자 수 불일치를 거부한다.
- 각 분기 본문은 그 생성자의 필드 타입으로 확장한 $\Gamma_i$에서 검사한다. 모든 분기의 결과 타입이 같은 $\tau$여야 한다.
- 대상 식의 타입이 $t$이고 그 타입의 생성자들이 $x_1,\ldots,x_n$이면, 각 분기의 변수 타입은 $\Gamma(t)$의 생성자 정보에서 가져온다.

$$
\dfrac{
\begin{gathered}
\Gamma\vdash e:t\\
\Gamma_i=\Gamma[x_{i,1}:\tau_{i,1},\ldots,x_{i,m_i}:\tau_{i,m_i}]
\quad(1\le i\le n)\\
\Gamma_1\vdash e_1:\tau\quad\cdots\quad\Gamma_n\vdash e_n:\tau
\end{gathered}
}{
\Gamma\vdash e\ \text{match}\ 
\{\text{case }x_i(x_{i,1},\ldots,x_{i,m_i})\Rightarrow e_i\}_{i=1}^{n}
:\tau
}\quad(\tau\text{-Match})
$$

- 위 표기에서는 $\Gamma(t)$에 각 $x_i$의 필드 타입이 주어져 있고 유효한 경우 목록을 검사했다고 전제한다. 빠짐없는 매칭은 런타임에 대응하는 경우가 없는 오류를 막는 조건이다.

(COSE212 Lec22)

## 10.5 리스트와 배열

- 리스트는 빈 경우 또는 머리 원소와 나머지 리스트로 재귀적으로 구성된다. ATFAE의 ADT로 이 구조와 리스트 연산을 표현할 수 있다.
- 배열(array)은 인덱스에서 원소로의 대응으로 볼 수 있다. 일반적인 배열은 같은 타입의 원소를 담으며, 레코드의 서로 다른 필드 타입과 구분된다.
- 문자열(string)은 문자의 열을 표현한다. 문자 하나의 리터럴과 문자열 리터럴의 구분, 가변 여부, 길이 표현은 언어마다 달라진다.
- 집합(set)은 같은 원소를 중복해서 세지 않는 순서 없는 모음이다. 합집합·교집합·차집합 같은 연산을 제공할 수 있다.
- 저장 공간 배치와 주소 계산의 구현은 [Compilers](../../Compilers/README.md)에 연결된다.

(COSE212 Lec21; PLP 8.2–8.4, 8.6)

## 10.6 재귀 타입

- 재귀 타입 $\mu X.T$의 한 단계 펼침은 $T$ 안의 $X$를 $\mu X.T$로 바꾼 타입이다.
- equi-recursive 방식은 재귀 타입과 그 펼침을 정의상 같은 타입으로 취급한다. 타입 검사기는 그 동치를 고려해야 한다.
- iso-recursive 방식은 두 타입을 구별하고 `fold`·`unfold`로 사이를 이동한다. `unfold`한 `fold` 값은 안쪽 값을 드러낸다.
- TAPL의 재귀 타입 메타이론에서는 무한 타입 구조를 다루기 위해 귀납적 정의와 공귀납적 정의를 구분한다.
- 단조 생성 함수의 최소 고정점은 귀납, 최대 고정점은 공귀납과 연결된다. 유한한 도출을 쌓는 논증과 자기 정당화 관계를 유지하는 논증의 차이를 확인한다.

(TAPL 20.2, 21.1–21.2)

## 10.7 ATFAE 타입 규칙을 전제별로 읽기

### enum과 match의 규칙

$$
\dfrac{
\begin{gathered}
\Gamma'=\Gamma[t=x_1(\tau_{1,1},\ldots,\tau_{1,m_1})+\cdots+x_n(\tau_{n,1},\ldots,\tau_{n,m_n})]\\
\text{①}\ t\notin\operatorname{dom}(\Gamma)\qquad
\text{②}\ \forall i,j.\ \Gamma'\vdash\tau_{i,j}\\
\Gamma'[x_1:(\tau_{1,1},\ldots,\tau_{1,m_1})\to t,\ \ldots,\ x_n:(\tau_{n,1},\ldots,\tau_{n,m_n})\to t]\vdash e:\tau\qquad
\text{③}\ \Gamma\vdash\tau
\end{gathered}
}{\Gamma\vdash\text{enum }t\ \{\text{case }x_1(\ldots);\ \ldots;\ \text{case }x_n(\ldots)\};\ e:\tau}
$$

$$
\dfrac{
\Gamma\vdash e:t\qquad
\text{④}\ \Gamma(t)=x_1(\tau_{1,1},\ldots)+\cdots+x_n(\tau_{n,1},\ldots)\qquad
\text{⑤}\ \forall i.\ \Gamma[x_{i,1}:\tau_{i,1},\ldots,x_{i,m_i}:\tau_{i,m_i}]\vdash e_i:\tau
}{\Gamma\vdash e\ \text{match}\ \{\text{case }x_1(x_{1,1},\ldots)\Rightarrow e_1;\ \ldots;\ \text{case }x_n(x_{n,1},\ldots)\Rightarrow e_n\}:\tau}
$$

### 전제마다 하는 일과 어기는 예

| 전제 | 하는 일 | 어기는 식 |
|---|---|---|
| ① $t\notin\operatorname{dom}(\Gamma)$ | 같은 타입 이름을 두 번 정의하지 못하게 한다 | `enum T { case A() }; enum T { case B() }; 0` |
| ② $\Gamma'\vdash\tau_{i,j}$ | 생성자 필드에 쓴 타입이 모두 정의된 타입인지 본다 | `enum T { case A(U) }; 0` (U가 없다) |
| ③ $\Gamma\vdash\tau$ | 전체 결과 타입이 enum **바깥**에서도 유효한지 본다 | `enum T { case A() }; A()` (결과 타입 T가 밖으로 샌다) |
| ④ $\Gamma(t)=\ldots$ | match의 case 목록이 그 타입의 생성자 목록과 맞는지 본다 | `enum T { case A() case B() }; A() match { case A() => 1 }` (B가 빠졌다) |
| ⑤ 모든 분기가 같은 $\tau$ | 분기 결과 타입을 하나로 맞춘다 | `enum T { case A() case B() }; A() match { case A() => 1 case B() => false }` |

- 표의 다섯 식은 모두 ATFAE 타입 검사기가 거부한다. 고치려면 각 행의 원인만 없애면 된다. 예를 들어 ③은 `A() match { case A() => 1 }`처럼 결과를 숫자로 바꾸면 통과하고 값은 1이다.
- ③이 필요한 이유: `T`는 enum 식 안에서만 정의된 이름이다. 결과 타입에 `T`가 남으면 바깥 환경에서는 무슨 타입인지 알 수 없다.

### ②가 $\Gamma$가 아니라 $\Gamma'$인 이유: 재귀 타입

$\Gamma'$에는 지금 정의 중인 $t$ 자신이 이미 들어 있다. 그래서 필드에 $t$를 다시 쓸 수 있다.

```scala
enum Nat { case Z() case S(Nat) }
S(S(Z())) match { case Z() => 0 case S(n) => 1 }   // 1: Number
```

- `case S(Nat)`의 필드 타입 `Nat`을 검사할 때 $\Gamma'\vdash\text{Nat}$이 성립한다.
- ②를 $\Gamma\vdash\tau_{i,j}$로 바꾸면 `Nat`은 아직 바깥 $\Gamma$에 없으므로 이 정의가 거부된다. 재귀 자료형(리스트, 트리, 자연수)을 하나도 만들 수 없게 된다.
- 반대로 ③은 일부러 바깥 $\Gamma$를 쓴다. 안쪽에서는 자기 이름이 필요하고, 결과는 밖에서 읽혀야 하기 때문이다.

## 수업 정리

- [강의정리본/08_대수적자료형](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/08_대수적자료형.md)

## 교재 대응

- [Hong & Ryu 21: 대수적 자료형](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=227)
- [TAPL 11.6–11.12, 20–21: 복합·재귀 타입](../../_Books/PL_2002_Pierce_TAPL.pdf#page=150)
- [PLP 8.1–8.4, 8.6: 자료 구조의 언어적 형태](../../_Books/Programming_Languages/Scott%20Michael%2C%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics%2C%205th%20Edition%20-%202025%282%29.pdf#page=402)

## 막힌점·다음확인

- [ ]
