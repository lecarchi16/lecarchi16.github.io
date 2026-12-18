---
title: "Polymorphism and Subtyping"
unit: 11
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../_Books/Programming_Languages/Scott Michael, Aldrich Jonathan - Programming Language Pragmatics, 5th Edition - 2025(2).pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec23_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec24_handout.pdf
---

# 11. Polymorphism and Subtyping

다형성은 하나의 정의를 여러 타입에 적용하게 하고, 서브타입 관계는 더 많은 성질을 가진 값을 요구된 인터페이스로 사용할 수 있게 한다. PTFAE의 타입 매개변수와 STFAE의 포함 규칙은 서로 다른 근거로 이 유연성을 제공한다.

## 11.1 매개변수 다형성

- 매개변수 다형성(parametric polymorphism)은 타입을 매개변수로 받는다. PTFAE는 타입 추상화 $\forall\alpha.e$와 타입 적용 $e[\tau]$를 식에 추가한다.
- 타입 추상화의 값 $\langle\forall\alpha.e,\sigma\rangle$는 정의 환경을 보관하며, 타입 적용은 그 환경에서 본문을 평가한다.
- 타입 변수는 타입 환경에 선언한다. 타입 이름의 바인딩을 바꾸어도 같은 구조인 타입은 $\alpha$-동치로 취급한다.

$$
\dfrac{\alpha\notin\operatorname{dom}(\Gamma)\qquad\Gamma[\alpha]\vdash e:\tau}
{\Gamma\vdash\forall\alpha.e:\forall\alpha.\tau}
\quad(\tau\text{-TypeAbs})
$$

