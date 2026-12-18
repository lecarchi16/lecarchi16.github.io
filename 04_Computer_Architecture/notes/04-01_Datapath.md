---
id: 04-01_Datapath
title: 프로세서 구현 — 단일사이클 · 멀티사이클 데이터패스
type: concept
domain: [fundamentals]
status: draft
related: ["04-02_Pipelining", "04-08_CPU_Microarchitecture_OoO"]
source: ["COD RISC-V 2e §4.2~4.5", "DDCA RISC-V edition Ch.7(단일/멀티사이클 부분)", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch7.pdf"]
---

# 프로세서 구현 — 단일사이클 · 멀티사이클 데이터패스

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 상태와 조합 경로

프로세서의 architectural state는 PC·레지스터·메모리 등 프로그램에서 관찰하는 상태다. ALU·MUX·디코더는 현재 상태와 명령에서 다음 상태를 계산한다. 제어 신호가 데이터가 흐를 경로와 기록 시점을 고른다. *COD 2e §4.2–4.5* (PDF p.339)

## 단일사이클 데이터패스

`lw rd, imm(rs1)`는 PC로 명령 읽기→레지스터 읽기→주소 덧셈→데이터 메모리 읽기→rd 기록을 한 긴 사이클에 수행한다. R-type은 ALU 결과를, load는 메모리 결과를 기록하도록 MUX를 고른다. store는 메모리에 쓰되 레지스터파일에는 쓰지 않는다. 분기는 비교 결과에 따라 다음 PC를 선택한다.

메인 디코더는 opcode로 RegWrite·MemWrite·ALUSrc·결과 선택 등을 정하고, ALU 디코더는 funct 필드와 연산 종류로 구체적 ALU 동작을 고른다. 제어 신호 이름과 분기 계산 위치는 구현마다 다르다. 교재의 메모리를 조합 읽기로 가정한 회로를 동기식 FPGA BRAM에 그대로 연결할 수는 없다.

<figure>
<svg viewBox="0 0 800 260" role="img" aria-label="단일사이클 RISC-V 데이터패스의 주요 블록과 데이터 흐름">
<defs><marker id="dp1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="20" y="90" width="90" height="50" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="65" y="113" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">PC</text>
<text x="65" y="129" text-anchor="middle" font-size="8.5" fill="var(--sub)">+4 / 분기</text>
<path d="M110 115 H150" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#dp1)"/>
<rect x="150" y="90" width="110" height="50" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="205" y="113" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">명령 메모리</text>
<text x="205" y="129" text-anchor="middle" font-size="8.5" fill="var(--sub)">IF</text>
<path d="M260 115 H300" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#dp1)"/>
<rect x="300" y="60" width="120" height="110" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="360" y="83" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">레지스터파일</text>
<text x="360" y="100" text-anchor="middle" font-size="8.5" fill="var(--sub)">rs1,rs2 읽기</text>
<text x="360" y="155" text-anchor="middle" font-size="8.5" fill="var(--sub)">rd 쓰기(WB)</text>
<path d="M420 100 H460" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#dp1)"/>
<rect x="460" y="70" width="110" height="60" rx="6" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/>
<text x="515" y="94" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">ALU</text>
<text x="515" y="111" text-anchor="middle" font-size="8.5" fill="var(--sub)">EX</text>
<path d="M570 100 H610" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#dp1)"/>
<rect x="610" y="60" width="110" height="60" rx="6" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="665" y="84" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">데이터 메모리</text>
<text x="665" y="101" text-anchor="middle" font-size="8.5" fill="var(--sub)">MEM (lw/sw)</text>
<path d="M665 120 V155" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="3 3" marker-end="url(#dp1)"/>
<path d="M665 155 H360 V170" fill="none" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="3 3" marker-end="url(#dp1)"/>
<text x="500" y="150" text-anchor="middle" font-size="8.5" fill="var(--sub)">load 결과 → WB로 되돌림</text>
<rect x="300" y="200" width="160" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="380" y="224" text-anchor="middle" font-size="10.5" fill="var(--fg)">메인/ALU 디코더(제어)</text>
<path d="M380 200 V150" stroke="var(--sub)" stroke-width="1.1" stroke-dasharray="2 3"/>
<text x="150" y="30" font-size="9" fill="var(--sub)">실선: 데이터 경로 · 점선: 제어/피드백</text>
</svg>
<figcaption class="figcap">그림 — 단일사이클 데이터패스: PC→명령메모리→레지스터파일→ALU→데이터메모리를 한 클럭에 거치고, load 결과는 writeback으로 되돌아간다</figcaption>
</figure>

## 멀티사이클과 FSM

fetch→decode→execute→memory→writeback을 여러 사이클로 나누고 IR·중간 결과 레지스터에 값을 보존한다. ALU·메모리 같은 자원을 서로 다른 사이클에 재사용할 수 있다. FSM은 현재 상태·opcode·조건에서 다음 상태와 제어 출력을 정한다.

예를 들어 load는 주소 계산 뒤 메모리 읽기와 writeback이 필요하고, store는 writeback 없이 끝난다. 상태가 바뀌어도 필요한 피연산자와 주소를 잃지 않도록 임시 레지스터가 필요하다. *DDCA RISC-V Ch.7 강의자료*

- 이 제어 장치는 상태가 명령어 단계(fetch, decode, …)이고 출력이 그 단계의 제어 신호인 Moore FSM이다. 다음 상태만 opcode에 따라 갈린다. 설계 절차, 상태 인코딩, SystemVerilog 패턴은 [[01-03_Sequential_Logic]].

## 성능 비교

$$T=IC\times CPI\times T_{clk}$$

계산 예: 단일사이클 800 ps·CPI 1과 멀티사이클 200 ps·평균 CPI 3.5를 비교하면 명령당 평균 시간은 800 ps와 700 ps다. 멀티사이클은 **더 짧은 주기·더 높은 주파수**를 사용할 수 있어 유리한 경우가 있다. CPI가 5라면 1000 ps이므로 항상 빠르지는 않다.

파이프라인은 서로 다른 명령의 단계를 겹친다. 단순 멀티사이클과 달리 여러 명령의 상태를 동시에 보관하고 hazard를 처리해야 한다. 단계 분할과 하드웨어 자원 구성은 별개 선택이며 멀티사이클 회로를 그대로 겹치기만 하는 것은 아니다. [[04-02_Pipelining]], [[04-08_CPU_Microarchitecture_OoO]] 참조.

## 과목 자료와의 경계

현재 Coursework에 COSE221 폴더는 없고 COSE222의 프로세서 강의 정리본은 존재한다. 이 노트는 자습용 구조·연결 설명이며 과목 강의의 본문·문제·회로도를 복사하지 않는다.

## TODO(검증 필요)

- 단일/멀티사이클 예제에 실제 지연값을 넣고 임계경로·평균 CPI를 계산한다.
- RTL 구현 시 메모리 읽기 지연과 분기·예외 처리 범위를 명시하고 파형으로 확인한다.
