---
id: 기초_HDL_하드웨어기술언어
title: HDL — 하드웨어 기술 언어(Verilog · SystemVerilog)
type: concept
domain: [fundamentals]
status: draft
related: ["기초_디지털논리_조합회로", "기초_디지털논리_순차회로", "06_EDA_합성_PR"]
source: ["DDCA RISC-V edition Ch.4 (Hardware Description Languages)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch4.pdf"]
---

# HDL — 하드웨어 기술 언어(Verilog · SystemVerilog)

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## HDL이 기술하는 대상

HDL은 문장 순서대로 실행할 프로그램만 쓰는 언어가 아니라 동시 동작하는 회로와 그 검증 환경을 기술하는 언어다. `assign`·서로 다른 always 블록·module instance는 병렬 하드웨어 관계를 표현한다. 시뮬레이터의 사건 처리와 합성된 게이트의 동작을 함께 이해해야 한다. *DDCA RISC-V Ch.4 강의자료*

구조적 기술은 게이트·module instance와 연결을 명시한다. 행동적 기술은 조건·연산으로 원하는 동작을 표현한다. 같은 기능도 합성기가 선택한 셀·배선에 따라 구현이 달라진다. 높은 수준의 표현이라고 물리 비용까지 사라지지는 않는다.

## 조합논리와 상태 기술

```systemverilog
module mux_reg (
    input  logic clk, rst, sel,
    input  logic [7:0] a, b,
    output logic [7:0] q
);
    logic [7:0] d;
    always_comb begin
        d = a;
        if (sel) d = b;
    end
    always_ff @(posedge clk) begin
        if (rst) q <= '0;
        else     q <= d;
    end
endmodule
```

<figure>
<svg viewBox="0 0 760 170" role="img" aria-label="시뮬레이션과 합성이 같은 RTL 코드에서 서로 다른 산출물(파형 대 netlist)을 만드는 두 경로">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">같은 RTL(mux_reg) →</text>
<rect x="20" y="28" width="150" height="40" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="95" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">module mux_reg</text>
<path d="M170 48 H230" stroke="var(--sub)" stroke-width="1.3"/>
<rect x="230" y="20" width="180" height="56" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="320" y="42" text-anchor="middle" font-size="10" fill="var(--fg)">시뮬레이터</text>
<text x="320" y="60" text-anchor="middle" font-size="8.5" fill="var(--sub)">testbench로 사건 처리</text>
<path d="M410 48 H470" stroke="var(--sub)" stroke-width="1.3"/>
<rect x="470" y="20" width="170" height="56" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="555" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">파형(reset/sel/q)</text>
<rect x="230" y="96" width="180" height="56" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="320" y="118" text-anchor="middle" font-size="10" fill="var(--fg)">합성기</text>
<text x="320" y="136" text-anchor="middle" font-size="8.5" fill="var(--sub)">지원 RTL → 게이트</text>
<path d="M410 124 H470" stroke="var(--sub)" stroke-width="1.3"/>
<rect x="470" y="96" width="170" height="56" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="555" y="128" text-anchor="middle" font-size="9.5" fill="var(--fg)">netlist(게이트)</text>
<text x="400" y="162" text-anchor="middle" font-size="8.5" fill="var(--sub)">합성 성공 ≠ 기능·timing·CDC 검증 — 06_EDA_합성_PR의 STA에서 실제 지연 확인</text>
</svg>
<figcaption class="figcap">그림 — 같은 RTL이 시뮬레이터에서는 파형으로, 합성기에서는 게이트 netlist로 각기 다른 산출물이 된다</figcaption>
</figure>

첫 블록은 모든 경로에서 d에 값을 주는 MUX다. 둘째 블록은 동기식 active-high reset을 가진 레지스터다. `always_comb`에 대입 누락이 있으면 값 유지가 필요해져 latch가 추론되거나 도구가 오류를 낼 수 있다. 조합 기술의 blocking `=`, clocked 상태 갱신의 nonblocking `<=`를 기본으로 삼으면 의도와 시뮬레이션의 불일치를 줄일 수 있다.

nonblocking은 우변을 현재 사건의 값으로 평가하고 갱신을 뒤로 예약한다. 따라서 두 레지스터의 `q1 <= d; q2 <= q1;`은 q2가 이전 q1을 받는 단계를 표현한다. `<=`가 무조건 “느린 대입”을 뜻하는 것은 아니다.

## 자주 생기는 불일치

- 비트 폭·signedness·상수 크기를 명시하지 않으면 확장·절단·비교 결과가 달라질 수 있다.
- 한 신호를 여러 procedural block에서 구동하면 충돌하거나 합성할 수 없는 구조가 된다.
- `#delay`·파일 I/O·일부 검증용 구문은 일반적인 합성 회로를 뜻하지 않는다.
- 시뮬레이션의 X/Z는 물리적인 추가 논리값이라기보다 미정·고임피던스 모델이다. X를 모두 don't-care로 취급하면 오류를 숨길 수 있다.

## 시뮬레이션·합성·물리설계

testbench는 입력을 주고 기대값과 비교한다. 합성은 지원되는 RTL을 게이트/netlist로 변환한다. 합성 성공만으로 기능·timing·CDC가 검증되지는 않는다. [[06_EDA_합성_PR]]의 배치·배선·STA에서 실제 지연·면적·제약을 확인한다.

COSE221 폴더는 현재 없고 COSE222 강의·프로젝트 자료는 존재한다. 여기에는 언어 의미를 설명하는 독립 예제만 두며 제출물이나 과목 풀이를 복제하지 않았다.

## TODO(검증 필요)

- 위 예제를 사용하는 도구에서 compile·lint·reset/선택 파형으로 확인한다. 이 노트 작성 과정에서 HDL 실행은 하지 않았다.
- latch 누락·폭 절단 사례를 실제 경고와 대조한다.
