---
title: "Substructural and Resource Types"
unit: 14
status: draft
source:
- ../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf
---

# 14. Substructural and Resource Types

구조 규칙은 환경에 있는 가정을 버리고, 복제하고, 순서를 바꿀 수 있는지를 정한다. 이를 제한하면 타입이 값의 사용 횟수와 순서를 추적하여 메모리와 다른 자원의 사용을 제어한다.

## 14.1 구조 규칙

- 교환(exchange)은 환경의 가정 순서를 바꾸고, 약화(weakening)는 사용하지 않는 가정을 더하며, 축약(contraction)은 같은 타입의 두 가정을 한 가정으로 합친다. 보통의 단순 타입 람다 계산은 세 성질을 모두 갖는다. (ATTAPL 1.1)
- 하위 구조 타입 체계(substructural type system)는 이 성질 중 일부를 허용하지 않도록 설계한다. 무엇을 제한하느냐에 따라 값 사용의 의무가 달라진다. (ATTAPL 1.1)
- 선형(linear)은 교환만 허용하여 정확히 한 번, affine은 교환·약화를 허용하여 최대 한 번 사용한다. Relevant는 교환·축약을 허용하여 최소 한 번 사용한다. (ATTAPL 1.1)
- Ordered 체계는 세 성질을 모두 제한하여 사용 횟수와 순서를 함께 통제한다. unrestricted는 세 성질을 모두 허용한다. (ATTAPL 1.1)

## 14.2 선형 타입 시스템

- ATTAPL의 선형 언어는 `lin`과 `un` 한정자를 둔다. `lin` 값은 제거 연산에서 한 번 사용하며 해당 의미론에서는 그때 저장 공간을 회수한다. (ATTAPL 1.2)
- 환경 분할 $\Gamma_1\circ\Gamma_2$는 선형 가정을 두 부분식 중 한쪽에 배정하고 unrestricted 가정은 공유한다. 함수 적용과 쌍 구성은 이 분할로 자원의 중복 사용을 막는다. (ATTAPL 1.2)
- 조건식의 두 분기는 같은 남은 자원을 검사한다. 구문상 양쪽에 변수가 나타나더라도 실제로 실행되는 분기는 하나이므로 각 경로에서 한 번 사용한다. (ATTAPL 1.2)
- `split`은 쌍을 한 번 사용하여 두 성분을 꺼낸다. 두 번의 독립적인 projection으로 선형 쌍을 다시 사용하는 일을 피한다. (ATTAPL 1.2)
- 재사용 가능한 closure가 선형 값을 품으면 그 값을 복제하거나 버릴 수 있다. 포함 조건은 unrestricted closure가 unrestricted 자유 변수만 포획하도록 제한한다. (ATTAPL 1.2)
- 알고리즘적 판단 $\Gamma_{\mathrm{in}}\vdash t:T;\Gamma_{\mathrm{out}}$는 자원을 미리 추측해 분할하는 대신 사용 후 남은 환경을 돌려준다. 선형 변수의 도입 지점에서 반드시 소비되었는지 확인한다. (ATTAPL 1.2)

## 14.3 확장과 변형.

- 합 타입과 재귀 타입에도 한정자를 결합할 수 있다. `case`는 실행되는 분기에 자원을 전달하고 `roll`·`unroll`은 재귀 구조의 접기와 펼치기를 다룬다. (ATTAPL 1.3)
- 재귀 함수는 포획한 환경을 반복해서 사용한다. 이 장의 재귀 closure는 선형 자유 변수를 포획하지 않는 unrestricted 값으로 제한한다. (ATTAPL 1.3)
- 리스트의 연결 구조를 선형으로 두면서 원소 타입은 선형 또는 unrestricted로 둘 수 있다. 자료구조의 연결부와 원소의 사용 의무를 따로 정한다. (ATTAPL 1.3)
- Reference counting 확장은 동적 참조 수와 명시적 증가·감소를 의미론에 넣는다. 참조 수가 1일 때의 사용과 여러 참조가 남았을 때의 사용을 구별한다. (ATTAPL 1.3)

## 14.4 순서 타입 시스템

- 순서 타입 체계는 `ord`·`lin`·`un`을 함께 사용한다. Ordered 가정의 상대 순서를 유지하며 각 제어 경로에서 한 번 사용한다. (ATTAPL 1.4)
- 저장소는 힙과 stack으로 나뉜다. Ordered 값은 stack 꼭대기에 있을 때 사용하고 제거하므로, 가장 나중에 들어온 값부터 회수한다. (ATTAPL 1.4)
- 환경 분할도 ordered 가정의 연속된 순서를 보존한다. 평가될 부분식의 순서와 stack의 위·아래 관계가 typing 규칙에 반영된다. (ATTAPL 1.4)
- 힙 객체에 stack 객체를 무제한 넣으면 회수 이후 접근이 생길 수 있다. 한정자 사이의 포함 조건이 이러한 탈출을 제한한다. (ATTAPL 1.4)

## 14.5 응용

- 메모리 응용에서는 마지막 사용과 회수 가능 시점을 타입으로 연결한다. 일반적인 자동 회수 방식은 [메모리 관리](06_Memory_Management.md)에서 다룬다. (ATTAPL 1.2–1.4)
- 시간 자원 응용은 affine 사용과 자료를 만들기 위한 별도 자원 타입을 결합한다. 이 장의 iterator는 리스트 성분을 해체할 때 얻은 자원으로 새 성분을 만들도록 제한한다. (ATTAPL 1.5)
- Affine 제한만으로 모든 프로그램의 다항 시간 실행이 따라오지는 않는다. 자료 크기를 늘리는 iterator와 고차 함수의 복제를 함께 제한하는 해당 언어의 조건이 필요하다. (ATTAPL 1.5)
- 사용 횟수 정보가 연결되는 최적화는 [Compilers](../../Compilers/README.md)로 이어진다. (ATTAPL 1.5)

## 교재 대응

- [ATTAPL 1장: Substructural Type Systems](../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf#page=18)

## 막힌점·다음확인

- [ ]
