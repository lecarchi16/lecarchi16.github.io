---
id: 02-02_ISA_RISC-V
title: RISC-V ISA — 명령어·레지스터·확장·호출규약
type: concept
domain: [fundamentals]
status: reviewed
source: ['RISC-V ISA Manual, Document Version 20260623-intermediate (Vol.I Unprivileged + Vol.II Privileged 통합본)', 'RISC-V ELF psABI — riscv-cc.adoc (calling convention)']
related: [기초_ISA_명령어집합, 기초_ISA_ARM, 기초_ISA_x86, 기초_특권모드_보호, 01_DSA_도메인특화아키텍처]
legacy_cross_link_note: COSE222_컴퓨터구조(2026-2, 김영근, DDCA RISC-V edition 사용)
---

# RISC-V ISA — 명령어·레지스터·확장·호출규약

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

이 모듈성이 [[08-01_DSA]]에서 말하는 "ISA를 특화 목적으로 확장"을 가장 쉽게 보여주는 사례 —
베이스를 그대로 두고 확장만 더하면 되므로 AI 워크로드용 벡터·저정밀 연산 확장이 자연스럽게 붙는다.

## 명령어 목록 — RV32I 기본
opcode는 명령 하위 7비트, funct3는 [14:12], funct7은 [31:25]다. 포맷별 비트 배치는 [[02-01_ISA]]의 "RISC-V 명령어 포맷 비트 필드"에 있다.

| 분류 | 명령 | 형식 | opcode | funct3 | funct7 | 동작 |
|---|---|---|---|---|---|---|
| 상위 상수 | `lui rd, imm` | U | 0110111 | — | — | rd = imm << 12 |
| | `auipc rd, imm` | U | 0010111 | — | — | rd = PC + (imm << 12) |
| 점프 | `jal rd, off` | J | 1101111 | — | — | rd = PC + 4, PC += off (±1 MiB) |
| | `jalr rd, off(rs1)` | I | 1100111 | 000 | — | rd = PC + 4, PC = (rs1 + off) & ~1 |
| 분기 | `beq rs1, rs2, off` | B | 1100011 | 000 | — | rs1 == rs2면 PC += off (±4 KiB) |
| | `bne` | B | 1100011 | 001 | — | rs1 != rs2 |
| | `blt` | B | 1100011 | 100 | — | rs1 < rs2 (부호 있음) |
| | `bge` | B | 1100011 | 101 | — | rs1 ≥ rs2 (부호 있음) |
| | `bltu` | B | 1100011 | 110 | — | rs1 < rs2 (부호 없음) |
| | `bgeu` | B | 1100011 | 111 | — | rs1 ≥ rs2 (부호 없음) |
| 로드 | `lb rd, off(rs1)` | I | 0000011 | 000 | — | 1바이트 읽고 부호 확장 |
| | `lh` | I | 0000011 | 001 | — | 2바이트, 부호 확장 |
| | `lw` | I | 0000011 | 010 | — | 4바이트 |
| | `lbu` | I | 0000011 | 100 | — | 1바이트, 0 확장 |
| | `lhu` | I | 0000011 | 101 | — | 2바이트, 0 확장 |
| 스토어 | `sb rs2, off(rs1)` | S | 0100011 | 000 | — | 하위 1바이트 저장 |
| | `sh` | S | 0100011 | 001 | — | 하위 2바이트 |
| | `sw` | S | 0100011 | 010 | — | 4바이트 |
| 즉시값 연산 | `addi rd, rs1, imm` | I | 0010011 | 000 | — | rd = rs1 + imm (imm 12비트 부호 확장) |
| | `slti` | I | 0010011 | 010 | — | rd = (rs1 < imm) ? 1 : 0 (부호 있음) |
| | `sltiu` | I | 0010011 | 011 | — | 같은 비교, 부호 없음 |
| | `xori` · `ori` · `andi` | I | 0010011 | 100 · 110 · 111 | — | 비트 연산 |
| | `slli rd, rs1, shamt` | I | 0010011 | 001 | 0000000 | 왼쪽 시프트 |
| | `srli` | I | 0010011 | 101 | 0000000 | 논리 오른쪽 시프트 (0 채움) |
| | `srai` | I | 0010011 | 101 | 0100000 | 산술 오른쪽 시프트 (부호 채움) |
| 레지스터 연산 | `add rd, rs1, rs2` | R | 0110011 | 000 | 0000000 | rd = rs1 + rs2 |
| | `sub` | R | 0110011 | 000 | 0100000 | rd = rs1 − rs2 |
| | `sll` · `srl` · `sra` | R | 0110011 | 001 · 101 · 101 | 0000000 · 0000000 · 0100000 | 시프트량 = rs2 하위 5비트 |
| | `slt` · `sltu` | R | 0110011 | 010 · 011 | 0000000 | 부호 있음 · 없음 비교 결과 0/1 |
| | `xor` · `or` · `and` | R | 0110011 | 100 · 110 · 111 | 0000000 | 비트 연산 |
| 메모리 순서 | `fence` | I | 0001111 | 000 | — | 앞뒤 메모리 접근 순서 보장 |
| 시스템 | `ecall` | I | 1110011 | 000 | imm = 0 | 환경 호출 (시스템 콜) |
| | `ebreak` | I | 1110011 | 000 | imm = 1 | 디버거로 제어 넘김 |

