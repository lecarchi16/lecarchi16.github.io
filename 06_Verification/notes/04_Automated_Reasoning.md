---
title: Automated Reasoning
unit: 4
status: 초안
---

# 04. Automated Reasoning

> 초안(Claude). 소절 이름·개관·교재 정리까지만 옮겼고, 소절 본문은 직접 채운다.

## 04.1 명제논리 판정

CNF·SAT·DPLL·CDCL.

## 04.2 SMT의 구성

이론과 명제 탐색·DPLL(T).

## 04.3 이론별 판정

등식·산술·비트벡터·배열.

## 04.4 판정 절차의 결합

서로 다른 이론의 연결.

## 04.5 양화사와 귀납

양화된 논리식·불변식 생성.

## 04.6 판정과 증명

알고리즘의 정확성·종료·적용 가능한 범위.

## 개관

무엇을 증명할지부터 형식으로 적어야 한다.

- **명제/1차 논리** — 자연 연역, 충족가능성과 타당성의 구분.
- **SAT** — CNF 로 바꾸고 DPLL/CDCL 로 푼다. NP-완전이지만 실무 문제는 잘 풀린다.
- **SMT** — SAT 에 이론(정수 산술·배열·비트벡터·EUF)을 얹는다. Z3.
	프로그램 조건을 식으로 옮겨 기호 실행·자동 증명과 일부 모델 체킹의 엔진으로 사용한다.

→ 이제 상태 공간을 훑을 도구가 생겼다.

## 교재와 읽을 장

**주교재: Aaron R. Bradley·Zohar Manna, The Calculus of Computation, 2007.** 논리의 판정 절차와 순차 프로그램의 정확성 이론을 연결한다. [Springer 공식 목차](https://link.springer.com/book/10.1007/978-3-540-74113-8)

- **Foundations:** 명제논리, 1차논리, 1차 이론, 귀납법, 프로그램 정확성의 기계적 규칙과 증명 전략.
- **Algorithmic Reasoning:** 양화·비양화 선형 산술, 등식과 자료구조, 판정 절차의 결합, 배열, 불변식 생성.

핵심은 충족가능성과 타당성의 구분, 결정가능한 이론, 논리식과 프로그램 성질의 연결, 판정 알고리즘의 정확성이다.

**심화 보충: Daniel Kroening·Ofer Strichman, Decision Procedures: An Algorithmic Point of View, 2판.** SAT, SMT, DPLL(T)를 중심으로 등식·미해석 함수, 선형 산술, 비트벡터, 배열, 포인터와 양화된 논리식을 다룬다. [저자 공식 소개](https://www.decision-procedures.org/), [공식 목차](https://www.decision-procedures.org/toc/)

## 공부 방법

**Bradley·Manna** (엔진) — SAT(DPLL/CDCL)·SMT(EUF·산술·배열) 판정절차. **Z3로 직접 식 풀기**. 모델검사·정리증명 둘 다의 밑돌이라 여기서 끊으면 안 됨.

## 근거 자료

- COSE419 오학주: Lec5 SMT solver 활용, Lec7 1차 이론
- 교재: Bradley–Manna, Decision Procedures
