---
id: 06-01_Interrupts_Exceptions
title: 인터럽트 · 예외 (기초)
type: concept
domain: [fundamentals]
status: reviewed
source: ['DDCA(Harris&Harris, RISC-V edition) Ch.7-8 + Silberschatz OS Concepts 10/E Ch.1 — 표준 교과서 지식']
related: [기초_특권모드_보호, 기초_파이프라이닝, 12_데이터센터_아키텍처, PD_disaggregation_AI추론인프라_2026]
legacy_cross_link_note: COSE222_컴퓨터구조(2026-2, 김영근) · DCSS301_운영체제(Lec01, dual-mode) · COSE321 05_ExamPrep\2026_Spring_final\COSE321_CSD_심화정리\04_Interrupts_GIC.md(★진짜
  개념 노트, 이 과목 기말 최다출제 토픽)
legacy_status_note: draft-verified (antigravity가 RISC-V 트랩 CSR·벡터 테이블 검증 + COSE321 기존 심화정리로 링크 정정, 2026-09-08)
---

# 인터럽트 · 예외 (기초)

> "기초" 그룹 6편 중 5편. AI 초안, 사람 검증 전. 겹치는 개념 4개 중 하나 — DCSS301 Lec01에서 직접 확인한
> "OS is interrupt driven" 문장이 바로 이 메커니즘.

## 세 가지 이름, 한 가지 메커니즘
CPU 정상 실행 흐름을 하드웨어가 강제로 끊고 고정된 핸들러로 점프시키는 것 — 원인에 따라 이름이 갈린다.
| 이름 | 원인 | 예시 | 동기/비동기 |
|---|---|---|---|
| Interrupt(인터럽트) | 외부 하드웨어 신호 | 타이머, 키보드, 디스크 I/O 완료 | 비동기(현재 명령어와 무관한 시점) |
| Exception(예외) | 현재 실행 중인 명령어 자체의 문제 | 0으로 나누기, 잘못된 opcode, page fault | 동기(항상 같은 명령어에서 발생) |
| Trap(트랩) | 소프트웨어가 의도적으로 발생 | 시스템 콜(`ecall`/`syscall`) | 동기(의도된 것) |

세 용어를 교과서마다 다르게 묶기도 하지만(Silberschatz는 인터럽트=하드웨어, 트랩=소프트웨어 에러+요청으로
2분류), 하드웨어가 처리하는 방식은 동일 — 현재 PC 저장 → 고정 벡터로 점프 → 핸들러 실행 → 복귀.

## 처리 흐름 (공통 골격)
1. 인터럽트/예외 신호 발생
2. 하드웨어가 현재 상태(PC, 일부는 레지스터) 저장
3. **인터럽트 벡터 테이블**(고정 주소 배열, 원인별 핸들러 주소)을 참조해 해당 ISR(Interrupt Service Routine)로 점프
4. 모드 전환: 유저 모드 → 커널 모드([[06-02_Privilege_Modes_Protection]])
5. ISR 실행 (필요한 처리)
6. 상태 복원 후 원래 지점으로 복귀 (`ret`/`iret`류 명령어)

## 정밀 예외 (Precise Exception)
"예외를 일으킨 명령어 기준으로, 그 이전 것은 전부 완료된 것처럼, 그 명령어와 이후 것은 전혀 실행 안 된
것처럼" 보이게 만드는 성질. In-order 파이프라인([[04-02_Pipelining]])에서는 비교적 자연스럽지만,
비순차실행(OoO)에서는 재정렬 버퍼(ROB) 등 별도 장치가 필요 — "정밀"하지 않으면 OS가 재개(resume)할
지점을 알 수 없어 프로세스 상태를 신뢰할 수 없게 된다.

## 인터럽트 우선순위·중첩
여러 인터럽트가 동시에 오면 우선순위(priority)로 처리 순서를 정한다. **인터럽트 비활성화(disable)**로
현재 ISR 처리 중 같은/낮은 우선순위 인터럽트를 잠시 막아 "인터럽트를 처리하다가 또 인터럽트당해 상태가
꼬이는 것"을 방지 — DCSS301 Lec01에서 읽은 "Incoming interrupts are disabled while another interrupt
is being processed"가 이 규칙.

