---
title: "State and Memory"
unit: 5
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec10_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec11_handout.pdf
---

# 05. State and Memory

상태가 있는 언어에서는 식의 값뿐 아니라 평가 뒤의 메모리도 결과다. 이름·주소·값을 분리하면 같은 칸을 공유하는 참조와 변수 대입을 구별할 수 있고, 메모리를 다음 계산으로 전달하는 순서가 동작을 정한다.

## 05.1 가변 박스

- BFAE는 FAE에 가변 박스를 더한다. 환경 $\sigma$는 이름을 값에, 메모리 $M$은 주소를 값에 대응시킨다.
- 박스의 값은 그 칸의 현재 내용이 아니라 주소다. `Box(e)`는 초기값을 계산한 뒤 새 칸을 만들고 그 주소를 반환한다.

$$
\dfrac{\sigma,M\vdash e\Rightarrow v,M_1\qquad a\notin\operatorname{dom}(M_1)}
{\sigma,M\vdash\text{Box}(e)\Rightarrow a,M_1[a\mapsto v]}
\quad(\text{NewBox})
$$

$$
\dfrac{\sigma,M\vdash e\Rightarrow a,M_1}
{\sigma,M\vdash e.\text{get}\Rightarrow M_1(a),M_1}
\quad(\text{GetBox})
$$

$$
\dfrac{\sigma,M\vdash e_1\Rightarrow a,M_1\qquad
\sigma,M_1\vdash e_2\Rightarrow v,M_2}
{\sigma,M\vdash e_1.\text{set}(e_2)\Rightarrow v,M_2[a\mapsto v]}
\quad(\text{SetBox})
$$

- GetBox는 박스 식을 평가한 뒤의 메모리를 읽는다. SetBox는 박스 식과 새 값 식을 차례로 평가한 뒤 같은 칸의 내용을 바꾼다.
- 수업의 SetBox 결과값은 저장한 값 $v$다. 타입이 있는 참조 계산의 대입 결과가 항상 같은 형태인 것은 아니다.

(COSE212 Lec10)

## 05.2 가변 변수

- MFAE에서는 환경이 변수 이름을 주소에 대응시킨다. 변수의 실제 값은 $M(\sigma(x))$로 읽는다.
- 새 가변 변수는 새 칸을 받고, 대입은 기존 주소의 내용만 바꾼다. 바인딩 관계를 새로 만드는 섀도잉과 다르다.

$$
\dfrac{x\in\operatorname{dom}(\sigma)}
{\sigma,M\vdash x\Rightarrow M(\sigma(x)),M}
\quad(\text{Id})
$$