$$
\dfrac{\Gamma\vdash e:\forall\alpha.\tau'\qquad\Gamma\vdash\tau}
{\Gamma\vdash e[\tau]:\tau'[\alpha\leftarrow\tau]}
\quad(\tau\text{-TypeApp})
$$

- System F의 항 수준 함수와 타입 수준 추상화는 두 바인딩을 분리한다. 수업의 $\forall\alpha.e$는 TAPL의 $\lambda X.t$에 대응한다. (TAPL 23.3)

## 11.2 서브타입 다형성

- $\tau\mathrel{\lt:}\tau'$는 $\tau$ 값을 $\tau'$가 요구되는 자리에 쓸 수 있다는 관계다. STFAE는 이 관계를 반사성과 추이성을 갖도록 정의한다.
- 포함 규칙(subsumption)은 식의 평가 규칙을 바꾸지 않고 사용할 수 있는 타입을 늘린다.

$$
\dfrac{\Gamma\vdash e:\tau\qquad\tau\mathrel{\lt:}\tau'}
{\Gamma\vdash e:\tau'}
\quad(\tau\text{-Sub})
$$

- 치환 가능성은 요구된 연산이 계속 유효하다는 뜻이다. 실제 표현을 변환하는 해석은 [11.9](#119-coercion-의미론)에서 구분한다.

## 11.3 레코드와 함수의 서브타입

- 레코드의 너비(width) 관계는 필요한 필드를 모두 가진 값에서 추가 필드를 허용한다. 깊이(depth) 관계는 공통 필드의 타입 사이에 서브타입 관계를 허용한다.
- 필드 순서는 이름에 의한 접근과 무관하다. STFAE의 레코드 관계에는 순서를 바꾸는 경우도 포함된다.
- 함수 입력은 반공변(contravariant), 출력은 공변(covariant)이다. 대체할 함수는 원래 함수가 받던 입력을 모두 받고, 요구된 출력 타입에 속하는 값을 돌려줘야 한다.

$$
\dfrac{\tau_1'\mathrel{\lt:}\tau_1\qquad\tau_2\mathrel{\lt:}\tau_2'}
{(\tau_1\to\tau_2)\mathrel{\lt:}(\tau_1'\to\tau_2')}
$$

- 레코드의 구성과 필드 선택 자체는 [복합 타입](10_Composite_Types.md#102-곱-타입과-레코드)에서 다룬다.

## 11.4 Top과 bottom 타입.

- Top $\top$은 모든 타입의 상위 타입이다. Top이라는 사실만으로는 숫자 연산이나 함수 적용처럼 특정 구조가 필요한 연산을 허용하지 않는다.
- Bottom $\bot$은 모든 타입의 하위 타입이다. TAPL의 순수한 타입 체계에서는 이 타입의 값이 없으며, 정상적으로 값을 반환하지 않는 계산을 표현하는 데 쓰인다. (TAPL 15.4)

$$
\dfrac{}{\tau\mathrel{\lt:}\top}
\qquad
\dfrac{}{\bot\mathrel{\lt:}\tau}
$$

- 두 경계 타입은 각각 모든 값을 받아들이는 관점과 가능한 정상 결과가 없는 관점을 나타낸다. Unit은 값 `unit`을 갖는 타입이므로 Bottom과 다르다.

## 11.5 한정 정량화

- 한정 정량화(bounded quantification)는 $\forall X\mathrel{\lt:}S.T$처럼 타입 매개변수에 상한을 둔다. 본문에서는 $X$의 구체적 구조 대신 $X\mathrel{\lt:}S$로 보장된 연산을 쓴다. (TAPL 26.1–26.2)
- 타입 적용에서는 실제 타입이 상한의 하위 타입인지 확인한다. 결과 타입에는 그 실제 타입을 대입하여 입력과 출력의 관계를 유지한다. (TAPL 26.2)
- System $F_{\lt:}$는 System F에 서브타이핑과 상한을 결합한다. Kernel과 full 체계는 전칭 타입끼리 비교할 때 상한을 다루는 규칙이 다르다. (TAPL 26.2)

## 11.6 서브타이핑 메타이론

- 선언적 규칙의 추이성은 중간 타입을 추측하게 하므로 그대로 탐색 절차로 쓰기 어렵다. 알고리즘적 서브타이핑은 타입 구조를 따라 비교하고 선언적 관계와의 건전성·완전성을 확인한다. (TAPL 16.1)
- 알고리즘적 typing은 가능한 여러 타입 가운데 최소 타입을 구한다. 선언적으로 $\Gamma\vdash t:T$이면 알고리즘은 어떤 $S\mathrel{\lt:}T$를 계산한다. (TAPL 16.2)
- Join $S\vee T$는 두 타입의 최소 공통 상위 타입이고, meet $S\wedge T$는 최대 공통 하위 타입이다. 조건식의 두 분기 타입을 합칠 때 join을 사용한다. (TAPL 16.3)
- Join·meet의 존재는 체계에 따라 다르다. TAPL 16.3의 Top·레코드·함수 체계에는 모든 쌍의 join이 있지만, meet은 공통 하위 타입이 있는 쌍에 대해 보장된다. (TAPL 16.3)

## 11.7 Generic

- Generic subroutine과 generic class는 선언에 타입 매개변수를 둔다. 인스턴스화할 때 구체 타입을 정하고, 정의에 필요한 연산도 매개변수로 요구할 수 있다. (PLP 7.3)
- PLP의 generic 최소값 함수는 타입뿐 아니라 그 타입의 비교 연산을 받는다. 동일한 본문을 여러 타입에 쓰려면 본문이 기대하는 연산도 드러나야 한다. (PLP 7.3)
- 명시적 타입 매개변수와 추론되는 타입 매개변수는 표면 표기와 사용 방식이 다르다. Let 바인딩에서의 자동 일반화는 [타입 추론](12_Type_Inference.md#124-let-다형성)으로 연결된다.

## 11.8 명목과 구조

- 명목적(nominal) 타입 체계는 타입 이름과 선언된 상속 관계를 비교한다. Java/FJ에서는 같은 필드 구조라는 이유만으로 두 클래스 사이의 서브타입 관계가 생기지 않는다. (TAPL 19.3)
- 구조적(structural) 타입 체계는 이름보다 필드·함수 등의 구성으로 관계를 정한다. 레코드 너비·깊이 규칙이 이 관점에 해당한다. (TAPL 15.2, 19.3)
- 명목적 관계에서도 선언된 하위 클래스가 상위 인터페이스의 요구를 만족하는지는 검사한다. 이름으로 관계를 선언하는 것과 선언의 적합성을 확인하는 것은 별개다. (TAPL 19.3)

## 11.9 Coercion 의미론

- Coercion 의미론은 서브타입 증명에서 변환 함수를 생성한다. $S\mathrel{\lt:}T$의 유도는 번역된 $S$의 값을 번역된 $T$의 값으로 바꾸는 함수에 대응한다. (TAPL 15.6)
- 반사성은 항등 함수, 추이성은 변환의 합성으로 옮긴다. 함수 타입은 입력을 반대 방향으로 바꾼 뒤 결과를 정방향으로 바꾸고, 레코드는 필요한 필드를 구성한다. (TAPL 15.6)
- 포함 규칙이 사용된 위치에 변환을 삽입하므로 번역의 입력은 식만이 아니라 typing 유도다. 같은 식에 대한 여러 유도의 번역이 같은 관찰 결과를 내는지 묻는 문제가 coherence다. (TAPL 15.6)

## 11.10 손으로 풀기

### 타입 치환과 이름 충돌

타입 적용 규칙의 $\tau'[\alpha\leftarrow\tau]$는 $\tau'$ 안의 **자유로운** $\alpha$만 $\tau$로 바꾼다.

$$
\begin{array}{rcl}
\alpha[\alpha\leftarrow\tau] & = & \tau\\
\beta[\alpha\leftarrow\tau] & = & \beta\quad(\beta\neq\alpha)\\
(\tau_1\to\tau_2)[\alpha\leftarrow\tau] & = & \tau_1[\alpha\leftarrow\tau]\to\tau_2[\alpha\leftarrow\tau]\\
(\forall\alpha.\tau_1)[\alpha\leftarrow\tau] & = & \forall\alpha.\tau_1\quad(\text{안쪽 }\alpha\text{는 다른 변수})\\
(\forall\beta.\tau_1)[\alpha\leftarrow\tau] & = & \forall\beta'.\big(\tau_1[\beta\leftarrow\beta']\big)[\alpha\leftarrow\tau]\quad(\beta'\text{는 새 이름})
\end{array}
$$

- 마지막 줄이 핵심이다. 넣을 타입 $\tau$ 안에 $\beta$가 들어 있으면, 그대로 넣었을 때 그 $\beta$가 안쪽 $\forall\beta$에 **잡혀서** 다른 변수가 된다. 그래서 먼저 묶인 이름을 새 이름으로 바꾼다.
- **예**: `val k = forall[A] forall[B] (x: A) => (y: B) => x; forall[B] k[B]`
	- `k`의 타입은 $\forall A.\forall B.(A\to B\to A)$다.
	- `k[B]`는 $(\forall B.(A\to B\to A))[A\leftarrow B]$를 계산한다.
	- 이름을 바꾸지 않으면 $\forall B.(B\to B\to B)$가 된다. 두 인자의 타입이 같아야 한다는, 원래 함수에 없던 제약이 생겼다.
	- 올바른 결과는 안쪽 B를 B′로 바꾼 $\forall B'.(B\to B'\to B)$다. PTFAE 구현은 이 식의 타입을 `[B][T0](B => T0 => B)`로 출력한다. `T0`이 새로 붙인 이름이다.
- 치환이 틀리면 타입 검사기가 실제 값과 다른 타입을 주장하게 된다. 그런 틈은 [09.8](09_Type_Systems.md)의 방법으로 반례를 만들어 확인한다.

### 서브타입이 있을 때 한 식의 타입을 모두 구하기

포함 규칙 $\tau$-Sub 때문에 STFAE의 식은 타입이 여러 개다.

1. 먼저 가장 작은 타입(구조 그대로의 타입)을 구한다.
2. 그 타입의 상위 타입을 모두 센다.
	- 레코드: 필드를 빼도 되고(너비), 남은 필드마다 그 필드 타입의 상위 타입을 골라도 된다(깊이).
	- 함수: 매개변수 자리는 **하위** 타입, 결과 자리는 상위 타입을 고른다.
	- 어느 경우든 $\top$을 하나 더한다.
3. 어느 자리든 고를 수 있는 타입이 무한하면 전체도 무한하다. 예를 들어 매개변수가 레코드면 필드를 아무리 더한 레코드도 하위 타입이라 무한하다.
4. `exit`처럼 $\bot$ 타입인 식은 $\bot$이 모든 타입의 하위 타입이라 모든 타입을 가진다.

**예 1**: `{a = 1, b = {}}`의 가장 작은 타입은 $\{a:\text{num},\ b:\{\}\}$다.

- $a$는 $\text{num}$ 또는 $\top$, $b$는 $\{\}$ 또는 $\top$이다. $\{\}$의 상위 타입은 $\{\}$와 $\top$뿐이다.
- 두 필드 유지 4개, $a$만 2개, $b$만 2개, 빈 레코드 $\{\}$ 1개, 그리고 $\top$. 모두 **10개**다.
- 반대로 $\{a:\bot\}$이나 $\{b:\{c:\text{num}\}\}$는 상위 타입이 아니다. 필드 타입을 더 좁게 바꿀 수는 없다.

**예 2**: `(x: Number) => {}`의 가장 작은 타입은 $\text{num}\to\{\}$다.

- 매개변수 자리에는 $\text{num}$의 하위 타입인 $\text{num}$과 $\bot$, 결과 자리에는 $\{\}$의 상위 타입인 $\{\}$와 $\top$이 온다.
- 2×2 = 4개에 $\top$을 더해 **5개**다. $\top\to\{\}$는 아니다. 이 함수는 숫자만 받으므로 아무 값이나 받는다고 할 수 없다.

두 예의 목록은 STFAE 타입 검사기에 `val v: 타입 = 식; 0`으로 하나씩 넣어서 통과 여부를 확인할 수 있다.

### 서브타입 규칙을 알고리즘으로

규칙 목록(반사, 추이, $\bot$, $\top$, 함수, 레코드 너비·깊이·순서)을 그대로 코드로 옮기면 추이 규칙 때문에 중간 타입을 추측해야 한다. 그래서 추이 규칙은 따로 두지 않고, 레코드 경우 하나에 너비·깊이·순서를 한 번에 넣는다.

```scala
def isSubType(l: Type, r: Type): Boolean = (l, r) match
  case _ if l == r => true                      // 반사
  case (BotT, _)   => true                      // ⊥ <: τ
  case (_, TopT)   => true                      // τ <: ⊤
  case (ArrowT(lp, lr), ArrowT(rp, rr)) =>
    isSubType(rp, lp) && isSubType(lr, rr)      // 매개변수는 방향이 거꾸로
  case (RecordT(lfs), RecordT(rfs)) =>
    rfs.forall((f, t) => lfs.get(f).exists(isSubType(_, t)))
    // 오른쪽 필드마다 왼쪽에 같은 이름이 있고 깊이 관계가 성립 → 너비·깊이·순서
  case _ => false
```

- 이런 코드가 맞는지 볼 때는 규칙마다 담당 `case`를 하나씩 짝지어 본다. 짝이 없는 규칙이 있으면 그 규칙만으로 성립하는 관계에서 `false`가 나온다.
- 레코드 경우는 특히 세 규칙을 한 줄이 맡는다. 필드 집합이 같기를 요구하면 너비가, 필드 타입을 `==`로 비교하면 깊이가 빠진다.

### 변성(variance): 언제 공변인가

타입 매개변수 $\alpha$가 들어 있는 타입 $\tau$에서, 모든 $\tau_1\mathrel{\lt:}\tau_2$에 대해

- $\tau[\alpha\leftarrow\tau_1]\mathrel{\lt:}\tau[\alpha\leftarrow\tau_2]$이면 **공변(covariant)**
- $\tau[\alpha\leftarrow\tau_1]\mathrel{:>}\tau[\alpha\leftarrow\tau_2]$이면 **반공변(contravariant)**

이다. 화살표 왼쪽에 들어갈 때마다 방향이 뒤집히므로, 각 변수가 양(+)의 자리와 음(−)의 자리 중 어디에 나오는지 센다.

$$
\begin{array}{rcl}
\text{occ}^+(\alpha)=\{\alpha\} & & \text{occ}^-(\alpha)=\varnothing\\
\text{occ}^+(\tau_1\to\tau_2)=\text{occ}^-(\tau_1)\cup\text{occ}^+(\tau_2) & & \text{occ}^-(\tau_1\to\tau_2)=\text{occ}^+(\tau_1)\cup\text{occ}^-(\tau_2)\\
\text{occ}^\pm(\{x_i:\tau_i\})=\bigcup_i\text{occ}^\pm(\tau_i) & & \text{그 밖의 타입은 }\varnothing
\end{array}
$$

- $\alpha\notin\text{occ}^-(\tau)$이면 공변이고, $\alpha\notin\text{occ}^+(\tau)$이면 반공변이다.
- $\alpha$가 어디에도 없으면 두 조건을 다 만족해 둘 다(both)이고, 양쪽 자리에 다 나오면 일반적으로 어느 쪽도 아니다(neither).

| $\tau$ | $\text{occ}^+$ | $\text{occ}^-$ | $\alpha$에 대해 |
|---|---|---|---|
| $(\alpha\to\text{num})\to\alpha$ | $\{\alpha\}$ | $\varnothing$ | 공변 |
| $\{f:\alpha\to\alpha\}$ | $\{\alpha\}$ | $\{\alpha\}$ | 어느 쪽도 아님 |
| $(\text{num}\to\beta)\to\gamma$ | $\{\gamma\}$ | $\{\beta\}$ | 둘 다($\alpha$가 없음) |

- 첫 줄: $\alpha\to\text{num}$이 화살표 왼쪽에 있어 그 안의 $\alpha$는 두 번 뒤집혀 다시 양의 자리가 된다.

**공변이 아닌데 공변으로 취급하면**: $\alpha\to\text{num}$은 $\alpha$가 음의 자리에만 있어 반공변이다. 이것을 공변으로 보고 $(\tau'\to\text{num})\mathrel{\lt:}(\tau''\to\text{num})$ (단 $\tau'\mathrel{\lt:}\tau''$)을 허용하면 다음 식이 통과한다.

```scala
((g: {} => Number) => g({}))((r: {a: Number}) => r.a)
```

- $\{a:\text{num}\}\mathrel{\lt:}\{\}$이므로 잘못된 규칙에서는 $(\{a:\text{num}\}\to\text{num})\mathrel{\lt:}(\{\}\to\text{num})$이 되어 인자로 넘길 수 있다.
- 실행하면 `g({})`가 `{}.a`를 찾다가 "no such field" 오류를 낸다.
- 원래 STFAE는 매개변수 자리를 반공변으로 비교하므로 이 식을 거부한다. 자료형의 타입 매개변수를 공변으로 선언하는 언어(MiniScala 등)가 그 매개변수를 양의 자리에만 쓰도록 제한하는 이유가 이것이다.

## 수업 정리

- [강의정리본/09_다형성](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/09_다형성.md)

## 교재 대응

- [Hong·Ryu 22–23장: Parametric Polymorphism·Subtyping](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=242)
- [TAPL 15–17, 19.3, 23, 26, 28: 다형성과 서브타이핑](../../_Books/PL_2002_Pierce_TAPL.pdf#page=205)
- [PLP 7.3: Generic Subroutines and Classes](../../_Books/Programming_Languages/Scott%20Michael%2C%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics%2C%205th%20Edition%20-%202025%282%29.pdf#page=371)

## 막힌점·다음확인

- [ ]
