---
title: Common Foundations
unit: 0
status: 초안
---

# 00. Common Foundations

> 초안(Claude). 소절 이름·개관·교재 정리까지만 옮겼고, 소절 본문은 직접 채운다.

## 00.1 수학적 기반

집합·관계·귀납법·재귀적 정의.

## 00.2 논리

명제·술어논리, 구문과 의미론, 충족가능성·타당성.

## 00.3 프로그램 의미론

상태·전이, 운영·표시·공리적 의미론.

## 00.4 명세와 정확성

사전·사후조건, 불변식, 부분·전체 정확성.

## 00.5 이론적 한계

건전성·완전성·결정가능성·복잡도.

## 검증 방법 개관

이 분야는 **어떤 대상의 어떤 성질을, 어떤 가정 아래 확인하는가**를 다룬다. 각 방법은 다른 범위와 비용을 가진다. 검사한 성질·모델·환경이 다르므로 단순한 강도 서열로 읽지 않는다.

| 방법 | 말할 수 있는 것 | 한계 |
| :--- | :--- | :--- |
| 테스팅 | 관측한 결과가 판정 조건을 만족한다 | 입력·관측·판정 기준 밖은 남는다 |
| 건전한 정적 분석 | 분석 가정 아래 특정 오류가 없다 | 근사로 헛경보가 생길 수 있다 |
| 모델 체킹 | 검사한 모델의 성질이 참이다 | 상태·깊이·모델의 범위를 확인해야 한다 |
| 연역적 검증 | 가정과 의미론 아래 명세를 만족한다 | 명세·불변식·주변 구성요소를 확인해야 한다 |

## 겹치는 개념

| 공유 개념 | 겹치는 단원 | 어디서 배우나 |
|---|---|---|
| 시간논리(LTL/CTL) | 00 ∩ 05 | Baier–Katoen·Huth–Ryan에 내장 (전용서 Manna–Pnueli는 심화) |
| SAT/SMT 판정 엔진 | 04 → 05·06 | Bradley–Manna (모델 체킹·정리 증명 공용 엔진) |
| Hoare 논리 / 공리적 의미론 | 06 ∩ 00 ∩ PL 의미론 | Software Foundations·Winskel·Apt |
| 모델 체킹 | 05 ∩ 07 ∩ 08 | 05(본체)·07(TLA+ TLC·Alloy)·08(CSP/FDR) |
| 정제(refinement) | 07 ∩ 08 | Z·Event-B·VDM·CSP |
| bisimulation | 08 ∩ 05 | Milner·Hoare, Baier–Katoen에 내장 |

## 교재와 읽을 장

**주교재: Michael Huth·Mark Ryan, Logic in Computer Science, 2판, 2004.** 논리에서 프로그램 검증과 모델 체킹으로 넘어가는 공통 입문 교재다. [Cambridge 공식 목차](https://assets.cambridge.org/97805215/43101/frontmatter/9780521543101_frontmatter.pdf)

- **1장 Propositional logic:** 자연연역, 논리식의 의미론, 건전성·완전성, 정규형, 충족가능성과 타당성.
- **2장 Predicate logic:** 양화사, 대입, 모델과 의미론적 귀결, 술어논리의 결정불가능성.
- **4장 Program verification:** Hoare triple, 부분·전체 정확성, 정확성 증명 규칙과 계약.
- **3장 Verification by model checking:** 시간논리와 모델 검사 알고리즘으로 분기.
- **6장 Binary decision diagrams:** 불 함수 표현과 기호적 모델 검사 심화. 5장의 양상논리·지식논리는 선택 심화다.

**의미론 보충: Nipkow·Klein, Concrete Semantics, 2014.** Part II의 IMP, Denotational Semantics, Hoare Logic, Abstract Interpretation을 연결해서 읽는다. 운영·표시·공리적 의미론과 프로그램 분석의 관계를 배운다. 출판사는 Part II를 Isabelle 증명언어에 익숙하지 않아도 읽을 수 있다고 설명한다. [공식 목차·설명](https://link.springer.com/book/10.1007/978-3-319-10542-0), [저자 공개 본문](https://concrete-semantics.org/)

- **공통 수학:** 집합·관계·함수, 명제와 술어, 수학적 귀납법, 재귀적 정의.
- **프로그램 이해:** 변수·상태·제어 흐름, 간단한 명령형 프로그램을 읽을 수 있는 능력.
- **모델 체킹 심화:** 그래프·자동자·형식언어, 알고리즘과 복잡도.
- **프로그램 분석 심화:** 프로그램 의미론과 격자·고정점. 일부 강의는 컴파일러 기초를 선수로 요구한다.
- **통계적 평가:** 확률변수·기댓값·분산, 표본과 추정, 기본 통계적 추론.

이 목록은 학습을 위한 준비 항목이다. 각 교재가 모두 같은 선수 조건을 강제하는 것은 아니다.

## 하드웨어 검증과의 관계

논리 → SAT/SMT → 모델 체킹의 사다리는 **회로 검증에서도 그대로 쓴다.**
등가성 검사·성질 검증(SVA)·정형 검증이 같은 도구를 쓴다.
소프트웨어냐 회로냐가 다를 뿐 형식기법의 척추는 하나다.

하드웨어 검증은 이 분야에서 분리했다(`Computer_Architecture/_Guides/08_HW_Verification.md`).

## 근거 자료

- COSE419 오학주: Lec4 명제논리, Lec6 1차 논리, Lec8 프로그램 명세
- 교재: Huth–Ryan 1·2·4장, Concrete Semantics Part II
- 관련: 운영·표시 의미론과 type soundness를 언어 쪽에서 쓰는 내용은 [Programming Languages](/cs/domain/Languages/Programming_Languages)에 있고, 그쪽에서도 이 단원으로 링크한다.
