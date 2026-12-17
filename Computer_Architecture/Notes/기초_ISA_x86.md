---
id: 기초_ISA_x86
title: x86(-64) ISA — 가변인코딩·호출규약·µop
type: concept
domain: [fundamentals]
status: reviewed
source: ['Intel 64 and IA-32 Architectures Software Developer''s Manual', 'System V Application Binary Interface AMD64 Architecture Processor Supplement']
related: [기초_ISA_명령어집합, 기초_ISA_RISCV, 기초_ISA_ARM, 00_CPU_마이크로아키텍처]
legacy_cross_link_note: 없음(COSE222·COSE321 모두 RISC-V/ARM 교재 사용 — x86은 비교 대상으로만 등장)
---

# x86(-64) ISA — 가변인코딩·호출규약·µop

> AI 초안, 1차자료(Intel SDM·MS x64 호출규약) 대조 완료(2026-10-02, Claude 서브에이전트가 PDF·공식문서 직접 대조) — 최종 사람 검증은 아직.
> [[기초_ISA_명령어집합]]의 TODO로 남아 있던 "x86 µop 변환 예시"를 이 노트에서 이어 다룬다.

## 가변 길이 인코딩 — 복잡도의 근원
- 명령어 길이 1~15바이트. 접두사(prefix)·opcode·ModRM·SIB·변위(displacement)·즉치(immediate)가
  명령어마다 있을 수도 없을 수도 있어 길이가 고정되지 않는다.
- RISC-V/ARM처럼 "32비트씩 끊어 읽으면 명령어 하나"가 안 되므로, **디코더가 먼저 길이를 알아내야** 다음 명령어 시작점을 찾는다 —
  이게 x86 프론트엔드가 RISC 계열보다 복잡해지는 1차 원인([[00_CPU_마이크로아키텍처]] 참조).

## 레지스터 — 역사가 쌓인 구조
- 32비트 시대(IA-32): EAX·EBX·ECX·EDX·ESI·EDI·EBP·ESP 8개 범용 레지스터.
- 64비트 확장(x86-64/AMD64)에서 **16개로 확장**: 기존 8개를 RAX~ESP로 64비트화하고, R8~R15를 새로 추가.
- 하위 호환을 위해 같은 물리 레지스터를 폭에 따라 다른 이름으로 부른다 — 예: RAX(64비트)/EAX(32비트)/AX(16비트)/AL(8비트, 하위 바이트).
  ARM의 X0/W0 패턴과 같은 아이디어지만 x86은 "AL/AH"처럼 8비트 구간을 상·하위로 더 쪼갤 수 있다는 점이 다름(레거시 이유).
- 범용 레지스터 수가 RISC-V(32개)·ARM(31개)보다 적은 건 **명령어당 동작이 복잡해 레지스터 압박이 상대적으로 적다**는 CISC 설계 철학과 맞물려 있음 — [[기초_ISA_명령어집합]] RISC vs CISC 표 참조.

## 연산 형식 — 2-operand 중심 (레거시 정수 ISA 한정)
- **레거시 정수 GP 명령어**는 대부분 `op dest, src` (예: `add eax, ebx` → `eax = eax + ebx`) — **목적지가 피연산자 중 하나를 겸한다**(destructive, SDM Vol.2A ADD 설명).
- RISC-V/ARM은 3-operand(`add rd, rs1, rs2` — 목적지와 두 피연산자가 전부 분리)가 기본이라 원본 값이 보존된다는 점이 대조적.
- 단 **AVX/VEX 이후 SIMD 명령어는 이 일반화에서 빠진다** — VEX.vvvv 인코딩이 비파괴 3-operand(`vaddps dst, src1, src2`)를 지원(SDM Vol.2A §2.6). "x86=2-operand"는 레거시 정수 명령어에만 해당하는 서술.
- 어드레싱 모드도 복잡: `base + index*scale + displacement`를 명령어 하나로 표현 가능(SIB 바이트) — RISC-V/ARM이 "레지스터+즉치"로 단순화한 것과 반대 방향.

## 내부 변환 — "명령어 집합"과 "실행 방식"의 분리
CISC 명령어 하나가 들어오면 디코더가 내부적으로 **마이크로op(µop)** 여러 개로 쪼개 RISC 스타일 실행 엔진에 넣는다.
예: `add [rax], ebx` (메모리 피연산자가 있는 산술 연산)는 대략 "load → add → store" 3개 µop으로 분해된다(세부는 마이크로아키텍처마다 다름, 구체 수치는 검증 전).
이게 [[기초_ISA_명령어집합]]에서 짚은 핵심 통찰 — **ISA의 겉모습(CISC)과 내부 구현(RISC 스타일 µop 실행)은 별개의 문제**라는 것의 실제 사례.

## 호출 규약 — OS마다 다르다
x86-64는 **단일 ABI가 없다** — RISC-V/ARM과 달리 운영체제별로 호출 규약이 갈린다.
| | System V AMD64 (Linux/macOS) | Microsoft x64 (Windows) |
|---|---|---|
| 정수 인자(앞 4~6개) | RDI, RSI, RDX, RCX, R8, R9 | RCX, RDX, R8, R9 |
| 부동소수점 인자 | XMM0–XMM7 | XMM0–XMM3 |
| 반환값 | RAX | RAX |
| 콜러/콜리 저장 | 레드존(red zone) 존재 | 레드존 없음, 섀도 스페이스(shadow space) 필요 |

이 차이 때문에 같은 x86-64 바이너리라도 OS가 다르면 함수 호출 규약을 맞게 다시 짜야 한다 — 크로스플랫폼 어셈블리/FFI 작업에서 자주 걸리는 지점.

## 특권 레벨 — 링(ring)
Ring 0(최고 권한)~Ring 3(최저) 4단계가 정의돼 있지만, **현실의 OS는 거의 Ring 0(커널)·Ring 3(유저)만 사용** —
Ring 1/2는 설계는 있으나 범용 OS가 쓴 적이 거의 없는 "죽은" 권한 단계. RISC-V M/S/U, ARM EL0–EL3와 비교하면
x86이 레벨 수는 가장 많은데 실제 활용은 가장 단순하다는 역설.

## 확장 — SIMD의 긴 역사
MMX → SSE/SSE2 → AVX → AVX2 → AVX-512 순으로 레지스터 폭(64→128→256→512비트)과 명령어 집합이 계속 덧붙여졌다 —
RISC-V V 확장처럼 깔끔한 모듈 설계가 아니라 **세대마다 레지스터 뱅크를 새로 얹은 역사적 누적** 구조.

## 검증 완료 (2026-10-02)
- 16 GPR 확장, 레지스터 네이밍 계층, 15바이트 인코딩 상한, ring 0-3(SDM도 "현실은 0/3만" 명시), 호출규약 표(SysV·MS x64)
  전부 Intel SDM + MS 공식 x64 호출규약 문서 대조 완료. µop 분해 수치는 SDM 범위 밖(마이크로아키텍처 구현이라 ISA 명세에 없음) —
  "검증 전" 표기 유지가 맞음.

## TODO(남은 것)
- µop 분해 예시의 실제 수치(마이크로아키텍처별 µop 개수) — 특정 CPU 세대 레퍼런스로 검증 필요, 착수 안 함.
