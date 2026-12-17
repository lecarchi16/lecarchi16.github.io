---
title: "Effects and Regions"
unit: 16
status: draft
source:
- ../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf
- ../../_Books/Programming_Languages/Scott Michael, Aldrich Jonathan - Programming Language Pragmatics, 5th Edition - 2025(2).pdf
---

# 16. Effects and Regions

값의 타입은 계산 결과를, effect는 그 결과를 얻는 동안 필요한 작용을 나타낸다. Region 체계는 할당 위치와 사용 효과를 연결하여 영역을 해제한 뒤 그 안의 값을 사용하는 일을 막는다.

## 16.1 레이블을 단 타입

- BL은 재귀와 불리언을 갖는 call-by-value 언어다. TL은 값에 레이블을 붙이고 제거하는 연산을 더해 같은 기본 값을 생산 위치에 따라 구별한다. (ATTAPL 3.2)
- $t\ \operatorname{at}\ p$를 평가하면 $\langle v\rangle_p$처럼 레이블을 단 값이 된다. 레이블 제거는 기대한 레이블과 실제 레이블이 일치해야 한다. (ATTAPL 3.2)
- 타입의 레이블은 값이 어디서 만들어져 어느 연산으로 전달되는지를 추적한다. 이후 같은 표기를 region 변수와 할당 위치로 해석한다. (ATTAPL 3.2)

## 16.2 Effect

- Effect 판단 $\Gamma\vdash t:{}^{\varphi}T$는 평가가 효과 $\varphi$를 일으킬 수 있고, 값을 돌려주면 그 타입이 $T$라는 뜻이다. 종료 자체를 보장하는 판단은 아니다. (ATTAPL 3.3)
- 이 장의 효과는 region 변수의 유한 집합이며 빈 효과는 $\varnothing$다. 결과 값의 타입과 계산 중 접근하는 region을 따로 추적한다. (ATTAPL 3.3)
- 함수의 $T_1\to{}^{\varphi}T_2$에는 호출 때 발생할 잠재 효과(latent effect)를 적는다. 함수 값을 만드는 효과와 그 함수를 호출하는 효과는 구별된다. (ATTAPL 3.3)
- 지역 region의 효과는 그 region을 벗어날 때 숨길 수 있다. 반환 타입과 환경에 지역 region이 자유롭게 남지 않아야 하므로 단순히 효과 집합에서 이름만 지우는 것은 허용하지 않는다. (ATTAPL 3.3)

## 16.3 Region 기반 메모리 관리

- Region은 여러 힙 값을 담는 부분 힙이다. 새 영역 생성, 영역 안 값 할당, 영역 전체 해제가 기본 연산이며 개별 값만 골라 해제하지 않는다. (ATTAPL 3.4)
- RAL은 할당 위치, region 추상화·적용, $\operatorname{new}\rho.t$를 명시한다. 지역 영역의 본문을 마치면 의미론에서 그 위치를 해제된 위치 $\bullet$로 치환한다. (ATTAPL 3.4)
- 영역을 해제한 뒤에도 구조 안에 포인터가 남을 수 있다는 사실과 그 포인터를 다시 사용해도 된다는 주장은 다르다. Region 안전성은 해제된 영역의 값을 연산에 사용하는 일을 막는다. (ATTAPL 3.4–3.5)

## 16.4 Tofte–Talpin 타입 시스템.

- RTL의 $\Gamma\vdash t:{}^{\varphi}T$에서 $\varphi$는 평가 동안 살아 있어야 하는 영역을 나타낸다. 함수 타입에는 closure의 할당 위치와 호출의 잠재 효과가 함께 들어간다. (ATTAPL 3.5)
- 함수 적용은 closure 위치가 현재 효과에 포함되고 잠재 효과도 현재 효과로 허용되는지 검사한다. 함수 인자와 결과의 타입만 일치시키는 것으로는 충분하지 않다. (ATTAPL 3.5)
- `new`는 환경과 결과 타입에 나타나지 않는 지역 region을 외부 효과에서 제거한다. 아래의 $\varphi,\rho$는 효과 집합에 $\rho$를 포함한 표기다. (ATTAPL 3.5)

$$
\dfrac{\Gamma\vdash t:{}^{\varphi,\rho}T\qquad
\rho\notin\operatorname{frv}(\Gamma,T)}
{\Gamma\vdash\operatorname{new}\rho.t:{}^{\varphi}T}
\quad(\mathrm{RT\text{-}New})
$$

