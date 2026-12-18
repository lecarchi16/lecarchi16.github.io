---
title: Deductive Verification
unit: 6
status: 초안
---

# 06. Deductive Verification

> 초안(Claude). 소절 이름·개관·교재 정리까지만 옮겼고, 소절 본문은 직접 채운다.

## 06.1 Hoare 논리

단언·triple·증명 규칙.

## 06.2 부분 정확성

프로그램이 종료한 경우의 성질.

## 06.3 전체 정확성

부분 정확성과 종료의 연결.

## 06.4 반복과 불변식

초기 성립·보존·사후조건.

## 06.5 최약 전제

weakest precondition·verification condition.

## 06.6 확장 프로그램

재귀·매개변수·객체지향 프로그램의 증명.

## 06.7 증명 체계

증명 규칙의 건전성과 명세·의미론의 관계.

## 06.8 계약과 모듈러 검증

사전조건은 호출자의 의무, 사후조건은 피호출자의 약속. 호출 단위로 증명한다.

## 06.9 자동 연역 검증 도구

중간 언어와 솔버(Viper·Nagini, Silicon·Carbon), 증명 실패 읽기.

## 06.10 모델 체킹과의 비교

반례 trace 대 증명 실패, 약한 명세는 나쁜 코드도 통과시킨다.

## 개관

프로그램에 **명세를 달고 증명 의무를 뽑아 푼다.**

- **Hoare 논리** `{P} C {Q}` — 사전조건·사후조건. 각 구문마다 규칙이 있다.
- **최약 전제(wp)** — 뒤에서 앞으로 계산해 증명 의무를 만든다.
- **루프 불변식** — 중요한 증명 의무다. 사람이 작성하거나 도구·AI가 후보를 제안할 수 있지만,
	초기 성립·보존·사후조건 연결을 검사하고 원래 의도와 맞는지도 확인해야 한다.
- **증명 보조기**(Coq·Isabelle) — 증명을 기계가 검사한다. 사람이 전술로 이끌고 기계가 확인한다.

의미론이 여기서 바닥이 된다 — `{P} C {Q}` 가 참이라는 것 자체가 **C 의 의미론에 대한 진술**이다.

---

## 성과

- **CompCert** — C 컴파일러가 의미를 보존함을 Coq 로 증명. 컴파일러와 검증이 만나는 지점.
- **seL4** — 마이크로커널의 기능 정확성 증명.
- **SPIN·TLA+** — 프로토콜·분산 알고리즘 설계 단계에서 병행성 결함을 잡는다.

## 교재와 읽을 장

**주교재: Krzysztof R. Apt·Frank S. de Boer·Ernst-Rüdiger Olderog, Verification of Sequential and Concurrent Programs, 3판, 2009.** 프로그램 종류에 따른 의미론·단언·증명 규칙을 체계적으로 배우는 교재다. [공식 목차](https://link.springer.com/book/10.1007/978-1-84882-745-5), [CWI 무료 최종본](https://ir.cwi.nl/pub/14569)

- **입문 경로:** Preliminaries → While Programs → Recursive Programs → Recursive Programs with Parameters.
- **병행성 확장:** Disjoint Parallel Programs, Parallel Programs with Shared Variables, Parallel Programs with Synchronization.
- **추가 심화:** Object-Oriented Programs, Nondeterministic Programs, Distributed Programs, Fairness.

부분·전체 정확성, Hoare 논리, 불변식, 종료, 건전한 증명 규칙, 간섭과 병행성의 성질을 읽는다. Huth–Ryan 4장에서 정확성의 기본 관계를 익힌 뒤 확장한다.

**대안 교재:** Concrete Semantics Part II의 Hoare Logic과 Abstract Interpretation은 의미론을 중심으로 검증·분석을 연결한다. [Software Foundations](https://softwarefoundations.cis.upenn.edu/)의 Logical Foundations와 Programming Language Foundations도 논리·귀납법·의미론·Hoare 논리의 보충 자료다.

## 공부 방법

**Concrete Semantics(Isabelle) 또는 Software Foundations(Coq)** (증명) — 정리증명기로 Hoare논리·타입안전성을 **막힘 없이 닫힐 때까지** 증명. 읽기만으론 안 됨, 무조건 손으로.

## 근거 자료

- COSE419 안가빈: Lec23 연역 검증(기말 범위)
- COSE419 오학주: Lec9 부분 정확성, Lec10 전체 정확성
- 교재: Huth–Ryan 4장 → Apt–de Boer–Olderog