- `add`·`sub`는 funct7의 비트 30 하나로 갈린다. `srl`·`sra`, `srli`·`srai`도 같은 비트로 갈린다. 디코더는 이 비트를 ALU의 "빼기/산술" 제어로 바로 쓴다.
- 비교·분기에 부호 있음·없음 두 벌이 있는 것은 같은 비트열을 두 가지로 해석하기 때문이다. 예: `0xFFFFFFFF`은 부호 있으면 −1, 없으면 4,294,967,295다.
- 뺄셈 즉시값 명령(`subi`)은 없다. `addi rd, rs1, -5`로 쓴다.

### RV64I에서 더해지는 명령
| 명령 | 형식 | opcode | funct3 | 동작 |
|---|---|---|---|---|
| `ld` · `lwu` | I | 0000011 | 011 · 110 | 8바이트 로드 · 4바이트를 0 확장 로드 |
| `sd` | S | 0100011 | 011 | 8바이트 저장 |
| `addiw` | I | 0011011 | 000 | 하위 32비트로 더하고 결과를 64비트로 부호 확장 |
| `slliw` · `srliw` · `sraiw` | I | 0011011 | 001 · 101 · 101 | 32비트 시프트 후 부호 확장 |
| `addw` · `subw` | R | 0111011 | 000 | 32비트 덧셈·뺄셈 후 부호 확장 |
| `sllw` · `srlw` · `sraw` | R | 0111011 | 001 · 101 · 101 | 32비트 시프트 후 부호 확장 |

- RV64에서 시프트량은 6비트(0–63)이고, `*w` 명령은 5비트(0–31)다.

## 명령어 목록 — M 확장 (곱셈·나눗셈)
모두 R 형식, opcode 0110011, funct7 0000001이다. RV64에서는 opcode 0111011로 `mulw`·`divw`·`divuw`·`remw`·`remuw`가 더해진다.

| 명령 | funct3 | 동작 |
|---|---|---|
| `mul` | 000 | 곱의 하위 XLEN비트 |
| `mulh` | 001 | 곱의 상위 XLEN비트 (부호 × 부호) |
| `mulhsu` | 010 | 상위 비트 (부호 × 부호 없음) |
| `mulhu` | 011 | 상위 비트 (부호 없음 × 부호 없음) |
| `div` · `divu` | 100 · 101 | 몫 (0 쪽으로 버림) |
| `rem` · `remu` | 110 · 111 | 나머지 (부호는 피제수를 따름) |

- **0으로 나누기**: 예외를 내지 않는다. `div`·`divu`의 몫은 모든 비트가 1(−1 / 최대값), `rem`·`remu`의 나머지는 피제수 그대로다.
- **부호 오버플로**: −2³¹ ÷ −1(RV32)은 몫이 −2³¹, 나머지가 0이다.
- 64비트 곱 전체가 필요하면 `mulh`와 `mul`을 같은 피연산자로 연달아 쓴다. 구현은 두 명령을 하나로 합쳐 처리할 수 있다.

## 명령어 목록 — CSR 접근 (Zicsr)
SYSTEM opcode(1110011)를 쓰고, 12비트 필드가 CSR 번호다.

