---
title: "Type Inference"
unit: 12
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec25_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec26_handout.pdf
---

# 12. Type Inference

타입 추론은 식이 요구하는 타입 관계를 모아 해를 구한다. TIFAE에서는 타입 변수와 해를 함께 전달하며, let 다형성은 정의에서 일반화한 타입 변수를 사용할 때마다 새 변수로 구체화한다.

## 12.1 타입 재구성

- 타입 재구성(type reconstruction)은 생략된 타입을 식의 구조와 사용 조건에서 복원한다. TIFAE는 TRFAE의 함수 매개변수와 재귀 함수 타입에 추론 변수를 사용한다.
- 타입 검사와 추론은 같은 제약을 확인하되, 추론에서는 아직 모르는 타입도 해의 일부로 계산한다.
- 수업 판단 $\Gamma,\psi\vdash e:\tau,\psi'$는 초기 해 $\psi$로 시작해 식의 타입 $\tau$와 갱신된 해 $\psi'$를 얻는다는 뜻이다.

## 12.2 타입 변수와 제약

- 타입 변수 $\alpha$는 아직 결정되지 않은 타입을 나타낸다. 해 $\psi$의 $\alpha\mapsto\bullet$는 미정, $\alpha\mapsto\tau$는 해당 타입으로 결정된 상태다.
- 함수 정의에서는 매개변수에 새 타입 변수를 배정한다. 덧셈은 양쪽 타입이 `num`이어야 한다는 제약을 만든다.
- 적용에서 함수 타입은 인자 타입에서 새 결과 타입으로 가는 화살표여야 한다. 함수와 인자에서 얻은 해를 순서대로 전달한 뒤 이 관계를 단일화한다.
- 재귀 함수는 본문을 확인하기 전에 자신의 타입 변수를 환경에 넣는다. 본문 검사에서 얻은 함수 타입과 그 변수가 일치하도록 제약을 푼다.

## 12.3 제약 풀이

- 단일화(unification)는 두 타입을 같게 만드는 해를 구한다. 먼저 `resolve`로 이미 결정된 변수의 연결을 따라가고, 두 화살표는 입력끼리·출력끼리 비교한다.
- 미정 변수는 상대 타입에 연결할 수 있다. 발생 검사(occurs check)는 변수가 연결할 타입 안에 나타나는지 확인하여 순환을 거부한다.
- $\alpha=\text{num}\to\alpha$는 유한한 단순 타입으로 풀 수 없다. 서로 다른 기본 타입을 같게 요구하는 경우도 실패한다.
- 가장 일반적인 단일자(most general unifier)는 다른 모든 해가 그 해의 추가 치환으로 얻어지는 해다. TAPL의 주 타입(principal type)은 이 가장 일반적인 해로 재구성한다. (TAPL 22.4–22.5)

## 12.4 Let 다형성

- 타입 스킴(type scheme) $\forall(\alpha^*).\tau$는 환경에 저장하는 제한된 다형 타입이다. TIFAE의 일반 타입 문법에 System F의 전칭 타입을 추가한 것은 아니다.
- `gen`은 현재 해를 반영한 타입의 자유 변수 중 환경에서 자유롭지 않은 변수만 일반화한다.

$$
\operatorname{gen}(\tau,\Gamma,\psi)
=\forall(\alpha_1,\ldots,\alpha_m).\tau,
\qquad
\{\alpha_1,\ldots,\alpha_m\}
=\operatorname{free}_{\tau}(\tau,\psi)
\setminus\operatorname{free}_{\Gamma}(\Gamma,\psi)
$$

- `inst`는 일반화된 변수들을 매번 새 미정 변수로 바꾼다. 같은 바인딩의 여러 사용이 서로 불필요한 타입 제약을 공유하지 않게 한다.

