---
title: "Evaluation Strategies"
unit: 7
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/Programming_Languages/Scott Michael, Aldrich Jonathan - Programming Language Pragmatics, 5th Edition - 2025(2).pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec13_handout.pdf
---

# 07. Evaluation Strategies

평가 전략은 식의 모양이 같아도 어떤 계산을 언제 수행하는지를 달리 정한다. 지연된 식에는 그 식의 환경이 필요하며, 계산 결과를 저장하는지에 따라 반복 계산과 상태 효과가 달라진다.

## 07.1 Eager와 lazy

- eager 평가에서는 함수 본문에 들어가기 전에 인자를 계산한다. lazy 평가에서는 그 인자가 필요한 시점까지 계산을 미룬다.
- LFAE는 FAE의 구문을 유지하면서 인자 평가의 의미를 바꾼다. 함수 값뿐 아니라 아직 계산하지 않은 식을 담는 값 `ExprV`가 필요하다.
- 지연된 식은 식과 그 식이 나타난 호출자 환경의 쌍으로 저장한다. 함수의 정의 시점 환경과 지연 인자의 환경을 구분한다.

$$
v::=n\mid\langle\lambda x.e,\sigma\rangle
\mid\langle\langle e,\sigma\rangle\rangle
$$

- 실제 숫자가 필요한 산술 연산이나 closure가 필요한 함수 위치는 엄격한 문맥이다. 지연 값을 그냥 전달해도 되는 위치와 구분한다.

(COSE212 Lec13)

## 07.2 Call-by-name

- call-by-name은 지연된 계산을 필요할 때마다 다시 수행한다. 같은 매개변수가 여러 번 요구되면 같은 인자 식을 여러 번 평가할 수 있다.
- LFAE의 Id는 환경의 값을 그대로 반환한다. 그 값이 `ExprV`여도 조회 자체에서는 강제하지 않는다.
- 엄격화 판단 $v\Downarrow v'$는 지연 식을 포착한 환경에서 평가하고, 또 다른 지연 값이 나오면 실제 숫자나 closure가 나올 때까지 계속 강제한다.

$$
\dfrac{\sigma\vdash e\Rightarrow v\qquad v\Downarrow v'}
{\langle\langle e,\sigma\rangle\rangle\Downarrow v'}
\quad(\text{StrictExpr})
$$

- 함수 위치도 지연되어 있을 수 있으므로 App에서 엄격화가 필요하다. 인자는 평가하지 않고 현재 환경과 함께 포장한다.

$$
\dfrac{
\begin{gathered}
\sigma\vdash e_0\Rightarrow v_0\qquad
v_0\Downarrow\langle\lambda x.e_2,\sigma'\rangle\\
\sigma'[x\mapsto\langle\langle e_1,\sigma\rangle\rangle]\vdash e_2\Rightarrow v_2
\end{gathered}
}{\sigma\vdash e_0(e_1)\Rightarrow v_2}
\quad(\text{App})
$$

(COSE212 Lec13)

## 07.3 Call-by-need

- call-by-need는 지연된 계산을 처음 요구할 때 평가하고 그 결과를 저장한다. 같은 지연 값을 다시 강제하면 저장한 결과를 사용한다.
- 수업의 구현은 `ExprV`에 `Option[Value]` 형태의 저장 필드를 둔다. `None`은 아직 평가하지 않은 상태, `Some(v)`는 저장된 결과를 나타낸다.
- 저장은 같은 지연 값의 여러 사용이 공유해야 한다. 매번 새로운 지연 값을 만들면 이미 수행한 계산을 공유하지 못한다.
- 수업의 순수한 LFAE에서는 이 변경으로 불필요한 재평가를 피하면서 결과를 유지한다.

(COSE212 Lec13)

## 07.4 상태가 있을 때

- 순수한 계산에서는 같은 식과 환경을 다시 평가해도 같은 결과를 얻는다. 상태 변경이나 입출력이 있으면 평가 횟수도 관찰 가능한 동작이 된다.
- call-by-name은 사용할 때마다 상태를 다시 읽거나 바꿀 수 있다. call-by-need는 첫 계산 때의 결과를 저장하므로 이후 사용에서 같은 효과를 반복하지 않는다.
- 두 전략의 차이를 볼 때 결과값뿐 아니라 효과의 발생 횟수와 순서도 확인한다. 상태가 있는 언어의 메모리 전달은 [05.6 평가 순서](05_State_and_Memory.md#05.6-평가-순서)에 있다.

(COSE212 Lec13)

## 07.5 식의 평가 순서

- 순차 구문은 앞의 식을 수행한 뒤 다음 식으로 이동한다. 상태 효과가 있으면 이 순서가 의미의 일부다.
- 선택 구문은 조건을 계산한 뒤 선택한 분기를 실행한다. 모든 분기를 먼저 계산하는 일반 함수 적용과 구분한다.
- 단락 평가(short-circuit evaluation)는 앞의 값만으로 결과가 정해지면 나머지 피연산자를 평가하지 않는다. `false && e`와 `true || e`가 대표적인 경우다.
- 반복 구문은 조건이나 원소 집합에 따라 본문을 다시 수행한다. 재귀와 반복은 둘 다 계산을 반복하지만 제어 상태를 표현하는 방식이 다르다.
- 조건을 검사하는 위치, 다음 반복으로 가는 시점, 하위 식의 평가 순서는 구문 이름만으로 추정하지 않고 언어의 규칙을 따른다.

(COSE212 Lec13; PLP 6.3–6.5)

## 07.6 스트림

- 스트림(stream)은 필요한 부분을 순차적으로 드러내는 지연된 열이다. 뒤의 원소 계산을 미루면 개념상 무한한 열도 유한한 요구만큼 처리할 수 있다.
- 수업의 Scala `LazyList` 예는 첫 값과 다음 값을 만드는 함수를 이용해 자연수 열을 정의한다. 특정 위치를 요구하면 거기까지 필요한 원소만 계산한다.
- 이미 계산한 원소는 저장해 재사용한다. 무한한 열 전체가 먼저 메모리에 만들어지는 것은 아니다.
- 스트림에 함수를 적용해 다른 열을 만들 때도 각 원소를 요구하는 시점까지 계산을 미룰 수 있다.
- 지연이 언제 풀리는지와 결과를 공유하는지는 스트림 구현의 일부다. 지연 자료구조라는 이름만으로 모든 구현이 call-by-need라고 단정하지 않는다.

(COSE212 Lec13)

## 수업 정리

- [정리본/5_지연평가](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/5_지연평가.md)
- [강의정리본/05_지연평가](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/05_지연평가.md)

## 교재 대응

- [Hong & Ryu 14: 지연 평가와 call-by-need](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=157)
- [PLP 6.1–6.5, 11.5: 평가와 제어 구문](../../_Books/Programming_Languages/Scott%20Michael%2C%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics%2C%205th%20Edition%20-%202025%282%29.pdf#page=270)

## 막힌점·다음확인

- [ ]
