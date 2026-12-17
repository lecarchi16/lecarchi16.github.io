---
id: 기초_메모리순서_ISA계약
title: 메모리 순서 — ISA가 보장하는 것
type: concept
domain: [fundamentals]
status: draft
related: ["기초_캐시_일관성", "기초_ISA_명령어집합", "기초_동기화_원자연산"]
source: ["14_ISA.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/14_ISA.md", "https://docs.riscv.org/reference/isa/v20260120/unpriv/rvwmo.html", "Study/CS/Computer_Architecture/_Papers/pdfs/2021_Shull_Execution_Dependence_Extension.pdf"]
---

# 메모리 순서 — ISA가 보장하는 것

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 일관성과 순서 계약

cache coherence는 같은 주소의 쓰기들이 어떤 순서로 보이는지와 관련된다. memory consistency는 여러 주소의 load/store 사이에서 어떤 관찰 결과를 허용하는지 규정한다. coherent cache가 있어도 모든 접근이 프로그램 순서대로 보이는 것은 아니다. [[기초_캐시_일관성]]과 이 노트의 경계다. [ISA 계보 2](/arch/papers/14_ISA).

Sequential Consistency(SC)는 모든 thread의 접근을 하나의 순서에 놓되 각 thread의 프로그램 순서를 보존한 것과 같은 결과를 요구한다. 약한 모델은 일부 순서를 완화하고 명시적 동기화·의존성 등의 규칙으로 필요한 관계를 지정한다. 이는 CPU의 실제 실행 시간표와 같은 것이 아니라 허용 결과의 계약이다.

## TSO와 RVWMO

일반적인 x86 write-back 메모리의 TSO는 store→load를 서로 다른 주소에서 느슨하게 보일 수 있게 한다. 초기 x=y=0에서 다음 store-buffering 시험을 보자.

```text
Thread 0: x = 1; r0 = y;
Thread 1: y = 1; r1 = x;
```

<figure>
<svg viewBox="0 0 700 220" role="img" aria-label="store-buffering litmus test에서 TSO가 허용하는 r0=r1=0 결과와 SC가 이를 금지하는 이유(순환 의존)">
<text x="16" y="18" font-size="11" font-weight="700" fill="var(--fg)">Thread 0</text>
<rect x="16" y="28" width="150" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="91" y="48" text-anchor="middle" font-size="9.5" fill="var(--fg)">x = 1</text>
<rect x="16" y="68" width="150" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="91" y="88" text-anchor="middle" font-size="9.5" fill="var(--fg)">r0 = y (읽음: 0)</text>
<text x="400" y="18" font-size="11" font-weight="700" fill="var(--fg)">Thread 1</text>
<rect x="400" y="28" width="150" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="475" y="48" text-anchor="middle" font-size="9.5" fill="var(--fg)">y = 1</text>
<rect x="400" y="68" width="150" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="475" y="88" text-anchor="middle" font-size="9.5" fill="var(--fg)">r1 = x (읽음: 0)</text>
<text x="350" y="130" text-anchor="middle" font-size="10" fill="var(--fg)">TSO: 각 thread가 자기 store를 store buffer에 넣고</text>
<text x="350" y="146" text-anchor="middle" font-size="10" fill="var(--fg)">상대에 보이기 전에 load를 먼저 실행 → r0=r1=0 허용</text>
<text x="350" y="180" text-anchor="middle" font-size="10" fill="var(--cmp)">SC: 두 load가 모두 상대 store보다 앞서야 하므로</text>
<text x="350" y="196" text-anchor="middle" font-size="10" fill="var(--cmp)">"x=1 앞 r1=x" ∧ "y=1 앞 r0=y"가 순환 → 불가능</text>
</svg>
<figcaption class="figcap">그림 — store-buffering litmus test. TSO는 자기 store가 아직 상대에 안 보인 채로 load를 허용해 r0=r1=0이 가능하지만, SC는 이 결과가 순환 의존을 만들어 금지한다</figcaption>
</figure>

각 thread가 자기 store가 다른 코어에 보이기 전에 load를 수행하면 r0=r1=0이 가능하다. SC에서는 두 load가 모두 상대 store보다 앞서야 해 순환이 생기므로 이 결과가 불가능하다. 이는 ISA 수준 모형이며 plain C/C++ data race를 허용한다는 뜻은 아니다.

RVWMO는 preserved program order·의존성·원자성 등의 제약 안에서 TSO보다 많은 재배치를 허용한다. “아무 순서나 가능”은 아니다. RISC-V Ztso는 기본 RVWMO에 더 강한 순서 규칙을 더하는 별도 확장이다. [RVWMO 명세 v2.0](https://docs.riscv.org/reference/isa/v20260120/unpriv/rvwmo.html).

## fence·acquire·release

RISC-V `fence rw,rw`는 앞쪽 read/write와 뒤쪽 read/write 사이의 해당 순서를 요구한다. fence가 모든 cache를 비우거나 다른 thread를 함께 멈추게 하는 것은 아니다. I/O·명령 fetch에는 별도 범위와 규칙이 있다. `fence.i`·주소변환 fence를 일반 데이터 fence와 바꿔 쓸 수 없다.

release는 앞의 데이터 갱신을 공개하고 acquire는 그 동기화를 관찰한 뒤의 접근을 제한한다. [[기초_동기화_원자연산]]의 AMO/LR/SC 원자성과 주변 접근의 순서를 함께 설계해야 한다. compiler barrier와 CPU fence도 다른 층이다.

C/C++에서는 `data` 기록→flag의 release store, flag를 읽는 acquire load→`data` 읽기와 같이 언어의 happens-before 관계를 구성한다. 언어 atomic의 ISA 명령 매핑은 target·ABI·확장에 따라 확인해야 한다. [EDE 연구 진입점](/arch/papers/doc/Reading_List_By_Domain#paper-26659717ac9362d8)은 기존 ISA와 구분한다.

## TODO(검증 필요)

- store-buffering·message-passing litmus를 herd 계열 도구로 검사하고 실제 반복 실행 결과와 구분한다.
- x86의 non-temporal·장치 메모리 및 RISC-V I/O ordering은 해당 공식 명세로 별도 대조한다.
