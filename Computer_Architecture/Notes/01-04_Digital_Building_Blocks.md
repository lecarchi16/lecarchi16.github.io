---
id: 01-04_Digital_Building_Blocks
title: 디지털 빌딩 블록 — 가산기 · ALU · 메모리 어레이
type: concept
domain: [fundamentals]
status: draft
related: ["01-02_Combinational_Logic", "01-03_Sequential_Logic", "04-01_Datapath"]
source: ["DDCA RISC-V edition Ch.5 (Digital Building Blocks)", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/HMC_E85_DDCA/DDCA_Companion/DDCArv_LectureSlides/DDCArv_Ch5.pdf"]
---

# 디지털 빌딩 블록 — 가산기 · ALU · 메모리 어레이

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 가산기에서 ALU까지

ripple-carry는 각 비트가 이전 carry를 기다린다. generate $g_i=a_ib_i$, propagate $p_i=a_i\oplus b_i$라 두면 $c_{i+1}=g_i+p_ic_i$다. carry-lookahead는 이를 전개해 carry를 앞서 계산하고, prefix adder는 그룹 연산을 트리로 구성한다. 단순 모델에서 깊이를 줄여도 배선·fanout·면적 비용이 늘 수 있다. *DDCA RISC-V Ch.5 강의자료*

ALU는 덧셈·뺄셈·AND·OR·비교 등의 결과 중 제어 신호로 하나를 선택한다. 뺄셈은 B를 반전하고 carry-in을 1로 해 가산기를 공유할 수 있다. signed less-than을 단순한 뺄셈 결과의 부호만으로 판단하면 overflow에서 틀린다. 필요하다면 `negative XOR overflow`로 보정한다. unsigned 비교는 carry/borrow의 정의를 따라야 한다.

## 시프터·MUX 트리

산술 오른쪽 shift는 부호 비트를 채우고, 논리 오른쪽 shift는 0을 채운다. barrel shifter는 1·2·4·8…비트 이동을 단계별 MUX로 조합한다. $n$비트에서 대략 $\log_2n$단계 선택으로 가변 shift를 구현하지만 면적은 단순 1비트 shifter보다 크다. rotate는 밀려난 비트를 반대쪽으로 되돌린다.

<figure>
<svg viewBox="0 0 760 180" role="img" aria-label="ALU가 가산기·AND·OR 등 여러 연산 결과 중 제어신호로 하나를 고르는 구성과 barrel shifter의 log2(n)단 MUX 구조">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">ALU — 여러 연산 결과 중 선택</text>
<rect x="20" y="28" width="120" height="100" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="80" y="48" text-anchor="middle" font-size="9" fill="var(--fg)">가산기(+/-)</text>
<text x="80" y="66" text-anchor="middle" font-size="9" fill="var(--fg)">AND / OR</text>
<text x="80" y="84" text-anchor="middle" font-size="9" fill="var(--fg)">비교(SLT)</text>
<path d="M140 48 H180 M140 66 H180 M140 84 H180" stroke="var(--sub)" stroke-width="1"/>
<rect x="180" y="40" width="50" height="70" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="205" y="80" text-anchor="middle" font-size="10" fill="var(--fg)">MUX</text>
<text x="205" y="125" text-anchor="middle" font-size="8" fill="var(--sub)">제어신호(op)가 선택</text>
<text x="320" y="18" font-size="11" font-weight="700" fill="var(--fg)">barrel shifter — log2(n)단 MUX로 가변 shift</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="320" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="365" y="47">±1비트?</text>
  <rect x="430" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="475" y="47">±2비트?</text>
  <rect x="540" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="585" y="47">±4비트?</text>
  <rect x="650" y="30" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="695" y="47">±8비트?</text>
</g>
<path d="M410 43 H430 M520 43 H540 M630 43 H650" stroke="var(--sub)" stroke-width="1.1"/>
<text x="500" y="75" text-anchor="middle" font-size="9" fill="var(--sub)">각 단은 "이 비트만큼 밀까?"를 1비트 제어로 결정 — n비트면 log2(n)단</text>
</svg>
<figcaption class="figcap">그림 — ALU는 여러 연산을 다 계산해두고 제어신호로 결과만 고른다(왼쪽). barrel shifter는 2의 거듭제곱 단위 shift를 단계별 MUX로 이어 임의 shift량을 만든다(오른쪽)</figcaption>
</figure>

MUX는 결과 선택 외에 bypass·주소·입력 선택에도 쓰인다. 기능 유닛을 공유하면 면적을 줄일 수 있지만 선택 경로가 늘어 임계경로가 길어질 수 있다.

## 레지스터파일과 메모리 어레이

레지스터파일은 주소로 지정한 여러 word를 읽고 쓴다. 2-read/1-write 구조는 명령 하나의 두 피연산자를 읽고 결과 하나를 기록하기에 맞는다. 읽기 포트가 늘면 단순 저장 비트 수 이상으로 선택·배선 비용이 커진다. 같은 주소를 읽고 쓰는 경우의 old/new data 동작도 정해야 한다. RISC-V의 x0 읽기=0·쓰기 무시는 ISA를 지키도록 별도 제어한다.

- SRAM: 전원이 있는 동안 상태를 유지하는 셀·wordline·bitline·sense amplifier로 구성하며 refresh가 필요 없다.
- DRAM: 전하로 정보를 저장하고 refresh·sense/restore가 필요하다. SRAM과 접근·밀도 특성이 다르다.
- flip-flop 배열: 작은 구조를 만들기 쉽지만 큰 메모리에서는 전용 array보다 비용이 클 수 있다.

주소 decoder가 wordline을 고르고 bitline이 데이터를 전달한다. SRAM/DRAM을 구분하는 것은 저장 방식이며, 포트 수·읽기 지연·bus 폭은 별도의 인터페이스 조건이다. FPGA에서 추론된 메모리가 실제로 BRAM인지 분산 RAM인지도 확인해야 한다.

## 데이터패스와 연결

[[01-02_Combinational_Logic]]의 선택·덧셈과 [[01-03_Sequential_Logic]]의 상태를 결합한 블록들이 [[04-01_Datapath]]을 만든다. 현재 COSE221 폴더가 없으며 과목 회로도는 복제하지 않았다.

## TODO(검증 필요)

- 같은 폭의 ripple/prefix adder를 동일 라이브러리·제약으로 합성해 면적·지연을 비교한다.
- 레지스터파일의 read-during-write 의미와 포트 증가 비용을 실제 구현으로 확인한다.
