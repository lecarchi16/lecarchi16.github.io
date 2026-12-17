---
title: "Dependent Types"
unit: 15
status: draft
source:
- ../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf
---

# 15. Dependent Types

의존 타입은 항의 값을 타입 안에 반영하여 입력과 결과 사이의 관계를 표현한다. 타입 비교에도 항의 계산이 들어가므로, 허용하는 동치와 의존의 범위가 타입 검사의 성질을 결정한다.

## 15.1 동기

- 의존 타입(dependent type)은 항을 받아 타입을 정하는 타입 족(type family)을 사용한다. $\operatorname{Vector}\ n$은 길이 $n$인 벡터의 타입처럼 값에 따른 차이를 드러낸다. (ATTAPL 2.1)
- 의존 함수 타입 $\Pi x:S.T$는 인자 $s:S$에 따라 결과 타입이 $[x\mapsto s]T$로 달라지는 함수를 나타낸다. $x$가 결과 타입에 나타나지 않으면 보통의 $S\to T$가 된다. (ATTAPL 2.1)
- 벡터 초기화의 $\Pi n:\operatorname{Nat}.\operatorname{data}\to\operatorname{Vector}\ n$은 길이 인자와 결과 길이를 연결한다. System F의 타입 인자에 따른 변화와 달리 여기서는 항 인자가 타입을 바꾼다. (ATTAPL 2.1)

## 15.2 1차 의존 타입

- $\lambda_{\mathrm{LF}}$는 단순 타입 람다 계산의 화살표를 $\Pi$ 타입으로 확장한다. 순수하다는 말은 기본 구성이 $\Pi$ 타입이라는 뜻이며, 1차라는 말은 $F_\omega$의 고차 타입 연산자를 포함하지 않는다는 뜻이다. (ATTAPL 2.2)
- 타입·타입 족과 종류를 구별하고, $T\ t$로 타입 족을 항에 적용한다. 환경에는 항 변수 $x:T$와 타입 변수 $X::K$가 함께 들어간다. (ATTAPL 2.2)

$$
\dfrac{\Gamma\vdash t_1:\Pi x:S.T\qquad\Gamma\vdash t_2:S}
{\Gamma\vdash t_1\ t_2:[x\mapsto t_2]T}
\quad(\mathrm{T\text{-}App})
$$

- 적용 결과의 타입은 인자를 실제로 대입하여 정한다. 위 규칙은 단순 함수 적용에서 결과 타입이 고정되어 있던 부분을 일반화한다. (ATTAPL 2.2)
- 이 체계의 잘 타입된 항은 $\beta$-축약에 대해 강하게 정규화되며 축약은 합류한다. 이는 이 장의 $\lambda_{\mathrm{LF}}$에 대한 성질이다. (ATTAPL 2.3)

## 15.3 알고리즘적 typing과 동치.

- 선언적 conversion 규칙은 정의적으로 동치인 타입 사이에서 항의 타입을 바꾼다. $\lambda_{\mathrm{LF}}$의 동치는 항의 $\beta$·$\eta$ 동치를 포함한다. (ATTAPL 2.2–2.3)
- 알고리즘적 규칙은 독립적인 conversion 단계를 없애고 적용 등 필요한 위치에서 타입 동치를 검사한다. 약한 머리 정규형(weak head normal form)은 함수 위치의 축약으로 비교할 바깥 구조를 드러낸다. (ATTAPL 2.4)
- 동치 검사는 잘 타입된 구문을 전제로 하며, 문맥의 올바름도 별도 판단으로 확인한다. 이 조건 아래 알고리즘과 선언적 체계의 건전성·완전성 및 종료를 다룬다. (ATTAPL 2.4)
- 타입 보존은 $\Gamma\vdash t:T$와 $t\to_\beta t'$에서 $\Gamma\vdash t':T$를 얻는 성질이다. 증명은 치환과 타입 동치 사이의 관계를 사용한다. (ATTAPL 2.4.10)

## 15.4 의존 합 타입.

