---
title: "Names and Binding"
unit: 3
status: draft
source:
- ../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf
- ../../_Books/PL_2002_Pierce_TAPL.pdf
- ../../_Books/Programming_Languages/Scott Michael, Aldrich Jonathan - Programming Language Pragmatics, 5th Edition - 2025(2).pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec04_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec05_handout.pdf
- ../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/01_Lectures/Lec06_handout.pdf
---

# 03. Names and Binding

이름의 의미는 철자만으로 정해지지 않는다. 정의와 사용의 관계를 스코프가 정하고, 환경은 그 관계에 필요한 값을 전달한다. 이름 없는 표현은 이 관계를 이름 대신 바인딩까지의 거리로 기록한다.

## 03.1 식별자와 바인딩

- 식별자(identifier)는 프로그램 요소를 가리키는 이름이다. 정의하는 바인딩 지점(binding occurrence)과 그 정의를 사용하는 지점(bound occurrence)을 구분한다.
- 자유 식별자(free identifier)는 현재 식에서 자신의 정의를 찾을 수 없는 사용이다. 같은 철자도 어느 식을 기준으로 보느냐에 따라 자유 식별자가 될 수 있다.
- VAE의 `val x = e1; e2`에서 새 `x`의 스코프는 본문 `e2`다. 초기 식 `e1`은 그 새 바인딩의 스코프에 포함되지 않는다.
- 매개변수·지역 변수·함수 이름의 스코프는 언어의 구문마다 따로 정한다. 재귀 함수 이름이 자기 본문에서 보이는 것은 재귀 정의가 제공하는 성질이다.

(COSE212 Lec04–05)

## 03.2 섀도잉

- 섀도잉(shadowing)은 안쪽 정의가 같은 이름의 바깥 정의를 가리는 관계다. 사용 지점에서는 해당 스코프에서 가장 안쪽인 정의를 따른다.
- 두 정의는 별개의 변수다. 안쪽 정의를 처리한 뒤 바깥 식으로 돌아갈 때 바깥 환경의 값은 유지된다.
- 환경을 불변 대응으로 표현하면 새 바인딩을 넣은 환경과 원래 환경을 각각 다른 하위 식에 전달할 수 있다.
- 기존 칸의 내용을 바꾸는 대입과 구분한다. 대입과 메모리의 관계는 [05. State and Memory](05_State_and_Memory.md)에 있다.

(COSE212 Lec04–05)

## 03.3 스코프

- 정적 스코프(static scope)는 사용이 연결되는 정의를 프로그램의 중첩 구조로 정한다. 함수 본문의 자유 이름은 함수를 호출한 곳의 지역 변수로 자동 보충되지 않는다.
- 동적 스코프(dynamic scope)는 호출 시점의 환경을 따라 바깥 이름을 찾는다. 같은 함수 본문도 호출 위치에 따라 다른 바인딩을 사용할 수 있다.
- F1VAE의 정적 스코프 규칙은 함수 본문을 매개변수만 있는 새 환경에서 평가한다. 호출자의 환경을 확장해 본문에 전달하면 동적 스코프 규칙이 된다.
- FVAE에서는 함수 정의 시점 환경을 담은 closure가 정적 스코프를 실현한다. 함수 값의 구조와 적용 규칙은 [04.2 일급 함수와 클로저](04_Functions_and_Lambda_Calculus.md#04.2-일급-함수와-클로저)에 있다.

(COSE212 Lec06–07)

## 03.4 환경

- VAE의 환경 $\sigma$는 식별자를 정수 값에 대응시키는 유한 대응이다. 판단 $\sigma\vdash e\Rightarrow n$은 그 환경에서 식의 결과를 구한다.
- 변수 정의는 초기 식을 기존 환경에서 평가한 뒤 새 바인딩을 본문에 전달한다.

$$
\dfrac{\sigma\vdash e_1\Rightarrow n_1\qquad
\sigma[x\mapsto n_1]\vdash e_2\Rightarrow n_2}
{\sigma\vdash\text{val }x=e_1;\,e_2\Rightarrow n_2}
\quad(\text{Val})
$$

$$
\dfrac{x\in\operatorname{dom}(\sigma)}
{\sigma\vdash x\Rightarrow\sigma(x)}
\quad(\text{Id})
$$

- 환경에 없는 이름에는 Id를 적용할 수 없다. 도출이 없는 지점에 임의의 값이나 새로운 FAIL 평가 규칙을 추가하지 않는다.
- 함수·메모리·타입이 들어오면 이름이 대응하는 대상도 달라진다. 값 환경, 주소 환경, 타입 환경을 같은 대응으로 혼동하지 않는다.

(COSE212 Lec05)

## 03.5 이름 없는 표현

- de Bruijn index는 바인딩된 사용에서 그 정의까지의 함수 추상화 거리를 자연수로 기록한다. 가장 가까운 매개변수는 0이다.
- $\lambda x.x$와 $\lambda y.y$는 모두 $\lambda.0$이 된다. $\lambda x.\lambda y.x$는 $\lambda.\lambda.1$이 된다.
- 거리는 문자열에서 만나는 기호 수가 아니라 AST에서 바깥 바인딩으로 올라가는 경로를 기준으로 센다.
- 바인딩 하나 안으로 들어가면 기존 바깥 이름들의 거리는 1씩 늘고 새 매개변수는 0이 된다. 새 문맥을 앞에 이름을 붙이는 리스트로 구현할 수 있다.
- 이름을 지워도 바인딩 관계를 갱신할 필요는 남는다. 치환에서 필요한 index 이동과 변수 포획 방지는 TAPL 6.2의 shifting·substitution에 대응한다.

(Hong & Ryu 18.1; TAPL 6.1–6.2)

## 03.6 바인딩 시점

- 바인딩 시점(binding time)은 이름과 대상 사이의 대응이 정해지는 시점이다. 더 일반적으로는 구현상의 선택이 확정되는 시점에도 이 말을 쓴다.
- 언어 설계 시점에는 기본 타입과 제어 구문의 의미를, 구현 시점에는 표현 방식 등의 선택을 정할 수 있다.
- 컴파일·링크·적재·실행 시점에도 서로 다른 대응이 정해진다. 함수 호출과 블록 진입은 실행 시점 안에서도 구분되는 경우다.
- 정적·동적이라는 말은 실행 이전과 실행 중이라는 넓은 구분이다. 정적 스코프라는 바인딩 규칙과 어떤 값을 언제 계산하는지는 별개의 질문이다.
- 링크와 적재의 구현은 [Compilers](../../Compilers/README.md)에 연결된다.

(PLP 3.1)

## 수업 정리

- [정리본/2_식별자](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/2_식별자.md)
- [강의정리본/02_식별자](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/02_식별자.md)
- [정리본/3_함수](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/정리본/3_함수.md)
- [강의정리본/03_함수](../../../../../../KU/Coursework/2026_Fall/COSE212_프로그래밍언어/02_Seminars/강의정리본/03_함수.md)

## 교재 대응

- [Hong & Ryu 7, 8.4, 18: 식별자·스코프·이름 없는 표현](../../_Books/Programming_Languages/Hong_Ryu-Introduction_to_Programming_Languages-2023-08-10.pdf#page=80)
- [TAPL 6, 11.5: 이름 없는 항과 let](../../_Books/PL_2002_Pierce_TAPL.pdf#page=99)
- [PLP 3.1, 3.3–3.6: 바인딩 시점과 스코프](../../_Books/Programming_Languages/Scott%20Michael%2C%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics%2C%205th%20Edition%20-%202025%282%29.pdf#page=145)

## 막힌점·다음확인

- [ ]
