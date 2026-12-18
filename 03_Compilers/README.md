# 01. Compilers (컴파일러) — 공부방

> 체인 [[Roadmap_Languages_Claude]]. 외부강의 보며 `notes/`에 자기 말 정리, `exercises/`에 직접 구현. 파서·IR 변환은 작은 언어로 직접 짜볼 때까지.

## 개요

소스 프로그램을 단계별로 IR·기계어로 번역 — 언어 의미론을 실제 코드로 구현하고 의미를 보존한다.

정적 분석·추상해석·컴파일러 정확성의 검증 쪽 개념은 [Verification 03 Program Analysis](/cs/domain/Languages/Verification/03_Program_Analysis)과 [Verification 07 Formal Specification and Refinement](/cs/domain/Languages/Verification/07_Formal_Specification_and_Refinement)에서 다룬다.

## 단원 구조

<!-- 옛 학습순서에서 옮긴 목록. 교재·강의 대조 전 -->

| 번호 | 구분 | 단원 | 중심 대상 |
|---|---|---|---|
| 01 | 프론트엔드 | Lexing | 정규언어·토큰 |
| 02 | 프론트엔드 | Parsing | CFG·LL·LR |
| 03 | 프론트엔드 | Semantic Analysis | AST·의미 분석·타입 검사 |
| 04 | 미들엔드 | IR and Translation | IR·번역 |
| 05 | 미들엔드 | Dataflow and Optimization | 데이터플로·최적화 |
| 06 | 백엔드 | Code Generation | 코드 생성·레지스터 할당 |

## 교재
- **Alfred V. Aho, Monica S. Lam, Ravi Sethi, Jeffrey D. Ullman, _Compilers: Principles, Techniques, and Tools_ (2nd ed, 2006)** — Dragon book, 렉싱·파싱 표준 레퍼런스.
- **Keith D. Cooper, Linda Torczon, _Engineering a Compiler_ (2nd ed, 2012)** — 현대 컴파일러 메인 교과서, IR·최적화 중심.
- **Andrew W. Appel, _Modern Compiler Implementation in ML/Java/C_** — 프론트엔드→백엔드 직접 구현 프로젝트형.
- **Steven S. Muchnick, _Advanced Compiler Design and Implementation_ (1997)** — 최적화·데이터플로우 대학원 심화.
- **Robert Nystrom, _Crafting Interpreters_ (2021)** — 인터프리터 직접 구현 입문. [무료 온라인]
- **Jeremy G. Siek, _Essentials of Compilation_ (2023)** — 점진적 컴파일러 구현(Racket/Python). [무료]

## KU 과목

- **COSE312 컴파일러** — 영강.
