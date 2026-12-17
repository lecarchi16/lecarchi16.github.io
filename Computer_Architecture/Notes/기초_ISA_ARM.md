---
id: 기초_ISA_ARM
title: ARM ISA — AArch64·레지스터·호출규약
type: concept
domain: [fundamentals]
status: reviewed
source: ['Arm Architecture Reference Manual for A-profile architecture (AArch64)', 'Procedure Call Standard for the Arm 64-bit Architecture (AAPCS64)']
related: [기초_ISA_명령어집합, 기초_ISA_RISCV, 기초_ISA_x86, 기초_특권모드_보호]
legacy_cross_link_note: COSE321_컴퓨터시스템설계(기수강, ARM 어셈블리·Thumb2 실습)
---

# ARM ISA — AArch64·레지스터·호출규약

> AI 초안, 1차자료(Arm ARM AArch64·AAPCS64) 대조 완료(2026-10-02, Claude 서브에이전트가 공개 문서 직접 대조) — 최종 사람 검증은 아직.
> 서버·모바일에서 주류인 **AArch64**(ARMv8-A 이상의 64비트 실행 상태) 기준으로 쓰고,
> 구형 32비트 **AArch32/Thumb**은 레거시로만 언급한다.

## 명령어 인코딩 — 두 세계가 공존
- **AArch64**: RISC-V처럼 고정 32비트 폭.
- **AArch32 / Thumb·Thumb2**: 16비트(Thumb)와 32비트(Thumb2) 명령어가 섞이는 가변 인코딩 — 코드 크기 절감이 목적이었던 구형 모바일 시대의 설계.
- 같은 "ARM"이라는 이름 아래 두 인코딩 체계가 존재한다는 게 x86의 "항상 가변"·RISC-V의 "항상 고정"과 다른 지점.

## 아키텍처 버전과 Execution state — 서로 다른 개념
> AI 초안, 사람 검증 전. Execution state의 정의는 Arm ARM DDI 0487A.h A1.3.1(PDF 33~34쪽)에서 확인했다. 그 판은 2015년 판이라 최신 판과 대조한 것은 아니다.

| | 아키텍처 버전 | Execution state |
|---|---|---|
| 무엇 | 규격 문서의 세대: ARMv7, ARMv8, ARMv9 | 코어가 코드를 실행할 때의 환경: 레지스터 폭, 명령어 집합, exception model, VMSA(Virtual Memory System Architecture), programmer's model |
| 정해지는 때 | 칩을 설계할 때. 바뀌지 않는다 | 실행 중. **Exception Level이 바뀔 때만** 전환된다(interprocessing) |
| 값 | v7, v8.x, v9.x | AArch64, AArch32 |

| Execution state | 레지스터 | 명령어 집합 | exception model |
|---|---|---|---|
| **AArch64** | 64비트 범용 31개(X0~X30), 64비트 PC | **A64** 하나 | EL0~EL3 |
| **AArch32** | 32비트(ARMv7 계승) | **A32**(ARM), **T32**(Thumb) | 옛 ARMv7 모델과의 호환 |

- ARMv7까지는 Execution state가 하나(AArch32에 해당)여서 구분이 필요 없었다. ARMv8부터 둘로 나뉜다.
- ARMv8 칩은 두 상태를 모두 지원할 수 있고, OS는 AArch64로 돌리면서 옛 32비트 앱을 AArch32로 돌릴 수 있다. 칩에 따라 AArch32를 아예 빼기도 한다(어느 칩인지는 확인 안 함).
- 수업과의 대응: COSE321(Cortex-A9)은 ARMv7-A라 AArch32뿐, COSE421(Cortex-M0+)은 ARMv6-M이라 Thumb뿐이다. M 계열은 A 계열과 규격이 따로 갈라져 있다. Neoverse V2는 ARMv9라 AArch64로 돌린다.

## 레지스터 파일
- 범용 레지스터 **X0–X30**(64비트), 하위 32비트만 쓰면 **W0–W30**으로 부른다 — 같은 물리 레지스터의 두 이름.
- **XZR/WZR** — RISC-V의 x0과 같은 역할의 하드와이어 0 레지스터.
- **SP**는 범용 레지스터 집합 밖의 별도 레지스터다. 인코딩상 레지스터 번호 31은 명령어 종류에 따라 SP 또는
  XZR/WZR을 가리키는 자리일 뿐이며, **"X31"이라는 이름의 레지스터는 존재하지 않는다**(둘을 같은 슬롯으로 헷갈리기 쉬운 지점).
- AArch64에서 **PC는 범용 레지스터로 직접 접근 불가** — 구형 AArch32(ARMv7)에서는 R15가 PC로 직접 읽기/쓰기 가능했던 것과 대비되는 변화.

## 호출 규약(AAPCS64)
| 레지스터 | 역할 |
|---|---|
| X0–X7 | 인자 전달 / 반환값 |
| X8 | 간접 반환값 포인터 |
| X9–X15 | 임시(caller-saved) |
| X16, X17 (IP0, IP1) | 프로시저 내부 호출용 임시(링커 스텁 등) |
| X18 | 플랫폼 예약 레지스터(OS별 용도 다름) |
| X19–X28 | 저장(callee-saved) |
| X29 (FP) | 프레임 포인터 |
| X30 (LR) | 링크 레지스터 — **반환 주소**. RISC-V의 `ra`(x1)와 같은 역할이지만 전용 명령어(`BL`/`RET`)와 묶여 있다는 점이 다름. |

## 조건 실행과 플래그
- NZCV 플래그(Negative/Zero/Carry/oVerflow)를 명령어가 설정하고, 조건부 명령어(`CSEL`, `CSET` 등)가 분기 없이 조건값을 고른다.
- 구형 ARMv7/Thumb은 거의 모든 명령어에 조건 접미사(`ADDEQ` 등)를 붙일 수 있었으나 AArch64에서는 범위가 축소됨 — 분기 예측 실패 비용과의 트레이드오프.

## 특권 레벨(Exception Level)
EL0(유저)–EL3(가장 높은 권한, 보안 모니터) 4단계 — RISC-V의 M/S/U 3단계와 이름·경계가 다르다.
EL1=커널, EL2=하이퍼바이저가 보통 대응. 자세한 전환 메커니즘 비교는 [[기초_특권모드_보호]]에서 다룰 것(현재 RISC-V 중심 서술, ARM 보강 필요).

## 확장·생태계
- SIMD: **NEON**(고정폭) → **SVE/SVE2**(가변길이 벡터, 서버·HPC 지향).
- big.LITTLE: 성능 코어(Cortex-X/Neoverse-V)와 효율 코어(Cortex-A/Neoverse-N)를 한 SoC에 섞는 이종 구성 — RISC-V·x86엔 없는 ARM 생태계 특징.
- IP 라이선스 비즈니스 관점은 `_ChipStandards/ARM·RISC-V IP.md`가 이미 다룸(이 노트와 역할 분리 — 거긴 "누가 파는가", 여긴 "ISA가 뭘 정의하는가").

## 검증 완료 (2026-10-02)
- X0-X30/W0-W30 듀얼뷰, XZR/WZR, AAPCS64 호출규약 표 전체, NZCV/EL0-EL3, NEON→SVE/SVE2·big.LITTLE 매핑
  전부 공식 Arm 문서(Arm ARM, ARM-software/abi-aa aapcs64.rst) 대조 완료.

## TODO(남은 것)
- AArch32/Thumb2 조건부 실행 세부(어떤 명령어가 조건 접미사를 지원했는지) — 착수 안 함.