## 타이머 인터럽트 — OS 스케줄링의 심장
OS가 CPU 제어권을 계속 쥐려면(무한루프 도는 유저 프로그램이 영원히 안 돌려주는 상황 방지) 하드웨어
타이머가 주기적으로 인터럽트를 걸어 강제로 커널에 제어를 돌려준다 — 이게 있어야 선점형(preemptive)
멀티태스킹이 가능하다. DCSS301 Lec01의 "Timer to prevent infinite loop"가 이 내용.

## 더 깊이 — 이 위에 쌓이는 심화 노트
여기서 다룬 "인터럽트 하나당 핸들러 실행"은 인터럽트가 드물 때 얘기다. 초당 수백만 건이면 얘기가 달라진다:
- [[11-05_Datacenter_Architecture]] — 고속 네트워킹은 패킷마다 인터럽트를 걸면 CPU가 인터럽트 처리에만 매달린다(interrupt storm) — 그래서 NAPI 같은 **폴링/코얼레싱**(여러 이벤트를 묶어 인터럽트 1번으로)으로 이 노트의 기본 모델을 깬다.
- [[10-06_PD_Disaggregation]] — 추론 서빙의 tail latency 관리는 결국 "언제 인터럽트로 깨울지 vs 폴링으로 기다릴지"의 트레이드오프 — 이 노트의 인터럽트 vs 폴링 선택이 그대로 서빙 인프라 설계 문제로 재등장.

## 여기서 겹치는 과목 (겹침 지점 2/4)
- COSE222(컴퓨터구조) — 예외 처리 하드웨어, 정밀 예외와 파이프라인/OoO의 상호작용
- DCSS301(운영체제) — "OS is interrupt driven" 자체가 이 챕터 전체의 요약, 타이머·시스템콜·I/O 인터럽트가 스케줄러의 기반
- COSE321(컴퓨터시스템설계, 기수강) — 원본 슬라이드는 `01_Lectures\Lec09_Interrupts.md`, 그러나
  **실제로 참고할 건 `05_ExamPrep\2026_Spring_final\COSE321_CSD_심화정리\04_Interrupts_GIC.md`**
  (32KB, ARM Cortex-A9/GICv1 기준) — 이 과목 기말에서 **가장 자주 출제되는 토픽**이라고 명시돼 있다.
  이 노트의 "인터럽트/예외/트랩" 3분류는 저기서 IRQ/FIQ(HW)·SVC(SW)·Exception(비정상)으로 더 구체화됨.

## 검증 완료 — RISC-V 트랩 관련 CSR·벡터 테이블
(출처: *The RISC-V Instruction Set Manual, Volume II: Privileged Architecture* v20211203 Ratified, Ch.3.1 —
antigravity 조사, 2026-09-08)
- 주요 CSR: `mtvec`(벡터 베이스+모드) · `mcause`(원인 코드) · `mepc`(복귀 주소) · `mstatus`(상태 플래그) ·
  `mtval`(부가 정보, 예: 잘못된 주소) · `mie`/`mip`(인터럽트 enable/pending) · `medeleg`/`mideleg`(하위 특권레벨로 위임할 예외/인터럽트 지정)
- `mtvec.MODE`가 **Vectored(=1)**일 때: **동기 예외는 원인과 무관하게 항상 `BASE`로 점프**하지만, **비동기 인터럽트만** $\text{BASE} + 4 \times \text{cause}$로 점프한다. 각 4바이트 슬롯에는 실제 핸들러로 점프하는 명령어(`j handler`) 하나가 놓인다 — "예외/인터럽트가 벡터 테이블 처리 방식부터 갈린다"는 것 자체가 본문의 "세 가지 이름, 한 가지 메커니즘" 설명을 살짝 다듬을 필요가 있다는 뜻(완전히 같은 처리 골격은 아니고, 벡터링 단계에서 갈래가 나뉨).

## TODO(남은 것)
- ARM GIC(Generic Interrupt Controller)와 이 일반 모델의 대응 관계 — COSE321 Lec09와 교차 검증, 아직 착수 안 함