$$
\dfrac{\sigma,M\vdash e\Rightarrow v,M'\qquad x\in\operatorname{dom}(\sigma)}
{\sigma,M\vdash x=e\Rightarrow v,M'[\sigma(x)\mapsto v]}
\quad(\text{Assign})
$$

- `var x = e1; e2`는 초기 식을 먼저 평가하고 새 주소에 값을 저장한 뒤 본문을 평가한다. closure도 환경의 주소를 포착하므로 나중에 그 칸의 변경을 관찰할 수 있다.

(COSE212 Lec11)

## 05.3 호출 방식

- call-by-value는 인자를 평가한 값을 전달한다. MFAE에서는 매개변수도 가변 변수이므로 새 칸을 만들고 그 값으로 초기화한다.
- 매개변수 칸을 대입해도 호출자의 변수 칸은 바뀌지 않는다. 다만 전달한 값 자체가 박스 주소이면 박스의 내용은 공유될 수 있다.
- call-by-reference는 호출자의 기존 변수 칸을 매개변수에 연결한다. 수업의 추가 규칙은 인자가 식별자 $x$인 경우에 적용된다.

$$
\dfrac{
\begin{gathered}
\sigma,M\vdash e_1\Rightarrow\langle\lambda x'.e_2,\sigma'\rangle,M_1\\
x\in\operatorname{dom}(\sigma)\qquad
\sigma'[x'\mapsto\sigma(x)],M_1\vdash e_2\Rightarrow v_2,M_2
\end{gathered}
}{\sigma,M\vdash e_1(x)\Rightarrow v_2,M_2}
\quad(\text{App}_x)
$$

- App$_x$는 새 칸을 만들지 않는다. 식별자가 아닌 일반 인자의 처리는 기존 call-by-value 규칙과 구분한다.

(COSE212 Lec11)

## 05.4 별칭

- 별칭(aliasing)은 서로 다른 이름이나 참조가 같은 메모리 칸을 가리키는 경우다. 한 경로의 쓰기를 다른 경로의 읽기가 관찰할 수 있다.
- 두 변수가 같은 숫자를 담고 있다는 사실은 별칭을 뜻하지 않는다. 주소가 같은지, 아니면 값만 같은지를 구분해야 한다.
- 박스 주소의 복사와 call-by-reference는 다른 경로로 공유를 만든다. 전자는 값으로 전달된 주소의 공유이고, 후자는 변수 칸 자체의 공유다.
- aliasing 때문에 함수의 효과를 본문에 등장한 변수 이름만으로 판단할 수 없다. 어떤 주소에 접근하는지와 평가 순서를 함께 보아야 한다.

(COSE212 Lec10–11; TAPL 13.1)

## 05.5 참조와 store typing

- TAPL의 `Ref T`는 $T$ 타입 값을 담는 칸의 참조 타입이다. 칸의 타입은 할당 시 정해지고 이후 저장하는 값도 그 타입을 유지해야 한다.
- store typing $\Sigma$는 이미 할당된 위치를 내용의 타입에 대응시킨다. 실제 저장소 $\mu$의 내용을 매번 따라가며 타입을 재계산하는 방식과 구분한다.

$$
\dfrac{\Sigma(l)=T}{\Gamma\mid\Sigma\vdash l:\mathrm{Ref}\ T}
\quad(\text{T-Loc})
$$

$$
\dfrac{\Gamma\mid\Sigma\vdash t:T}
{\Gamma\mid\Sigma\vdash\mathrm{ref}\ t:\mathrm{Ref}\ T}
\quad(\text{T-Ref})
$$

$$
\dfrac{\Gamma\mid\Sigma\vdash t:\mathrm{Ref}\ T}
{\Gamma\mid\Sigma\vdash !t:T}
\quad(\text{T-Deref})
$$

- 대입은 참조의 내용 타입과 저장할 식의 타입이 같아야 한다. TAPL의 대입식 결과 타입은 `Unit`이다.
- 저장소의 일관성은 각 위치의 실제 값이 $\Sigma$가 지정한 타입을 갖는다는 조건이다. 할당으로 저장소가 늘면 보존 성질에서도 store typing의 확장을 고려해야 한다.
- 위 표기는 TAPL의 참조 계산이다. 수업의 BFAE·MFAE에 이 타입 규칙이 이미 포함되어 있다고 간주하지 않는다.

(TAPL 13.4–13.5)

## 05.6 평가 순서

- 메모리 전달 스타일(memory-passing style)은 각 하위 식의 출력 메모리를 다음 하위 식의 입력으로 사용한다.
- 덧셈도 왼쪽 평가의 메모리를 오른쪽 평가에 전달한다. 순수 산술의 교환법칙만으로 상태를 바꾸는 두 식의 평가 순서를 바꿀 수는 없다.
- Seq는 첫 식의 값은 버리지만 그 메모리 효과는 유지한다.

$$
\dfrac{\sigma,M\vdash e_1\Rightarrow\_,M_1\qquad
\sigma,M_1\vdash e_2\Rightarrow v_2,M_2}
{\sigma,M\vdash e_1;e_2\Rightarrow v_2,M_2}
\quad(\text{Seq})
$$

- 결과는 값과 메모리의 쌍이다. 이전 메모리를 잘못 재사용하면 앞에서 수행한 쓰기나 할당을 잃는다.

(COSE212 Lec10–11)

## 수업 정리

- [정리본/4_가변상태와_메모리](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/4_가변상태와_메모리.md)
- [강의정리본/04_가변상태와_메모리](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/04_가변상태와_메모리.md)

## 교재 대응

- [Hong & Ryu 11–12: 박스·가변 변수·참조 호출](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=113)
- [TAPL 13: 참조와 store typing](../../_Books/PL_2002_Pierce_TAPL.pdf#page=177)

## 막힌점·다음확인

- [ ]