- 타입·region·effect 다형성이 고차 함수의 효과를 전달한다. 이 장의 RTL은 원래 Tofte–Talpin 체계보다 일반적인 정량화를 허용하며, 원래 체계의 제한은 추론을 단순하게 하는 데 쓰인다. (ATTAPL 3.5)
- Type soundness는 잘 타입된 프로그램이 메모리 오류로 막히지 않는다는 성질을 준다. 이 장은 치환, 보존, 진행의 순서로 이를 정리한다. (ATTAPL 3.5)

## 16.5 Region 추론.

- Region 추론은 영역 표기가 없는 BL 항 $t$에서 표기를 지우면 다시 $t$가 되고 region 타입 검사를 통과하는 항 $t'$를 만든다. 안전성 검사와 표기 생성은 별개 단계다. (ATTAPL 3.6)
- 전체 계산 동안 하나의 영역만 유지하는 표기도 가능하지만 일찍 회수하지 못한다. 안전한 표기가 존재하는지와 언제 회수하는 표기를 찾는지는 다른 문제다. (ATTAPL 3.6)
- 제시된 추론은 typing 유도를 구성하며 타입·region·effect 위치를 단일화하고 포함 제약을 수집한다. 재귀 함수의 효과에는 반복 계산과 종료 조건이 필요하다. (ATTAPL 3.6)
- 이 장은 추론 알고리즘들의 제한된 완전성 결과를 구별한다. 모든 안전한 프로그램에서 최적 메모리 동작을 찾는다고 일반화하지 않는다. (ATTAPL 3.6)

## 16.6 더 강한 모델과 실제 시스템.

- 어휘적 `new`의 수명은 식 평가의 계층에 묶인다. 반복 계산에서는 이전 세대 값이 남거나 영역 해제 때문에 꼬리 호출이 유지되지 않는 문제가 생길 수 있다. (ATTAPL 3.7)
- ML Kit의 region resetting은 영역 자체를 유지하면서 내용 전체를 회수한다. 다른 모델들은 할당·해제를 분리하거나 region handle을 조작하여 수명을 식 구조와 분리한다. (ATTAPL 3.7)
- ML Kit은 region 추론에 저장 방식·크기 분석 등을 결합하고, Cyclone은 C 계열 언어에서 힙·stack·동적 region과 타입 검사를 결합한 사례다. 이는 해당 장에서 설명하는 시스템 구성이다. (ATTAPL 3.8)
- Region 사용 횟수와 handle 관리의 관계는 [하위 구조 타입](14_Substructural_and_Resource_Types.md)으로 연결된다. (ATTAPL 3.7)

## 16.7 파일과 입출력

- 입출력(I/O)은 프로그램과 외부 세계의 통신이다. 상호작용형 입출력은 사용자·장치와의 교환을, 파일 입출력은 외부 저장 자료의 읽기·쓰기를 다룬다. (PLP 8.7)
- 임시 파일은 한 번의 프로그램 실행 동안 사용하고, 영속 파일은 실행 전후에도 정보를 유지한다. 이 구분은 값이 실행 중 메모리에 존재하는 방식과 별개다. (PLP 8.7)
- 언어는 파일 타입과 특수 구문을 직접 제공하거나 라이브러리의 추상 파일 타입과 연산으로 입출력을 제공할 수 있다. 텍스트 입출력은 문자 표현과 내부 값 사이의 변환도 포함한다. (PLP 8.7)
- 효과 체계가 관찰 대상으로 삼는 작용은 분석의 목적에 따라 정한다. 파일 읽기·쓰기는 외부 작용의 사례이며, 앞 절의 유한 region 집합 모델과 동일한 효과 문법으로 간주하지 않는다. (ATTAPL 3.3; PLP 8.7)

## 교재 대응

- [ATTAPL 3장: Effect Types and Region-Based Memory Management](../../_Books/PL_2005_Pierce_AdvancedTopicsTAPL.pdf#page=102)
- [PLP 8.7: Files and Input/Output](../../_Books/Programming_Languages/Scott%20Michael%2C%20Aldrich%20Jonathan%20-%20Programming%20Language%20Pragmatics%2C%205th%20Edition%20-%202025%282%29.pdf#page=469)

## 막힌점·다음확인

- [ ]
