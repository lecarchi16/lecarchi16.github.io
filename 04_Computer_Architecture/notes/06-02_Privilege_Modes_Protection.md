---
id: 06-02_Privilege_Modes_Protection
title: 특권 모드 · 보호 (기초)
type: concept
domain: [fundamentals]
status: reviewed
source: [Silberschatz OS Concepts 10/E Ch.1 (Dual-mode operation) + DDCA Ch.7-8 — 표준 교과서 지식]
related: [기초_인터럽트_예외, 기초_가상메모리_MMU_TLB, 09_하드웨어_보안, 10_FPGA_재구성컴퓨팅]
legacy_cross_link_note: COSE222_컴퓨터구조(2026-2, 김영근) · DCSS301_운영체제(Lec01, dual-mode) · COSE321 05_ExamPrep\2026_Spring_final\COSE321_CSD_심화정리\07_TrustZone.md(★진짜
  개념 노트, 거의 매년 출제)
---

# 특권 모드 · 보호 (기초)

> "기초" 그룹 6편 중 6편(마지막). AI 초안, 사람 검증 전. 겹치는 개념 4개 중 하나 — DCSS301에서 배우는
> "User mode/Kernel mode"와 COSE321의 TrustZone "Secure/Normal world"가 같은 문제의 다른 해법이다.

## 왜 모드를 나누나
유저 프로그램이 실수로(버그) 또는 의도적으로(악성코드) 시스템 전체를 망가뜨리는 걸 막으려면, 하드웨어
수준에서 "이 명령어/이 메모리 영역은 특별한 자격이 있을 때만 접근 가능"이라는 선을 그어야 한다. 이 선을
소프트웨어(OS)가 신뢰만으로 지키는 게 아니라 **하드웨어(모드 비트)**가 강제한다는 게 핵심.

## Dual-mode operation (Silberschatz 표준 모델)
- **User mode**: 일반 애플리케이션이 실행되는 모드. 특권 명령어(I/O 직접 접근, MMU 설정 변경, 인터럽트
  마스킹 등) 실행 시도 시 하드웨어가 트랩 발생시켜 커널로 넘김.
- **Kernel mode** (supervisor/system/privileged mode라고도 함): OS 커널이 실행되는 모드. 모든 명령어·
  모든 메모리 접근 허용.
- **모드 비트(mode bit)**: 하드웨어가 지금 어느 모드인지 나타내는 플래그 1개. 부팅 시 커널모드로 시작 →
  유저 프로그램에 제어를 넘기기 직전 유저모드로 전환 → 인터럽트/트랩 발생 시 하드웨어가 자동으로
  커널모드로 복귀([[06-01_Interrupts_Exceptions]]와 같은 메커니즘).

## 전환이 일어나는 유일한 경로
유저모드에서 커널모드로 넘어가는 건 **오직** 다음 경로뿐이다 — 유저 코드가 스스로 "나 지금부터 커널모드"
라고 선언할 방법은 없다(있으면 격리가 무의미해짐):
1. 시스템 콜(`ecall`/`syscall` — 의도된 트랩)
2. 하드웨어 인터럽트(타이머, I/O 완료)
3. 예외(page fault, 잘못된 명령어 등)

## 확장 — 더 많은 특권 레벨
2단계(유저/커널)만으로는 부족한 경우가 있다 — 가상화(하이퍼바이저가 게스트 OS 위에 또 있어야 함),
보안 영역 분리 등:
- **x86 Ring 0~3**: Ring 0=커널, Ring 3=유저, Ring 1~2는 관행적으로 잘 안 씀
- **RISC-V**: Machine(M) > Supervisor(S) > User(U) 3단계 — M모드가 가장 높은 특권(부트로더·펌웨어급)
- **ARM Exception Levels**: EL0(유저)~EL3(가장 높음, 보안 모니터) — TrustZone과 별개 축

## 모드는 한 축이 아니다 — 동시에 정해지는 여러 축
> AI 초안, 사람 검증 전. ARM은 Arm ARM DDI 0487A.h A1.3.1, x86은 Intel SDM Vol.1 3.1(PDF 67쪽)에서 확인했다.

CPU는 "일반 모드" 하나가 아니라 **서로 다른 질문에 답하는 여러 축**을 동시에 갖는다. 코어는 매 순간 각 축마다 값 하나씩, 즉 **조합 하나**에 있다.

| CPU | 축 | 값 | 묻는 것 |
|---|---|---|---|
| ARMv8 | Execution state | AArch64, AArch32 | 64비트와 32비트 중 어느 환경으로 실행하나 |
| ARMv8 | Exception Level (EL) | EL0~EL3 | privilege가 얼마나 높은가 |
| ARMv8 | Security state | Secure, Non-secure | 보안 파티션 중 어느 쪽인가 |
| ARMv8 AArch32 | Instruction set state | A32, T32 | ARM과 Thumb 중 어느 명령어 집합인가 |
| x86 | Operating mode | protected, real-address, system management | 어느 시대의 실행 환경인가 |
| x86 | Privilege ring | 0~3 | privilege가 얼마나 높은가 |

- 이 축들은 **서로 독립**이다. 같은 AArch64 Execution state에서도 EL0와 EL1이 있고, 그 각각이 Secure일 수도 Non-secure일 수도 있다(조합 중 일부는 존재하지 않는다는 점은 아래 TrustZone 절).
- Execution state는 **Exception Level이 바뀔 때만** 바뀐다. 예를 들어 AArch64 커널이 AArch32 앱으로 돌아갈 때다.
- x86의 virtual-8086은 별도 mode가 아니라 protected mode의 속성이라고 SDM이 명시한다.
- Exception Level과 Privilege ring은 이 중 privilege를 나타내는 축이고, 그 축을 더 쪼갠 것이 위의 "확장 — 더 많은 특권 레벨" 절이다.

