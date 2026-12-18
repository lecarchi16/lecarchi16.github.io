---
title: Model Checking
unit: 5
status: 초안
---

# 05. Model Checking

> 초안(Claude). 소절 이름·개관·교재 정리까지만 옮겼고, 소절 본문은 직접 채운다.

## 05.1 시스템 모델

전이 시스템·경로·trace·병행 합성.

## 05.2 성질의 종류

불변식·안전성·활성·공정성.

## 05.3 시간논리

LTL·CTL·CTL*의 구문·의미론·표현력.

## 05.4 자동자 기반 검사

유한·무한 단어·Büchi 자동자.

## 05.5 기호적 검사

BDD·SAT 기반 bounded checking.

## 05.6 축소와 추상화

행동 동등성·추상화·부분 순서 축소.

## 05.7 확장 모델

시간 자동자·확률 시스템.

## 05.8 모델링 도구와 실습

Promela 모델·SPIN 실행·반례 trail 읽기.

## 개관

시스템을 **전이 시스템**(상태와 전이)으로 모델링하고, 성질을 시제 논리로 적어 모든 상태를 검사한다.

- **안전성(safety)** — "나쁜 일이 안 일어난다". 반례가 유한한 실행이다. **불변식**으로 표현된다.
- **활성(liveness)** — "좋은 일이 결국 일어난다". 계속되는 행동을 다룬다. 기대하는 진전을 주장할 때 환경·스케줄링의 **공정성(fairness)** 가정이 필요한지 명시한다.
- **LTL/CTL** — 시간 위의 성질을 적는 논리. LTL 은 하나의 실행 경로, CTL 은 분기 구조를 본다.
- **자동자 기반 LTL 모델 체킹** — 성질의 부정을 자동자로 만들고 시스템과의 곱이 비었는지 본다.
- 병행성에서 특히 유용하다 — 교착·기아처럼 **특정 순서에서 생기는 버그**는 실행 테스트만으로 놓치거나 재현하기 어렵다.

**한계는 상태 폭발**이다. 변수 몇 개만 늘어도 상태가 지수로 는다.
BDD 로 상태 집합을 압축하거나, 깊이를 제한(bounded)해 SAT 로 넘긴다.

→ 무한 범위의 성질이나 구현과 명세의 관계를 증명하려면 연역적 검증과 연결한다. 모델 체킹도 실제 코드에서 추출한 모델을 다룰 수 있다.

## 교재와 읽을 장

**주교재: Christel Baier·Joost-Pieter Katoen, Principles of Model Checking, 2008.** 시간논리·자동자·전이 시스템을 하나의 이론으로 연결하는 기준 교재다. Huth–Ryan 3장 이후의 심화로 배치한다. [저자 공개 목차](https://www-i2.moves.rwth-aachen.de/~katoen/book_toc.pdf), [출판사 소개](https://mitpress.mit.edu/9780262026499/principles-of-model-checking/)

- **2장 Modelling Concurrent Systems:** 전이 시스템과 병행 시스템의 모델.
- **3장 Linear-Time Properties:** 안전성·활성·공정성과 행동의 성질.
- **4장 Regular Properties:** 무한 단어와 자동자 기반 표현.
- **5장 Linear Temporal Logic / 6장 Computation Tree Logic:** LTL·CTL의 구문·의미론과 검사 알고리즘.
- **7장 Equivalences and Abstraction / 8장 Partial Order Reduction:** 행동 동등성, 추상화와 상태 공간 축소.
- **9장 Timed Automata / 10장 Probabilistic Systems:** 시간과 확률을 포함한 확장.

이 분야의 중심은 **모델이 논리식을 만족한다는 관계, 성질의 표현력, 검사 알고리즘의 정확성과 복잡도**다. Appendix A의 형식언어·논리·그래프·복잡도 기초도 연결해서 읽는다.

## 공부 방법

- **Huth·Ryan** (다리) — 명제·술어논리로 몸 풀고 **시간논리(LTL/CTL)** 까지. NuSMV·Alloy를 직접 돌려본다. 여기서 D·E·G 전체 지형을 먼저 잡는다.
- **Baier·Katoen** (검증 본체) — LTL/CTL·Büchi·BDD 체계적으로. 작은 전이시스템 하나를 손으로 모델검사 → 반례 추적까지. 상태폭발을 체감해야 BDD/bounded MC의 이유가 보인다.

**E vs F 감각**: 모델검사(E)=자동+유한상태, 정리증명(F)=수동+무한상태. 실무는 둘을 섞는다 — 이 대비를 2·4단계에서 몸으로 느끼는 게 목표.

## 근거 자료

- COSE419 안가빈: Lec13–22: 전이 시스템·병행·선형 시간 성질·안전/활성·LTL·SPIN·오토마타 기반 LTL
- 교재: Huth–Ryan 3·6장 → Baier–Katoen 2–10장
