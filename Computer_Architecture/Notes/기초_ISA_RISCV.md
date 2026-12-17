---
id: 기초_ISA_RISCV
title: RISC-V ISA — 레지스터·확장·호출규약
type: concept
domain: [fundamentals]
status: reviewed
source: ['RISC-V ISA Manual, Document Version 20260623-intermediate (Vol.I Unprivileged + Vol.II Privileged 통합본)', 'RISC-V ELF psABI — riscv-cc.adoc (calling convention)']
related: [기초_ISA_명령어집합, 기초_ISA_ARM, 기초_ISA_x86, 기초_특권모드_보호, 01_DSA_도메인특화아키텍처]
legacy_cross_link_note: COSE222_컴퓨터구조(2026-2, 김영근, DDCA RISC-V edition 사용)
---

# RISC-V ISA — 레지스터·확장·호출규약

> AI 초안, 1차자료(RISC-V ISA Manual·psABI) 대조 완료(2026-10-02, Claude 서브에이전트가 PDF·원문 직접 대조) — 최종 사람 검증은 아직.
> 인코딩 포맷(R/I/S/B/U/J)과 5단계 실행 사이클은 [[기초_ISA_명령어집합]]에서 다뤘으므로
> 여기서는 중복하지 않고 RISC-V 고유의 레지스터·확장·호출규약만 다룬다.

## 레지스터 파일
- 정수 레지스터 32개(x0~x31), RV64면 각각 64비트 폭.
- **x0은 하드와이어 0** — 읽으면 항상 0, 쓰면 버려짐. "0을 만드는 명령어" 없이 `add rd, x0, x0`처럼 조합으로 대체.
- PC는 범용 레지스터 파일에 없다 — 별도 특수 레지스터.

## 베이스 + 확장 — 모듈형 설계
RISC-V는 **베이스 ISA + 선택적 확장**의 레고 구조다. 표기는 베이스와 확장 문자를 이어 붙인다(예: RV64GC).
| 베이스/확장 | 내용 |
|---|---|
| RV32I / RV64I | 정수 베이스(필수) |
| M | 정수 곱셈·나눗셈 |
| A | 원자 연산(lock-free 자료구조용) |
| F / D | 단정밀 / 배정밀 부동소수점 |
| C | 16비트 압축 명령어(코드 크기 절감) |
| V | 벡터 확장 |
| G | "IMAFD + Zicsr_Zifencei" 묶음의 약칭(Appendix C) — I/M/A/F/D만이 아니라 Zicsr(CSR 접근)·Zifencei(명령어 fence)까지 포함 |

이 모듈성이 [[01_DSA_도메인특화아키텍처]]에서 말하는 "ISA를 특화 목적으로 확장"을 가장 쉽게 보여주는 사례 —
베이스를 그대로 두고 확장만 더하면 되므로 AI 워크로드용 벡터·저정밀 연산 확장이 자연스럽게 붙는다.

## 호출 규약(calling convention)
함수 호출 시 레지스터 역할이 ABI로 고정돼 있다 — 컴파일러·링커·디버거가 공유하는 약속.
| 레지스터 | 이름 | 역할 |
|---|---|---|
| x1 | ra | 반환 주소 |
| x2 | sp | 스택 포인터 |
| x3 | gp | 전역 포인터 |
| x4 | tp | 스레드 포인터 |
| x5–x7, x28–x31 | t0–t2, t3–t6 | 임시(caller-saved) |
| x8–x9, x18–x27 | s0/fp, s1–s11 | 저장(callee-saved) |
| x10–x17 | a0–a7 | 인자·반환값 |

`a0`·`a1`이 함수 인자이자 반환값 레지스터라는 점, `s0`이 보통 프레임 포인터(`fp`)로도 쓰인다는 점이 디버깅 시 자주 헷갈리는 지점.

## 특권 모드
M(Machine, 인코딩 11) / S(Supervisor, 01) / U(User, 00) 3단계(Vol.II Privileged Architecture, Table 86) —
자세한 전환 메커니즘은 [[기초_특권모드_보호]] 참조. 임베디드는 M모드만으로 동작 가능(OS 없이), 리눅스급 OS는 M/S/U 전부 사용.

## 생태계·실측 연결
- SiFive(코어 IP) · Chipyard/Rocket/BOOM(오픈소스 코어, 실제로 빌드해볼 수 있는 대상) — [[00_마이크로아키텍처_실측구현추적]].
- 임베디드·가속기 제어코어·중국(라이선스 독립 전략)에서 특히 채택.

## 검증 완료 (2026-10-02)
- x0 하드와이어 0, M/A/F/D/C 확장 문자, M/S/U 특권모드 인코딩, 호출규약 레지스터 표(ra/sp/gp/tp/a0-a7/s0-s11/t0-t6) 전부
  로컬 RISC-V ISA Manual(통합본) + riscv-elf-psabi-doc(riscv-cc.adoc) 원문 대조 완료.

## TODO(남은 것)
- V 확장(벡터) 레지스터 구조·AI 저정밀 포맷과의 연결 세부 — [[03_AI_저정밀_수치포맷]]에 일부 있으나 이 노트에서 교차검증 안 함.
