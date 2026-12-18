---
title: Formal Specification and Refinement
unit: 7
status: 초안
---

# 07. Formal Specification and Refinement

> 초안(Claude). 소절 이름·개관·교재 정리까지만 옮겼고, 소절 본문은 직접 채운다.

## 07.1 관계적 명세

집합·관계·제약으로 구조를 기술한다.

## 07.2 행동 명세

상태·행동·시간적 성질.

## 07.3 정제

추상 명세와 구체 시스템의 연결.

## 07.4 대응 관계

simulation·행동 포함·의미 보존.

## 07.5 명세 체계의 비교

TLA+·관계 논리·프로그램 논리.

## 교재와 읽을 장

이 부분은 공통 입문 이후 선택하는 확장이다. 서로 다른 명세 체계와 행동 동등성의 개념을 비교한다.

- **Leslie Lamport, Specifying Systems:** 상태와 행동, 불변식, 시간적 성질, 공정성, refinement. [저자 공개 교재](https://lamport.azurewebsites.net/tla/book.html)
- **Daniel Jackson, Software Abstractions:** 집합·관계·논리로 구조를 명세하고 분석하는 관점. [저자 교재 안내](https://alloytools.org/book.html)
- **Robin Milner, Communicating and Mobile Systems: the π-calculus:** 동시 프로세스, 통신, 이동성과 행동 동등성. 

정제·시뮬레이션·bisimulation은 추상 명세와 구체 시스템 또는 두 시스템의 행동을 연결하는 이론으로 이어진다. 이 분야의 기초는 논리·의미론·전이 시스템이다.

## 공부 방법

**TLA+ 또는 Alloy** (명세) — 분산/동시 시스템(TLA+) 또는 구조/데이터(Alloy)를 명세하고 내장 검사기로 돌린다. G가 E·F의 입력임을 실습으로 확인.

## 근거 자료

- 교재: Specifying Systems, Software Abstractions
- 관련: 컴파일러 정확성(의미 보존 증명)은 [Compilers](/cs/domain/Languages/Compilers)에, semantic equivalence 증명은 [Programming Languages](/cs/domain/Languages/Programming_Languages)에 있고, 그쪽에서도 이 단원으로 링크한다.
