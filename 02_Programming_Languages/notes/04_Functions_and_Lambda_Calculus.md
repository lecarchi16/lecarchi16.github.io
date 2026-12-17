---
title: "Functions and Lambda Calculus"
unit: 4
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec06_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec07_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec08_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec09_handout.pdf
---

# 04. Functions and Lambda Calculus

함수는 이름으로 찾는 정의에서 환경과 함께 전달되는 값으로 확장된다. 람다 계산은 변수·함수 추상화·적용만으로 이 구조를 드러내며, 데이터와 재귀도 함수의 조합으로 표현할 수 있다.

## 04.1 1차 함수

- 1차 함수(first-order function)는 함수 자체를 인자로 전달하거나 반환하는 값으로 다루지 않는다. F1VAE의 적용 구문은 계산된 함수 식 대신 함수 이름을 사용한다.
- 함수 환경 $\Lambda$는 이름을 `def x0(x1) = e2` 형태의 정의에 대응시킨다. 변수 환경 $\sigma$와 역할이 다르다.
- 인자는 호출자 환경에서 평가하고, 정적 스코프의 함수 본문은 매개변수만 담은 새 환경에서 평가한다.

$$
\dfrac{
\begin{gathered}
x_0\in\operatorname{dom}(\Lambda)\quad
\Lambda(x_0)=\text{def }x_0(x_1)=e_2\\
\sigma,\Lambda\vdash e_1\Rightarrow n_1\qquad
[x_1\mapsto n_1],\Lambda\vdash e_2\Rightarrow n_2
\end{gathered}
}{\sigma,\Lambda\vdash x_0(e_1)\Rightarrow n_2}
\quad(\text{App})
$$

