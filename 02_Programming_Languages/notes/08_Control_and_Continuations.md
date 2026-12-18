---
title: "Control and Continuations"
unit: 8
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../_Books/Programming_Languages/Scott Michael, Aldrich Jonathan - Programming Language Pragmatics, 5th Edition - 2025(2).pdf
- ../../_Books/Programming_Languages/PLAI_3rd_Krishnamurthi.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec14_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec15_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec16_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec17_handout.pdf
---

# 08. Control and Continuations

지속(continuation)은 현재 계산의 결과를 받은 뒤 수행할 나머지 계산이다. 이를 함수나 자료구조로 명시하면 일반적인 반환, 비지역 탈출, 중단과 재개를 같은 제어 흐름의 관점에서 비교할 수 있다.

## 08.1 지속

- 한 식의 현재 부분을 평가할 때 그 결과를 기다리는 주변 계산이 지속이다. 현재 부분이 어디인지에 따라 같은 전체 식에서도 지속은 달라진다.
- 지속을 함수로 표현하면 현재 결과를 인자로 받고 나머지 계산을 수행한다. 전체 계산이 끝난 위치의 지속은 결과를 그대로 돌려주는 함수로 표현할 수 있다.
- direct style에서는 남은 계산이 구현 언어의 호출 구조에 암묵적으로 들어 있다. 이를 명시적으로 드러내는 것이 CPS의 출발점이다.
- 평가 문맥과 실행 단계의 관계는 [02.5 Evaluation context](02_Semantics.md#02.5-Evaluation-context)에 있다.

(COSE212 Lec14)

## 08.2 CPS

- CPS(continuation-passing style)는 지속을 명시적인 매개변수로 전달하고 결과를 그 지속에 넘기는 방식이다.
- 함수 호출 뒤에 수행할 연산은 새 지속의 본문으로 옮긴다. 호출자는 결과가 원래 호출 위치로 돌아오기를 기다리는 대신 다음 계산을 전달한다.
- 수업의 CPS 변환에서는 함수 호출이 꼬리 위치에 놓인다. 다만 Scala에서 고차 함수 사이의 호출까지 모두 꼬리 호출 최적화되는 것은 아니다.
- FAE interpreter를 CPS로 작성하면 숫자·산술·함수 적용의 하위 평가 순서가 이어지는 지속에 나타난다.

(COSE212 Lec14–15)

## 08.3 일급 지속

- KFAE는 `vcc x; e`로 현재 지속을 일급 값으로 잡아 이름 `x`에 바인딩한다.
- 수업의 명시적 기계에서 지속 값은 현재 작업 목록 $\kappa$와 값 스택 $s$를 묶은 $\langle\kappa\ \|\ s\rangle$다. Vcc는 이 값을 환경에 넣고 본문을 계속 평가한다.
- 지속 값을 인자와 함께 호출하면 현재 남은 작업과 값 스택을 버리고 저장된 지속으로 이동한다. 일반 함수 호출처럼 현재 위치로 돌아오는 동작을 기대하지 않는다.
- `return`은 함수 본문 바깥으로 이어지는 지속을, `break`는 반복 바깥으로 이어지는 지속을 사용해 표현할 수 있다.
- `continue`는 다음 반복 단계로 이어지는 지속을 사용한다. 어떤 지속을 잡는지가 세 제어 구문의 차이를 정한다.
- 지속의 포착과 그 지속의 호출은 별개의 동작이다. 포착만 했다고 현재 계산이 즉시 중단되는 것은 아니다.

(COSE212 Lec16)

## 08.4 1차 표현

- 1차 표현은 지속을 구현 언어의 함수 값 대신 자료구조로 나타낸다. 수업은 실행할 식·산술 연산·함수 적용을 서로 다른 작업으로 구분한다.
- FAE의 작업 목록에는 빈 지속 `EmptyK`, 식과 환경을 담는 `EvalK`, `AddK`·`MulK`·`AppK`에 대응하는 경우가 있다.
- 값 스택은 이미 구한 값을 저장한다. 어떤 작업을 수행할지는 지속이, 그 작업에 필요한 이미 계산된 인자는 값 스택이 제공한다.
- 기계 상태 $\langle\kappa\ \|\ s\rangle$의 한 전이가 한 작업을 처리한다. 함수 적용 작업은 closure의 환경에 인자를 바인딩하고 본문 평가 작업으로 넘어간다.
- 수업의 `evalK` 구현은 이 상태 전이를 꼬리 재귀로 반복한다. 고차 함수로 쓴 CPS와 같은 계산을 표현하면서 구현 언어의 호출 공간 사용은 달라질 수 있다.
- big-step과 이 기계의 결과 대응은 [02.4 Small-step 의미론](02_Semantics.md#02.4-Small-step-의미론)에 있다.

(COSE212 Lec15)

## 08.5 예외

- 예외(exception)는 현재 문맥에서 정상적으로 처리하기 어려운 실행 상황을 바깥의 처리기(handler)에 전달하는 제어 방식이다.
- `raise`는 정상 결과 대신 예외 정보를 보낸다. 처리기를 만날 때까지 중간의 정상 계산은 수행하지 않고 전파한다.
- TAPL의 값을 운반하는 예외에서는 `try t1 with t2`의 `t2`가 예외 값을 받는 함수다.

$$
\dfrac{}{\mathrm{try}\;(\mathrm{raise}\;v)\;\mathrm{with}\;t
\to t\;v}
\quad(\text{E-TryRaise})
$$

- 정상 값이 나오면 처리기를 호출하지 않고 그 값을 결과로 삼는다. 예외를 허용하는 언어의 진행 성질은 허용된 예외 종료도 고려해야 한다.
- 위 `raise`·`try` 표기는 TAPL의 예외 계산이다. KFAE에 같은 이름의 예외 구문이 원래 들어 있다고 간주하지 않는다.

(TAPL 14.1–14.3; PLP 9.4)

## 08.6 제너레이터·코루틴

- 제너레이터(generator)는 값을 내보내며 실행을 중단했다가 다음 요구에서 중단 지점 뒤부터 재개한다. 일반 함수처럼 매 호출마다 본문 처음부터 시작하지 않는다.
- `yield` 뒤에 계속할 계산과 지역 상태가 유지되어야 한다. `return`으로 함수를 끝내는 경우와 이 점이 다르다.
- 코루틴(coroutine)은 여러 실행 문맥 사이에 제어를 명시적으로 넘긴다. 떠나는 문맥의 재개 위치를 저장하므로 다시 들어오면 이전 중단 뒤부터 계속한다.
- 한 번 포착한 지속을 반복 호출하는 것과 코루틴을 재개하는 것은 같지 않다. PLP의 코루틴은 실행할 때마다 저장된 재개 위치가 갱신된다.
- 제너레이터의 순차적인 값 생산과 지연 스트림의 계산 시점은 함께 비교할 수 있다. 스트림은 [07.6](07_Evaluation_Strategies.md#07.6-스트림)에 있다.

(PLAI Generators; PLP 9.5)

## 08.7 이벤트와 비동기

- 이벤트(event)는 프로그램이 반응해야 하는 입력이나 외부 활동이다. 프로그램은 이벤트 종류에 대응하는 처리기를 등록해 제어를 받는다.
- 처리기 호출은 일반적인 호출 지점에서만 생기는 제어 흐름과 다르다. 처리기 실행과 프로그램의 나머지 상태가 어떻게 연결되는지 실행 환경이 정한다.
- 비동기(asynchronous) 프로그래밍은 서로 이어지는 이벤트와 작업의 완료를 기다리는 계산을 조직한다.
- 뒤에 할 계산을 함수로 전달하는 표현과, 중단 뒤 재개를 구문으로 표현하는 방식은 남은 계산의 저장이라는 공통 문제를 갖는다.
- 비동기라는 사실만으로 여러 계산이 동시에 실행된다고 결론 내릴 수 없다. 병행 모델은 [20. Concurrency](20_Concurrency.md)에 있다.

(PLP 9.6–9.7)

## 08.8 지속을 이용한 컴파일

- 지속을 명시한 제어 흐름을 저수준 IR과 호출·분기 코드로 옮기는 컴파일의 전개는 [Compilers](../../Compilers/README.md)에 연결된다.

(COSE212 Lec17)

## 08.9 KFAE 기계를 손으로 돌리기

### 상태와 규칙

기계 상태는 $\langle\kappa\ \|\ s\rangle$이다. $\kappa$는 앞으로 할 일의 목록, $s$는 이미 구한 값의 스택이다. 빈 지속은 $\square$, 빈 스택은 $\blacksquare$, 스택 맨 위는 왼쪽이다.

$$
\begin{array}{rcl}
\langle(\sigma\vdash n)::\kappa\ \|\ s\rangle & \to & \langle\kappa\ \|\ n::s\rangle\\
\langle(\sigma\vdash e_1+e_2)::\kappa\ \|\ s\rangle & \to & \langle(\sigma\vdash e_1)::(\sigma\vdash e_2)::(+)::\kappa\ \|\ s\rangle\\
\langle(+)::\kappa\ \|\ n_2::n_1::s\rangle & \to & \langle\kappa\ \|\ (n_1+n_2)::s\rangle\\
\langle(\sigma\vdash x)::\kappa\ \|\ s\rangle & \to & \langle\kappa\ \|\ \sigma(x)::s\rangle\\
\langle(\sigma\vdash\lambda x.e)::\kappa\ \|\ s\rangle & \to & \langle\kappa\ \|\ \langle\lambda x.e,\sigma\rangle::s\rangle\\
\langle(\sigma\vdash e_1(e_2))::\kappa\ \|\ s\rangle & \to & \langle(\sigma\vdash e_1)::(\sigma\vdash e_2)::(@)::\kappa\ \|\ s\rangle\\
\langle(@)::\kappa\ \|\ v_2::\langle\lambda x.e,\sigma\rangle::s\rangle & \to & \langle(\sigma[x\mapsto v_2]\vdash e)::\kappa\ \|\ s\rangle\\
\langle(@)::\kappa\ \|\ v_2::\langle\kappa'\ \|\ s'\rangle::s\rangle & \to & \langle\kappa'\ \|\ v_2::s'\rangle\\
\langle(\sigma\vdash\text{vcc }x;\,e)::\kappa\ \|\ s\rangle & \to & \langle(\sigma[x\mapsto\langle\kappa\ \|\ s\rangle]\vdash e)::\kappa\ \|\ s\rangle
\end{array}
$$

- 곱셈은 덧셈과 같은 모양이고 작업 이름만 $(\times)$다.
- `val x = e1; e2`는 $(\lambda x.e_2)(e_1)$로 바꾼 뒤 돌린다. 그래서 `val`이 있으면 $(@)$ 단계가 생긴다.
- 덧셈 작업은 스택에서 $n_2$(나중 값)를 먼저 꺼낸다. 왼쪽 피연산자가 스택 아래에 있다.
- 핵심 규칙은 두 개다.
	- **vcc**: 지금의 $\kappa$와 $s$를 통째로 값으로 만들어 $x$에 묶는다. 현재 상태는 그대로 두고 본문만 계속한다.
	- **지속 호출**: 함수 자리 값이 지속이면 지금의 $\kappa$와 $s$를 버리고, 저장해 둔 $\kappa'$와 $s'$로 바꾼 뒤 인자를 그 스택에 얹는다.

### 예: `{ vcc k; 1 + k(2) } + 10`

$\kappa_0 = (\varnothing\vdash 10)::(+)::\square$, $\sigma = [k\mapsto\langle\kappa_0\ \|\ \blacksquare\rangle]$로 두면:

$$
\begin{array}{rll}
 & \langle(\varnothing\vdash\{\text{vcc }k;\,1+k(2)\}+10)::\square\ \|\ \blacksquare\rangle & \\
\to & \langle(\varnothing\vdash\text{vcc }k;\,1+k(2))::\kappa_0\ \|\ \blacksquare\rangle & \text{덧셈을 쪼갬}\\
\to & \langle(\sigma\vdash 1+k(2))::\kappa_0\ \|\ \blacksquare\rangle & \text{vcc: }k\text{에 }\langle\kappa_0\ \|\ \blacksquare\rangle\\
\to & \langle(\sigma\vdash 1)::(\sigma\vdash k(2))::(+)::\kappa_0\ \|\ \blacksquare\rangle & \\
\to & \langle(\sigma\vdash k(2))::(+)::\kappa_0\ \|\ 1::\blacksquare\rangle & \\
\to & \langle(\sigma\vdash k)::(\sigma\vdash 2)::(@)::(+)::\kappa_0\ \|\ 1::\blacksquare\rangle & \\
\to & \langle(\sigma\vdash 2)::(@)::(+)::\kappa_0\ \|\ \langle\kappa_0\ \|\ \blacksquare\rangle::1::\blacksquare\rangle & k\text{의 값을 얹음}\\
\to & \langle(@)::(+)::\kappa_0\ \|\ 2::\langle\kappa_0\ \|\ \blacksquare\rangle::1::\blacksquare\rangle & \\
\to & \langle\kappa_0\ \|\ 2::\blacksquare\rangle & \text{지속 호출: }(+)\text{와 }1\text{을 버림}\\
= & \langle(\varnothing\vdash 10)::(+)::\square\ \|\ 2::\blacksquare\rangle & \\
\to & \langle(+)::\square\ \|\ 10::2::\blacksquare\rangle & \\
\to & \langle\square\ \|\ 12::\blacksquare\rangle &
\end{array}
$$

- 결과는 12다. `1 +`는 지속을 호출하는 순간 남은 작업 $(+)$와 스택의 1이 함께 버려져서 결과에 들어가지 않는다.
- 이 기계도 "상태 → 다음 상태" 규칙으로 도는 전이 시스템이다. 다만 $\kappa$와 $s$가 얼마든지 길어질 수 있어 상태가 무한하다. 상태가 유한한 FSM보다 센 이유가 이것이다([[03_Automata_To_Hardware_FSM]]).
- 빈칸 문제에서 같은 지속이 여러 번 나오면 $\kappa_0$처럼 이름을 붙여 둔다. 지속 값 $\langle\kappa\ \|\ s\rangle$의 $\kappa$는 vcc를 만난 순간의 "vcc 식 뒤에 남은 일"이다.

### 결과만 구할 때: 지속을 문장으로 적기

트레이스를 다 쓰지 않고 결과만 구할 때는 지속을 "빈칸 $\square$에 값이 들어가면 할 일"로 적는다.

1. `vcc k; e`를 만나면 $k$ = "이 vcc 식 전체 자리에 값을 넣고 나머지를 계속한다"로 적는다.
2. 본문 `e`가 $k$를 부르지 않고 끝나면 그 값이 vcc 식의 값이다.
3. `k(v)`를 만나면 지금 하던 일을 전부 버리고, vcc 식 자리에 `v`를 넣고 그 지점부터 다시 계속한다.
4. 함수 호출 `f(a)`는 함수 부분, 인자 순서로 먼저 계산한다. 인자 안에서 다른 지속을 부르면 호출 자체가 일어나지 않을 수 있다.

**예 1**: `2 * { vcc k; 10 + { vcc j; k(j(5)) } }`

- $k$ = `2 * □`, $j$ = `2 * (10 + □)`
- `k(j(5))`를 계산하려면 인자 `j(5)`를 먼저 구해야 한다. `j(5)`가 곧바로 $j$로 뛰어 `2 * (10 + 5)` = 30이 된다.
- $k$는 끝내 불리지 않는다. 결과 **30**.

**예 2**: `val f = { vcc c; x => c(y => x * 10) }; f(3)`

- $c$ = `val f = □; f(3)`
- 본문은 함수를 정상으로 돌려준다. 그래서 `f` = `x => c(y => x * 10)`
- `f(3)`은 `c(y => 3 * 10)`이 되어 $c$로 돌아간다. 이번에는 `f` = `y => 3 * 10`이고, 다시 `f(3)` = 30.
- vcc 본문이 이미 끝난 뒤에도 저장한 지속으로 돌아가 같은 자리를 다시 실행할 수 있다. 결과 **30**.

**예 3**: `val g = n => { vcc r; 100 + r(n * 2) }; g(4) + 1`

- `g(4)`를 부르면 그 안의 vcc가 $r$ = "g(4)의 결과 자리 □에 값을 넣고 `□ + 1`을 계속"을 잡는다.
- `r(8)`이 `100 +`를 버리고 곧바로 `8 + 1`로 간다. 함수 본문에서 지속을 잡아 두고 부르면 `return`이 된다. 결과 **9**.

## 수업 정리

- [정리본/6_지속](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/6_지속.md)
- [강의정리본/06_지속](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/06_지속.md)

## 교재 대응

- [Hong & Ryu 15–17: 지속·KFAE·1차 표현](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=167)
- [TAPL 14: 예외](../../_Books/PL_2002_Pierce_TAPL.pdf#page=195)
- [PLP 9.4–9.7: 예외·코루틴·이벤트·비동기](../../_Books/Programming_Languages/Scott%20Michael%2C%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics%2C%205th%20Edition%20-%202025%282%29.pdf#page=511)
- [PLAI Generators: 중단과 재개](../../_Books/Programming_Languages/PLAI_3rd_Krishnamurthi.pdf#page=187)

## 막힌점·다음확인

- [ ]
