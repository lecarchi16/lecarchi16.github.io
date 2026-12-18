---
title: Program Analysis
unit: 3
status: 초안
---

# 03. Program Analysis

> 초안(Claude). 소절 이름·개관·교재 정리까지만 옮겼고, 소절 본문은 직접 채운다.

## 03.1 분석의 의미론

구체 실행·분석 정보·건전성·정밀도.

## 03.2 순서와 고정점

격자·단조 함수·고정점 계산.

## 03.3 자료 흐름 분석

흐름 방정식·분석 틀·함수 간 분석.

## 03.4 제약 기반 분석

제약의 생성과 해결·제어 흐름 분석·포인터 분석.

## 03.5 추상해석

추상 도메인(부호·구간·관계형)·갈루아 연결·근사·widening/narrowing.

## 03.6 타입과 효과

타입·효과 체계에 의한 분석.

## 03.7 기호 실행

기호 상태·경로 조건·제약과 경로 폭발·concolic 실행.

## 개관

프로그램을 모델링해 분석한다. 건전한 근사 분석에서는 모델링한 모든 실행을 포함하도록 값을 추상화한다. 모든 정적 분석 도구가 이런 보장을 제공하는 것은 아니다.

- **추상 해석**: 구체 의미(모든 실행)와 추상 의미를 **갈루아 연결**로 잇고,
  추상 쪽에서 **고정점 반복**으로 답을 얻는다. 구간·부호·다면체가 흔한 도메인.
- **건전성 vs 완전성**: 오류가 없다고 하면 진짜 없어야 한다(건전). 대신 **안전한 프로그램을
  거절할 수 있다**(헛경보). 실무에서 정적 분석기가 욕먹는 이유가 이 헛경보다.
- 컴파일러의 데이터 흐름 분석이 같은 틀이다 — **CFG 위 고정점 계산.**
  타입 시스템도 넓게 보면 여기 속한다.

→ 근사 말고 정확히 답하려면 상태를 다 훑어야 한다.

## 컴파일러와의 관계

**선수가 아니라 이웃이다.** CFG·데이터 흐름 분석·추상 해석을 공유한다.
컴파일러는 그 도구로 **의미를 보존**하려 하고, 검증은 같은 도구로 **명세 만족을 증명**하려 한다.
목적이 다를 뿐 계산하는 것은 비슷하다.

## 교재와 읽을 장

**주교재: Flemming Nielson·Hanne Riis Nielson·Chris Hankin, Principles of Program Analysis, 1999.** 프로그램의 동적 행동을 정적으로 근사하는 주요 접근을 의미론과 알고리즘 관점에서 통합한다. 석사·박사 수준의 이론 교재다. [Springer 공식 소개·목차](https://link.springer.com/book/10.1007/978-3-662-03811-6)

1. **Introduction:** 분석 문제와 공통 기반.
2. **Data Flow Analysis:** 자료 흐름과 분석 정보의 전파.
3. **Constraint Based Analysis:** 제약으로 기술하는 분석.
4. **Abstract Interpretation:** 구체·추상 의미의 관계와 안전한 근사.
5. **Type and Effect Systems:** 타입·효과 체계를 이용한 분석.
6. **Algorithms:** 분석을 계산하는 알고리즘.

핵심 이론은 격자, 단조 함수, 고정점, 근사, 건전성, 정밀도다. Introduction과 Data Flow Analysis를 먼저 읽고 나머지 접근을 비교한다.

**무료 강의노트: Anders Møller·Michael I. Schwartzbach, Static Program Analysis.** 격자·고정점과 데이터흐름, 포인터 분석, 추상해석을 설명한다. 이 강의의 공식 안내는 컴파일러 기초를 선수로 명시한다. [강의·자료 안내](https://cs.au.dk/~amoeller/spa/), [공개 PDF](https://cs.au.dk/~amoeller/spa/spa.pdf)

## 근거 자료

- COSE419 오학주: Lec3 concolic, Lec11 정적 분석 개요, Lec12 interval, Lec13 relational, Lec14 pointer
- 교재: Nielson–Nielson–Hankin, Static Program Analysis
- 관련: 컴파일러 강의의 의미 분석(부호·구간·옥타곤 추상해석)과 데이터플로우 활용은 [Compilers](/cs/domain/Languages/Compilers)에, 정적 분석으로서의 타입은 [Programming Languages](/cs/domain/Languages/Programming_Languages)에 있고, 두 분야에서도 이 단원으로 링크한다.