$$
\dfrac{\Gamma(x)=\tau_\forall\qquad
\operatorname{inst}(\tau_\forall,\psi)=(\tau,\psi')}
{\Gamma,\psi\vdash x:\tau,\psi'}
\quad(\tau\text{-Id})
$$

- `val`은 정의 식을 검사하고 `gen`으로 환경을 확장한 다음 본문을 검사한다. 환경의 자유 변수까지 일반화하면 바깥 매개변수와 공유해야 할 타입 관계를 잃는다.
- 정의 식을 본문의 사용 횟수만큼 다시 검사하는 대입 방식은 같은 검사를 반복한다. 타입 스킴은 정의를 한 번 검사한 결과를 재사용한다. (TAPL 22.7)

## 12.5 HM(X)

- HM(X)는 Hindley–Milner 체계를 제약 체계 X에 대해 매개변수화한다. 타입 관계와 제약의 논리적 해석을 분리하여 여러 제약 언어를 같은 틀에서 다룬다. (ATTAPL 10.2–10.3)
- 판단 $C,\Gamma\vdash t:\sigma$는 제약 가정 $C$와 환경 $\Gamma$ 아래에서 항이 타입 스킴 $\sigma$를 갖는다는 뜻이다. 일반화·구체화도 제약과 자유 변수 조건을 함께 다룬다. (ATTAPL 10.3)
- 제약 생성, 건전성, 제약 풀이는 각각 구분되는 단계다. X를 바꾸더라도 각 단계에서 요구하는 제약 동치 법칙과 조건이 성립해야 한다. (ATTAPL 10.4–10.6)

## 12.6 Rows

- Row는 레이블을 타입에 대응시키는 함수를 유한하게 표현한다. Row 변수는 아직 열거하지 않은 필드들의 정보를 한꺼번에 나타낸다. (ATTAPL 10.8)
- 상수 row $\partial T$와 엄격한 확장 $(\ell:T;R)$로 필드별 타입을 구성한다. 확장은 기존 row의 정의역 밖 레이블을 추가하며 단순 갱신과 구별한다. (ATTAPL 10.8)
- 필드 존재는 `pre`와 `abs`로 타입에 담을 수 있다. 필드 접근의 타입은 필요한 필드가 존재함을 요구하므로 실행 중 존재 검사를 타입 검사로 옮긴다. (ATTAPL 10.8)
- Row의 동치와 단일화는 레이블 순서가 달라도 같은 대응을 나타내는 경우를 다룬다. 모든 레이블을 타입 인자로 일일이 나열하지 않고 레코드 연산의 다형 타입을 표현한다. (ATTAPL 10.8)

## 12.7 추론기 개선

- 제약을 모두 저장한 뒤 푸는 대신, 제약을 얻는 즉시 `unify`를 호출하여 현재 해를 갱신할 수 있다. 이 방식은 별도 제약 목록과 최종 `solve` 순회를 없앤다. (Hong·Ryu 24.5.1)
- 이름이 있는 변수와 해의 사전 대신, 타입 변수 자체가 `Option[Type]`의 가변 칸을 가지게 할 수 있다. `None`은 미정, $\text{Some}(\tau)$는 연결된 타입이며 변수 객체의 공유가 같은 변수라는 사실을 유지한다. (Hong·Ryu 24.5.2)
- 구현 표현이 달라져도 이미 정해진 타입을 해소하고 발생 검사를 거쳐 연결해야 한다. Let 일반화는 현재 연결 상태와 환경의 자유 변수를 함께 반영한다.

## 12.8 단일화를 손으로 돌리기

### 세 함수

$$
\operatorname{resolve}(\tau,\psi)=
\begin{cases}
\operatorname{resolve}(\tau',\psi) & \tau=\alpha,\ \psi(\alpha)=\tau'\\
\operatorname{resolve}(\tau_p,\psi)\to\operatorname{resolve}(\tau_r,\psi) & \tau=\tau_p\to\tau_r\\
\tau & \text{그 밖}
\end{cases}
\qquad
\operatorname{occur}(\alpha,\tau)=
\begin{cases}
\text{true} & \tau=\alpha\\
\operatorname{occur}(\alpha,\tau_p)\lor\operatorname{occur}(\alpha,\tau_r) & \tau=\tau_p\to\tau_r\\
\text{false} & \text{그 밖}
\end{cases}
$$

$\operatorname{unify}(\tau_1,\tau_2,\psi)$는 먼저 $\tau_1'=\operatorname{resolve}(\tau_1,\psi)$, $\tau_2'=\operatorname{resolve}(\tau_2,\psi)$를 구한 뒤 위에서부터 맞는 경우를 쓴다.

| $\tau_1'$, $\tau_2'$의 모양 | 결과 |
|---|---|
| 둘 다 $\text{num}$, 또는 둘 다 $\text{bool}$ | $\psi$ 그대로 |
| 둘 다 화살표 $\tau_{1,p}\to\tau_{1,r}$, $\tau_{2,p}\to\tau_{2,r}$ | 매개변수끼리 먼저, 그 해로 결과끼리: $\operatorname{unify}(\tau_{1,r},\tau_{2,r},\operatorname{unify}(\tau_{1,p},\tau_{2,p},\psi))$ |
| 같은 변수 $\alpha=\alpha$ | $\psi$ 그대로 |
| $\tau_1'=\alpha$이고 $\neg\operatorname{occur}(\alpha,\tau_2')$ | $\psi[\alpha\mapsto\tau_2']$ |
| $\tau_2'=\alpha$이고 $\neg\operatorname{occur}(\alpha,\tau_1')$ | $\psi[\alpha\mapsto\tau_1']$ |
| 그 밖 | 실패 (타입 오류) |

- 표를 읽을 때는 항상 resolve한 뒤의 모양을 본다. $\psi$에서 이미 정해진 변수는 그 타입으로 바뀐 다음에 비교한다.
- 적용 $e_f(e_a)$의 규칙은 $\operatorname{unify}(\tau_a\to\alpha_r,\ \tau_f,\ \psi_a[\alpha_r\mapsto\bullet])$다. "인자 타입 → 새 결과 변수"를 왼쪽, 함수 부분 타입을 오른쪽에 둔다.

### 예: `g => g(2) + 1`

새 변수는 $\alpha$, $\beta$ 순서로 만든다.

| 단계 | 하는 일 | 해 $\psi$ |
|---|---|---|
| 1 | 함수 `g =>`: 매개변수 $g:\alpha$, $\alpha\mapsto\bullet$ | $\alpha\mapsto\bullet$ |
| 2 | `g(2)`: 함수 부분 $g:\alpha$, 인자 $2:\text{num}$, 새 결과 변수 $\beta\mapsto\bullet$ | $\alpha\mapsto\bullet,\ \beta\mapsto\bullet$ |
| 3 | $\operatorname{unify}(\text{num}\to\beta,\ \alpha)$: 오른쪽이 변수 $\alpha$이고 $\text{num}\to\beta$ 안에 $\alpha$가 없다 | $\alpha\mapsto\text{num}\to\beta,\ \beta\mapsto\bullet$ |
| 4 | `+`의 왼쪽: $\operatorname{unify}(\beta,\ \text{num})$: 왼쪽이 미정 변수 $\beta$ | $\alpha\mapsto\text{num}\to\beta,\ \beta\mapsto\text{num}$ |
| 5 | `+`의 오른쪽: $\operatorname{unify}(\text{num},\ \text{num})$ | 그대로 |

- `g(2)`를 검사한 직후의 타입은 $\beta$이고, 이때 $g$를 resolve하면 $\text{num}\to\beta$다.
- 전체 식의 타입은 $\alpha\to\text{num}$이다. 마지막 해로 resolve하면 $\alpha\to\text{num}$은 $(\text{num}\to\beta)\to\text{num}$을 거쳐 $(\text{num}\to\text{num})\to\text{num}$이 된다.
- 해 표에서 $\alpha$의 칸에는 $\text{num}\to\beta$가 그대로 남는다. 해에는 연결만 저장하고, 끝까지 풀어 쓰는 일은 resolve가 한다.
- TIFAE 구현도 같은 해(변수 번호 0, 1)와 같은 최종 타입 `(Number => Number) => Number`를 낸다.

### 발생 검사에 걸리는 예: `x => x(x)`

- $x:\alpha$. `x(x)`에서 함수 부분도 인자도 $\alpha$이고, 새 결과 변수는 $\beta$다.
- $\operatorname{unify}(\alpha\to\beta,\ \alpha)$: 오른쪽이 변수 $\alpha$인데 $\operatorname{occur}(\alpha,\ \alpha\to\beta)$가 참이다. $\alpha=\alpha\to\beta$를 만족하는 유한한 타입은 없다.
- 다른 경우에도 맞지 않으므로 단일화가 실패하고 식은 타입 오류다.

## 수업 정리

- [강의정리본/10_타입추론](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/10_타입추론.md)

## 교재 대응

- [Hong·Ryu 24장: Type Inference](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=264)
- [TAPL 22장: Type Reconstruction](../../_Books/PL_2002_Pierce_TAPL.pdf#page=341)
- [ATTAPL 10장: The Essence of ML Type Inference](../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf#page=404)

## 막힌점·다음확인

- [ ]
