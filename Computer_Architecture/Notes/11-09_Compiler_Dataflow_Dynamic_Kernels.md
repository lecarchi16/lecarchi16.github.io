---
id: 11-09_Compiler_Dataflow_Dynamic_Kernels
title: 컴파일러 — 데이터플로·동적 커널 추상화
type: concept
domain: [systems]
status: draft
related: ["11-08_Compiler_Code_Generation", "07-02_GPU_Compiler"]
source: ["13_Compiler.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/13_Compiler.md", "https://docs.pytorch.org/docs/main/user_guide/torch_compiler/compile/programming_model.recompilation.html", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Jin_Event_Tensor_Unified.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Breuer_Einsum_Trees.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2021_Nigam_Compiler_Infrastructure_Accelerator_v2.pdf"]
---

# 컴파일러 — 데이터플로·동적 커널 추상화

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 그래프·커널·실행기를 나눈다

그래프는 operator와 데이터 의존성, kernel은 장치에서 실행할 코드 단위, 실행기는 준비된 작업의 발행·완료·메모리 수명을 관리한다. 하나의 그래프가 여러 kernel이 될 수 있고, 여러 operator를 하나의 kernel로 fusion할 수도 있다. [[11-08_Compiler_Code_Generation]], [Compiler 계보 3](/arch/papers/13_Compiler).

## 정적 컴파일과 동적 특수화

정적 그래프는 입력 shape·흐름 등을 미리 알 때 fusion·buffer 재사용·schedule을 계획하기 쉽다. 동적 shape·조건·가변 길이는 symbolic dimension·guard·분기별 코드·런타임 작업 발행 등으로 처리할 수 있다. 동적 입력을 받는다고 매 요청마다 새 기계어를 생성해야 하는 것은 아니다.

<figure>
<svg viewBox="0 0 700 150" role="img" aria-label="JIT 컴파일러가 guard로 입력 shape을 확인해 캐시된 코드를 재사용하거나, 안 맞으면 재컴파일하는 흐름">
<defs><marker id="jt1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="20" y="50" width="120" height="40" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="80" y="74" text-anchor="middle" font-size="9.5" fill="var(--fg)">새 입력 도착</text>
<path d="M140 70 H200" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#jt1)"/>
<rect x="200" y="50" width="120" height="40" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="260" y="74" text-anchor="middle" font-size="9.5" fill="var(--fg)">guard 검사</text>
<path d="M320 60 H380" stroke="var(--accent)" stroke-width="1.4" marker-end="url(#jt1)"/>
<text x="350" y="52" text-anchor="middle" font-size="8" fill="var(--accent)">맞음</text>
<rect x="380" y="20" width="160" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="460" y="44" text-anchor="middle" font-size="9.5" fill="var(--fg)">캐시된 코드 재사용</text>
<path d="M320 80 H380" stroke="var(--mem)" stroke-width="1.4" marker-end="url(#jt1)"/>
<text x="350" y="98" text-anchor="middle" font-size="8" fill="var(--mem)">틀림</text>
<rect x="380" y="90" width="160" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="460" y="114" text-anchor="middle" font-size="9" fill="var(--fg)">재컴파일(또는 일반실행)</text>
<text x="550" y="60" font-size="8.5" fill="var(--sub)">첫 compile 시간과 steady-state</text>
<text x="550" y="74" font-size="8.5" fill="var(--sub)">latency는 따로 측정</text>
</svg>
<figcaption class="figcap">그림 — JIT는 매번 새로 컴파일하지 않고 guard로 이전과 같은 shape인지 확인한 뒤 캐시된 코드를 재사용하거나, 다를 때만 재컴파일한다</figcaption>
</figure>

JIT는 관찰한 입력·target에 맞춰 코드를 만들고 cache할 수 있다. guard가 맞으면 재사용하고 틀리면 다른 코드·재컴파일·일반 실행으로 전환한다. 첫 compile 시간과 이후 steady-state latency, cache miss 빈도를 나눠 잰다. graph break도 반드시 새 컴파일과 같은 사건은 아니다. [PyTorch 재컴파일 문서](https://docs.pytorch.org/docs/main/user_guide/torch_compiler/compile/programming_model.recompilation.html).

## 데이터플로와 dynamic megakernel

데이터플로는 선행 데이터·event가 준비되면 작업이 실행 가능해지는 관계를 표현한다. persistent/megakernel은 여러 tile task를 한 긴 device kernel 안에서 처리해 launch 간격·전역 동기화 비용을 줄이려는 방식이다. 이 경우 **런타임 task scheduling**과 **런타임 코드 생성**을 구분한다.

[Event Tensor](/arch/papers/doc/Reading_List_By_Domain#paper-567c22fd51120278)는 동적 megakernel의 tile 의존성을 표현하는 추상화다. `notify/wait` 같은 event가 있으면 연산 순서뿐 아니라 데이터 가시성·buffer 수명·다중 소비자·queue 용량·진행 보장을 정해야 한다. 모든 SM이 기다리는 작업으로 채워져 producer가 실행되지 못하는 형태의 deadlock도 피해야 한다.

## fusion의 이익과 비용

A→B→C를 합치면 중간값의 DRAM 저장·다음 launch를 줄일 수 있다. 그러나 더 큰 live state가 register/shared memory를 늘리고 occupancy를 낮추거나 spill을 만들 수 있다. 서로 다른 최적 tile·병렬도를 가진 연산을 억지로 합치는 것도 손해다.

[Einsum Trees](/arch/papers/doc/Reading_List_By_Domain#paper-5b723c9a0b40316a)는 contraction 순서·중간 결과 배치, [Calyx](/arch/papers/doc/Reading_List_By_Domain#paper-1d1460b89c016cbb)는 accelerator generator의 control/resource 표현으로 연결한다. [[07-02_GPU_Compiler]]는 최종 lane·register 배치와 target 명령을 담당한다.

## TODO(검증 필요)

- 가변 batch/길이 예제에서 graph 수·guard 실패·재컴파일 시간·steady-state latency를 따로 기록한다.
- Event Tensor의 event 가시성·queue 진행·buffer 재사용 계약을 원문과 실행 예제로 대조한다.