## TrustZone — 특권 레벨과 직교하는 또 다른 축
ARM TrustZone은 "얼마나 특권 있는가"(EL0~EL3)와 **별도로** "Secure world / Normal(Non-secure) world"라는
축을 하나 더 둔다. ~~두 world 각각에 자기만의 유저/커널 모드가 있어서, 총 8가지 조합이 가능~~
**(★정정, antigravity 검증 2026-09-08, 출처: Arm Architecture Reference Manual Armv8-A DDI 0487 Ch.G1·D1·FEAT_SEL2):
단순 곱(2×4=8)이 아니다. EL3는 항상 Secure state에만 존재(Non-secure EL3는 아예 없음 — Secure Monitor 전용).
EL2는 Armv8.0~8.3에서는 Non-secure에만 존재했고, Armv8.4-A(FEAT_SEL2)부터 Secure EL2(보안 파티션
하이퍼바이저)가 도입됐다. 그 결과 유효한 조합은 Armv8.0 기준 6개, Armv8.4+ 기준 7개다.** 목적은 다르다:
- **Dual-mode(유저/커널)**: "이 프로세스가 시스템 전체를 건드릴 자격이 있는가"
- **TrustZone(Secure/Normal)**: "이 코드가 아예 다른 하드웨어 파티션(암호키·생체인증 등)에 접근할 자격이
  있는가" — 커널(Normal world의 Linux 등)이 침해당해도 Secure world(신뢰실행환경, TEE)는 별도로 보호됨

COSE321(컴퓨터시스템설계) Lec12_TrustZone이 이 구체 사례 — **단, 버전 주의**: COSE321은 Cortex-A9
(ARMv7-A, Zynq-7000) 기준이라 EL0~EL3가 아니라 **ARMv7-A 고전 모델**을 쓴다: User/FIQ/IRQ/SVC/
Abort/Undef/System 7개 프로세서 모드에 TrustZone이 켜지면 **Monitor mode**가 8번째로 추가되고,
"Exception Level" 대신 **"2 Worlds(Secure/Normal) + Monitor"** 구조로 설명한다. 위에서 antigravity로
검증한 "EL0~EL3 × Secure/Non-secure" 조합 계산은 **ARMv8-A(AArch64, Arm ARM DDI 0487)** 얘기이고,
ARMv7-A엔 애초에 "EL" 개념 자체가 없다 — 이 노트가 두 세대를 뭉뚱그려 쓴 것 자체가 정정 대상.
COSE321 시험에 나오는 건 ARMv7-A 쪽(2 worlds + Monitor mode, SMC 핸들러 작성 유형)이므로 실제로
참고할 개념 노트는 **`05_ExamPrep\2026_Spring_final\COSE321_CSD_심화정리\07_TrustZone.md`**다.

## 보호가 실제로 막는 것
- 유저 프로세스가 다른 프로세스의 메모리를 읽는 것 → [[05-03_Virtual_Memory_MMU_TLB]]의 페이지 테이블 권한 비트 + 특권 모드가 그 테이블 자체를 못 건드리게 하는 것의 조합
- 유저 프로세스가 인터럽트를 마스킹해 OS가 영원히 제어권을 못 뺏는 것 → 인터럽트 마스킹은 특권 명령어
- 유저 프로세스가 I/O 장치에 직접 명령을 보내 다른 프로세스 데이터를 훔치는 것 → I/O 포트/MMIO 접근은 특권 명령어

## 더 깊이 — 이 위에 쌓이는 심화 노트
여기서 다룬 유저/커널 2단계 모델은 "격리가 완벽히 지켜진다"는 전제다. 실제 논문은 그 전제가 새는 지점을 판다:
- [[12-01_Hardware_Security]] — Meltdown/Spectre류는 "명령어 실행이 특권 검사를 통과 못 해도, 투기적으로 실행된 결과가 캐시 타이밍 같은 곁채널로 새어나간다"는, 이 노트의 "특권 검사만 지키면 안전하다"는 전제 자체를 깨는 공격이다.
- [[11-03_FPGA]] — FPGA를 클라우드에서 멀티테넌트로 공유할 때 "논리 회로 수준의 격리"라는, 이 노트가 다룬 것과는 다른 층위의 보호 도메인 문제가 생긴다(회로 자체가 재구성 가능하므로 소프트웨어 특권모드로는 안 막힘).

## 여기서 겹치는 과목 (겹침 지점 3/4, 사실상 4개 전부의 접착점)
- COSE222(컴퓨터구조) — 특권 명령어 집합 정의, ISA 레벨의 모드 설계
- DCSS301(운영체제) — dual-mode operation이 Lec01 첫 챕터 핵심 개념 그 자체
- COSE321(컴퓨터시스템설계, 기수강) — Lec12_TrustZone, ARM Exception Level 실제 구현

## TODO(남은 것)
- RISC-V 3단계(M/S/U) 각각에서 실제로 막히는 명령어 목록 (CSR 접근 권한표) — 아직 착수 안 함
- 위 정정된 ARM EL×Secure 유효 조합(6개/7개)의 실제 다이어그램 — COSE321 Lec12 원본과 교차 검증 필요