- 호출자 환경을 본문에 전달하는 동적 스코프와의 차이는 [03.3 스코프](03_Names_and_Binding.md#03.3-스코프)에 있다.

(COSE212 Lec06)

## 04.2 일급 함수와 클로저

- FVAE는 함수를 변수에 담고 인자로 전달하거나 반환할 수 있는 일급 값으로 다룬다. 적용할 함수 위치에도 일반 식이 올 수 있다.
- 함수의 구문만 반환하면 본문이 사용하는 바깥 이름의 값을 잃는다. closure는 함수와 정의 시점 환경을 함께 저장한다.

$$
v::=n\mid\langle\lambda x.e,\sigma\rangle
$$

$$
\dfrac{}{\sigma\vdash\lambda x.e\Rightarrow
\langle\lambda x.e,\sigma\rangle}\quad(\text{Fun})
$$

$$
\dfrac{
\begin{gathered}
\sigma\vdash e_0\Rightarrow\langle\lambda x.e_2,\sigma'\rangle\\
\sigma\vdash e_1\Rightarrow v_1\qquad
\sigma'[x\mapsto v_1]\vdash e_2\Rightarrow v_2
\end{gathered}
}{\sigma\vdash e_0(e_1)\Rightarrow v_2}
\quad(\text{App})
$$

- 함수와 인자 식은 호출자 환경 $\sigma$에서 평가한다. 본문에는 closure의 환경 $\sigma'$를 확장해 전달한다.
- FVAE에서 `val`을 함수 정의·적용으로 바꾸면 FAE의 핵심 구문을 얻는다. 변환 규칙은 [01.5 Syntactic sugar](01_Syntax_and_Syntactic_Sugar.md#01.5-Syntactic-sugar)에 있다.

(COSE212 Lec07–08)

## 04.3 람다 계산

- 람다 계산(lambda calculus)의 식은 변수, 함수 추상화, 함수 적용으로 이루어진다. 함수 추상화는 매개변수를 바인딩하고 적용은 그 함수의 사용을 나타낸다.
- $\beta$ 축약은 함수의 본문에서 매개변수의 자유 사용을 인자로 치환한다. 어떤 위치를 언제 축약할지는 평가 전략이 정한다.
- 치환은 바인딩된 사용을 덮어쓰거나 인자의 자유 변수를 새로 포획하면 안 된다. 필요한 경우 바인딩 이름을 먼저 바꾸는 포획 방지 치환(capture-avoiding substitution)을 사용한다.
- 이름만 다르고 바인딩 구조가 같은 함수는 $\alpha$ 변환으로 연결된다. 이름 없는 표현은 [03.5](03_Names_and_Binding.md#03.5-이름-없는-표현)에 있다.

(COSE212 Lec08; TAPL 5.3)

## 04.4 Church 인코딩

- Church 인코딩은 데이터와 연산을 람다 식으로 표현한다. Church 수 $n$은 함수 $f$를 인자 $x$에 $n$번 적용하는 함수다.

$$
\begin{aligned}
\mathcal D[\![0]\!]&=\lambda f.\lambda x.x\\
\mathcal D[\![1]\!]&=\lambda f.\lambda x.f(x)\\
\mathcal D[\![2]\!]&=\lambda f.\lambda x.f(f(x))
\end{aligned}
$$

- 덧셈은 적용 횟수를 이어 붙이고, 곱셈은 반복 적용하는 함수를 다시 반복한다. 새로 도입하는 이름은 기존 자유 이름을 포획하지 않게 고른다.
- Church Boolean은 두 인자 중 하나를 선택하는 함수다.

$$
\mathcal D[\![\text{true}]\!]=\lambda t.\lambda f.t
\qquad
\mathcal D[\![\text{false}]\!]=\lambda t.\lambda f.f
$$

- 값의 표현과 평가 전략을 구분한다. 선택되지 않은 분기를 실제로 평가하지 않는 조건문을 구현하려면 인자 평가 방식도 함께 고려해야 한다.

(COSE212 Lec08)

## 04.5 재귀

- F1VAE에서는 함수 환경에서 자기 이름을 다시 찾는 호출로 재귀가 가능하다. 일급 함수의 지역 재귀에서는 함수가 자신을 찾을 환경을 함께 가져야 한다.
- FAE에서는 자기 적용과 함수 전달을 조합해 새 구문 없이 재귀를 표현할 수 있다. 수업의 `mkRec`은 함수 본문을 만드는 함수를 받아 자기 참조가 가능한 함수를 구성한다.
- 엄격 평가에서 자기 적용이 즉시 반복되지 않도록 함수 추상화로 계산을 미룬다. 수업은 이를 $\eta$ 확장과 Z combinator로 연결한다.
- 고정점(fixed point)은 함수에 다시 넣어도 같은 결과가 되는 대상이다. 재귀의 함수적 표현은 자기 정의를 다시 펼칠 수 있는 고정점 구조를 사용한다.
- RFAE는 재귀를 명시적인 구문으로 추가한다. 재귀 closure가 저장하는 환경에는 그 closure 자신의 이름이 포함된다.

$$
\dfrac{
\sigma'=\sigma[x_0\mapsto\langle\lambda x_1.e_2,\sigma'\rangle]
\qquad \sigma'\vdash e_3\Rightarrow v_3
}{\sigma\vdash\text{def }x_0(x_1)=e_2;\,e_3\Rightarrow v_3}
\quad(\text{Rec})
$$

- 자기 참조 환경을 엄격한 구현 언어에서 구성하는 문제와 수학적 관계를 정하는 문제는 다르다. 수업의 구현은 환경을 얻는 계산을 지연시킨다.

(COSE212 Lec09)

## 04.6 고차 함수

- 고차 함수(higher-order function)는 함수를 인자로 받거나 결과로 반환하는 함수다. 함수 값과 일반 데이터가 함께 프로그램의 입력·출력이 된다.
- 함수가 만드는 다른 함수의 동작은 포착한 환경에 따라 달라질 수 있다. 반환된 함수의 생존 범위와 함수가 정의된 호출의 종료를 구분한다.
- Scala의 `twice`·`addN`과 리스트의 `map`·`foldLeft`·`flatMap`은 [00.3 일급 함수](00_Scala_Basics.md#00.3-일급-함수)에 있다.
- 함수의 값 전달 자체와 call-by-name·call-by-need는 다른 축이다. 인자 평가 시점은 [07. Evaluation Strategies](07_Evaluation_Strategies.md)에서 정한다.

(COSE212 Lec01, Lec07; Hong & Ryu 4.1–4.4)

## 수업 정리

- [정리본/3_함수](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/3_함수.md)
- [강의정리본/03_함수](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/03_함수.md)

## 교재 대응

- [Hong & Ryu 8–10: 함수·closure·재귀](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=87)
- [TAPL 5, 7, 11.11: 람다 계산과 재귀](../../_Books/PL_2002_Pierce_TAPL.pdf#page=75)

## 막힌점·다음확인

- [ ]
