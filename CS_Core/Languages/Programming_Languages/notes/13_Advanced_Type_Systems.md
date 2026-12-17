---
title: "Advanced Type Systems"
unit: 13
status: draft
source:
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../_Books/Programming_Languages/PLAI_3rd_Krishnamurthi.pdf
---

# 13. Advanced Type Systems

타입은 값의 분류뿐 아니라 표현 은닉과 타입 수준 계산도 나타낸다. 존재 타입, 종류, 고차 다형성은 추상화의 대상을 넓히고, 교집합·합집합과 gradual typing은 여러 형태의 값과 정적·동적 경계를 다룬다.

## 13.1 존재 타입

- 존재 타입 $\{\exists X,T\}$은 구체 표현 타입을 감추고 그 타입을 사용하는 값을 묶는다. 같은 존재 타입을 서로 다른 표현 타입으로 구현할 수 있다. (TAPL 24.1)
- `pack`에 해당하는 $\{*U,t\}\ \text{as}\ \{\exists X,T\}$는 $t$가 $[X\mapsto U]T$ 타입인지 확인한다. 포장한 뒤 외부에서 아는 것은 존재 타입에 적힌 인터페이스다. (TAPL 24.1)

$$
\dfrac{\Gamma\vdash t:[X\mapsto U]T}
{\Gamma\vdash\{*U,t\}\ \text{as}\ \{\exists X,T\}:\{\exists X,T\}}
\quad(\mathrm{T\text{-}Pack})
$$

- `unpack`에 해당하는 $\text{let}\ \{X,x\}=t_1\ \text{in}\ t_2$는 새로운 추상 타입 이름과 본문 값을 바인딩한다. 결과 타입에 $X$가 자유롭게 나타나면 숨긴 표현이 경계 밖으로 나가므로 허용하지 않는다. (TAPL 24.1)
- 포장된 값이 준비되면 unpack은 본문에 표현 타입과 값을 함께 치환한다. 추상 자료형과 모듈의 해석은 [17번](17_Modules_and_Data_Abstraction.md)으로 연결된다. (TAPL 24.1–24.2)

## 13.2 타입 연산자와 종류

- 타입 연산자(type operator)는 타입을 받아 타입을 만든다. $\lambda X::K.T$는 타입 수준 추상화이고 $T_1\ T_2$는 타입 수준 적용이다. (TAPL 29.1–29.2)
- 종류(kind) $*$는 항의 타입이 될 수 있는 완성된 타입을, $K_1\Rightarrow K_2$는 종류 $K_1$을 받아 $K_2$를 만드는 연산자를 분류한다. 종류 판단은 타입 수준 적용의 적합성을 확인한다. (TAPL 29.2)

$$
\dfrac{\Gamma\vdash T_1::K_1\Rightarrow K_2\qquad\Gamma\vdash T_2::K_1}
{\Gamma\vdash T_1\ T_2::K_2}
\quad(\mathrm{K\text{-}App})
$$

- 타입 연산자의 적용은 $\beta$-축약으로 타입 동치를 만든다. 타입 검사는 표면 문자열의 동일성뿐 아니라 이 정의적 동치도 사용한다. (TAPL 29.2)

## 13.3 고차 다형성

- System $F_\omega$는 System F와 타입 연산자를 결합한다. $\forall X::K.T$는 완성된 타입뿐 아니라 연산자 종류의 인자도 정량화한다. (TAPL 30.1)
- 항의 타입 추상화 $\lambda X::K.t$와 타입 연산자 $\lambda X::K.T$는 본문이 각각 항과 타입이라는 점에서 다르다. 타입 적용과 연산자 적용의 층위를 구별해야 한다. (TAPL 30.1)
- 고차 서브타이핑은 종류별 최대 타입 $\operatorname{Top}[K]$과 연산자에 대한 한정 정량화를 결합한다. TAPL의 $F^{\omega}_{\lt:}$는 kernel 방식의 전칭 타입 비교를 채택한다. (TAPL 31.1–31.2)

## 13.4 교집합·합집합 타입

- 교집합 타입 $T_1\wedge T_2$의 값은 두 타입에 모두 속한다. 두 성질을 함께 제공하며, 서브타입 순서에서 두 타입의 meet 역할을 한다. (TAPL 15.7)
- 합집합 타입 $T_1\vee T_2$은 어느 한 타입에 속하는 값을 포함한다. 별도 태그를 붙이는 [합 타입](10_Composite_Types.md#102-합-타입)과 달리 값의 출처를 표시하는 새 생성자가 필요하지 않다. (TAPL 15.7)
- 합집합만 알고 있는 값에는 양쪽에서 유효한 연산을 적용한다. Typed Racket은 술어 검사와 제어 흐름으로 분기 안에서 가능한 타입을 좁힌다. (TAPL 15.7; PLAI 「Union Types and Retrofitted Types」, 「Union Types」)
- Retrofitted 타입 체계는 기존 동적 언어에 정적 검사를 덧붙인다. 기존 코드가 사용하는 자료 표현과 검사 관용구를 타입 체계가 다뤄야 한다. (PLAI 「Union Types and Retrofitted Types」)

## 13.5 Gradual typing

- Gradual typing은 코드의 일부부터 타입 표기를 도입하면서 정적 검사 부분과 동적 부분을 함께 사용하게 한다. 전환의 단위와 경계의 검사 방식이 설계의 일부다. (PLAI 「Gradual Typing: From Scripts to Programs」)
- Micro 방식은 같은 식이나 본문 안에서도 타입 표기가 있는 변수와 없는 변수를 섞는다. Macro 방식은 유사한 실행 체계를 공유하는 정적·동적 언어의 모듈 사이 경계를 다룬다. (PLAI 「Gradual Typing: Micro Versus Macro」)
- Typed Racket 예에서는 정적 모듈이 내보낸 함수를 contract로 감싼다. 동적 호출자가 넘긴 인자와 함수가 돌려주는 결과가 경계의 타입 요구를 만족하는지 실행 중 확인한다. (PLAI 「Gradual Typing」, PDF 175–176)

## 13.6 Curry-Howard

- Curry–Howard 대응은 명제를 타입으로, 증명을 그 타입의 항으로 읽는다. 함의 $P\supset Q$의 증명은 $P$의 증거를 받아 $Q$의 증거를 만드는 함수에 대응한다. (TAPL 9.4)
- 도입 규칙은 해당 타입의 항을 만들고, 제거 규칙은 그 항을 사용한다. 함수 추상화·적용과 곱 타입의 구성·선택이 이 짝을 이룬다. (TAPL 9.4)
- 항의 축약은 증명의 단순화에 대응한다. System F의 타입 정량화는 명제에 대한 2차 정량화, $F_\omega$는 고차 논리와 연결된다. (TAPL 9.4)
- 증명 체계와 검증 방법은 [Verification](../../Verification/README.md)에서 이어진다. (TAPL 9.4)

## 교재 대응

- [TAPL 9.4, 15.7, 24, 29–31: 고급 타입 구성](../../_Books/PL_2002_Pierce_TAPL.pdf#page=387)
- [PLAI: Union Types and Retrofitted Types·Gradual Typing](../../_Books/Programming_Languages/PLAI_3rd_Krishnamurthi.pdf#page=156)

## 막힌점·다음확인

- [ ]