| 명령 | funct3 | 동작 |
|---|---|---|
| `csrrw rd, csr, rs1` | 001 | rd = CSR, CSR = rs1 (읽고 쓰기) |
| `csrrs` | 010 | rd = CSR, CSR \|= rs1 (비트 켜기) |
| `csrrc` | 011 | rd = CSR, CSR &= ~rs1 (비트 끄기) |
| `csrrwi` · `csrrsi` · `csrrci` | 101 · 110 · 111 | rs1 자리의 5비트를 즉시값으로 |

## 의사 명령 — 어셈블러가 바꿔 주는 것
| 의사 명령 | 실제 명령 |
|---|---|
| `nop` | `addi x0, x0, 0` |
| `mv rd, rs` | `addi rd, rs, 0` |
| `not rd, rs` | `xori rd, rs, -1` |
| `neg rd, rs` | `sub rd, x0, rs` |
| `seqz rd, rs` · `snez rd, rs` | `sltiu rd, rs, 1` · `sltu rd, x0, rs` |
| `li rd, imm` | 12비트 안이면 `addi rd, x0, imm`, 아니면 `lui` + `addi` |
| `la rd, symbol` | `auipc rd, %pcrel_hi(symbol)` + `addi rd, rd, %pcrel_lo(...)` |
| `beqz rs, off` · `bnez rs, off` | `beq rs, x0, off` · `bne rs, x0, off` |
| `bgt rs, rt, off` · `ble rs, rt, off` | `blt rt, rs, off` · `bge rt, rs, off` (피연산자 순서를 바꿈) |
| `j off` | `jal x0, off` |
| `jr rs` | `jalr x0, 0(rs)` |
| `ret` | `jalr x0, 0(ra)` |
| `call f` | `auipc ra, %hi` + `jalr ra, %lo(ra)` (가까우면 `jal ra, f`) |
| `tail f` | `auipc t1, %hi` + `jalr x0, %lo(t1)` |

**`li`로 32비트 상수 만들기 — 부호 확장 보정**
- `addi`의 12비트 즉시값은 부호 확장된다. 그래서 하위 12비트의 최상위 비트가 1이면, `lui`에 줄 상위 20비트를 1 올려야 한다.
- 예: `li a0, 0x12345FFF`
	- 하위 12비트 0xFFF는 부호 확장하면 −1이다.
	- 그래서 `lui a0, 0x12346` → a0 = 0x12346000
	- `addi a0, a0, -1` → a0 = 0x12345FFF
- `la`·`call`의 `%hi`·`%lo`도 같은 이유로 링커가 상위 부분을 보정한다.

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
자세한 전환 메커니즘은 [[06-02_Privilege_Modes_Protection]] 참조. 임베디드는 M모드만으로 동작 가능(OS 없이), 리눅스급 OS는 M/S/U 전부 사용.

## 생태계·실측 연결
- SiFive(코어 IP) · Chipyard/Rocket/BOOM(오픈소스 코어, 실제로 빌드해볼 수 있는 대상) — [[04-09_Microarchitecture_In_Real_Chips]].
- 임베디드·가속기 제어코어·중국(라이선스 독립 전략)에서 특히 채택.

## 출처
- 명령어 표(opcode·funct3·funct7·동작): *The RISC-V Instruction Set Manual, Volume I* — RV32I·RV64I 기본 정수 명령 장, "M" 확장 장, Zicsr 장, "RV32/64G Instruction Set Listings" 표
- 의사 명령: *RISC-V Assembly Programmer's Manual*(riscv-non-isa/riscv-asm-manual)
- x0 하드와이어 0, M/A/F/D/C 확장 문자, M/S/U 특권모드 인코딩: *The RISC-V Instruction Set Manual*(Volume I·II)
- 호출규약 레지스터 표(ra/sp/gp/tp/a0-a7/s0-s11/t0-t6): RISC-V ELF psABI(riscv-cc.adoc)

## TODO(남은 것)
- V 확장(벡터) 레지스터 구조·AI 저정밀 포맷과의 연결 세부 — [[10-03_Low_Precision_Formats]]에 일부 있으나 이 노트에서 교차검증 안 함.