- 의존 합 타입 $\Sigma x:S.T$는 첫 성분 $s:S$와 두 번째 성분 $t:[x\mapsto s]T$를 묶는다. 두 번째 성분의 타입이 첫 성분에 의존하지 않으면 곱 타입이다. (ATTAPL 2.5)
- 쌍 구성에는 의도한 $\Sigma$ 타입을 명시한다. 같은 두 성분에서 여러 의존 관계를 표현할 수 있어 성분의 타입만으로 원하는 타입을 복원할 수 없기 때문이다. (ATTAPL 2.5)
- $t.1$의 타입은 $S$, $t.2$의 타입은 $[x\mapsto t.1]T$다. 첫 projection의 결과가 두 번째 projection의 타입에 들어간다. (ATTAPL 2.5)
- 쌍의 두 projection을 다시 묶은 값은 원래 쌍과 동치라는 $\eta$ 규칙도 둔다. 존재 타입의 숨긴 표현을 추상적으로 여는 방식과는 구별한다. (ATTAPL 2.5)

## 15.5 Calculus of Constructions.

- 이 장의 Calculus of Constructions(CC)는 $\lambda_{\mathrm{LF}}$에 `Prop`과 증명 타입 족 `Prf`를 더해 표현한다. $p:\operatorname{Prop}$에 대해 $\operatorname{Prf}\ p$는 그 명제의 증명 타입이다. (ATTAPL 2.6)
- $\operatorname{all}\ x:T.p$는 명제의 전칭 정량화다. 그 증명 타입은 $\Pi x:T.\operatorname{Prf}\ p$와 동치여서 명제 정량화와 의존 함수를 연결한다. (ATTAPL 2.6)
- CC는 의존성과 비서술적 정량화를 결합하고 $F_\omega$를 부분 체계로 포함한다. 이 장은 자연수와 동등성을 표현한 뒤 귀납 원리 등 추가 구조가 필요한 지점도 구별한다. (ATTAPL 2.6)

## 15.6 Pure Type Systems

- Pure Type System(PTS)은 항·타입·종류를 하나의 구문 범주로 표현하고 sort로 층위를 분류한다. $\Pi$ 형성 규칙에 허용하는 sort 조합이 어떤 추상화를 만들 수 있는지 정한다. (ATTAPL 2.7)
- Lambda cube는 보통의 항 함수에서 출발하여 다형성, 항에 의존하는 타입, 타입 연산자의 세 방향을 결합한다. CC는 이 세 방향을 모두 갖는다. (ATTAPL 2.7)
- 같은 규칙 틀에서 허용 sort와 $\Pi$ 형성 조건을 바꾸면 여러 체계를 비교할 수 있다. 서로 다른 체계 사이의 사상과 공통 성질도 이 틀에서 다룬다. (ATTAPL 2.7)

## 15.7 의존 타입 프로그래밍과 구현.

- 일반 재귀를 타입 의존에 그대로 허용하면 타입 비교에 종료하지 않는 항 계산이 들어갈 수 있다. 이 장은 Cayenne처럼 판정 불가능성을 받아들이는 방식과 의존 대상을 제한하는 방식을 구별한다. (ATTAPL 2.8)
- Dependent ML은 타입 의존을 지정된 index sort로 제한한다. 제시된 단순화에서는 정수와 선형 부분집합의 제약으로 타입 검사를 환원한다. (ATTAPL 2.8)
- 벡터 패턴 매칭은 빈 경우에 길이가 0이라는 제약을, cons 경우에는 길이가 꼬리 길이보다 1 크다는 제약을 문맥에 추가한다. 분기에서 얻는 사실이 타입 검사에 쓰인다. (ATTAPL 2.8)
- 구현은 약한 머리 정규화, 항의 타입 계산, 타입의 종류 계산, 동치 검사를 상호 재귀 함수로 옮긴다. 정의 전개와 명시적 인자 표시는 이 장의 구현에 포함되며 자동 인자 합성은 포함되지 않는다. (ATTAPL 2.9)

## 교재 대응

- [ATTAPL 2장: Dependent Types](../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf#page=60)

## 막힌점·다음확인

- [ ]
