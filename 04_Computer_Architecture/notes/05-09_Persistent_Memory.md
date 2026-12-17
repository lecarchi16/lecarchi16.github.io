---
id: 05-09_Persistent_Memory
title: 영속 메모리(Persistent Memory)
type: concept
domain: [memory]
status: draft
related: ["05-03_Virtual_Memory_MMU_TLB", "05-07_PIM_NDP"]
source: ["04_Memory.md 계보5", "Study/CS/Computer_Architecture/_Papers/maps/04_Memory.md", "https://pmem.io/glossary/", "Study/CS/Computer_Architecture/_Papers/pdfs/2014_Pelley_Memory_persistency.pdf"]
---

# 영속 메모리(Persistent Memory)

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 바이트 접근과 장애 후 상태

persistent memory는 load/store로 접근하는 비휘발성 저장 영역을 제공하는 프로그래밍 모델이다. 매체가 DRAM과 같은 지연·대역폭을 갖는다는 뜻은 아니다. 비휘발성 매체라도 CPU cache·controller buffer가 휘발성이면 store 직후 전원 장애에서 값이 유실될 수 있다. [Memory 계보 5](/arch/papers/04_Memory), [Memory Persistency](/arch/papers/doc/Reading_List_By_Domain#paper-dea0c351ae2c2ba1).

다른 코어에 보이는 순서를 규정하는 consistency와, 장애 뒤 복구 가능한 쓰기 순서를 규정하는 persistency를 나눈다. “보인다”와 “영속적이다”는 persistence domain에 따라 다르다. 영속 메모리는 [[05-07_PIM_NDP]]의 연산 위치 변경과도 별개 개념이다.

## flush·fence·persistence domain

x86의 ADR 기반 예에서는 dirty line을 `CLWB`/`CLFLUSHOPT` 등으로 writeback하고 `SFENCE`로 관련 완료·순서를 보장하는 절차를 사용한다. `SFENCE` 하나가 cache의 모든 dirty line을 매체에 쓰는 것은 아니다. eADR처럼 cache까지 전원 장애 보호 영역에 포함하는 경우 필요한 절차가 달라진다. 대상 플랫폼과 API의 보장을 먼저 확인한다. [PMDK persistence 용어](https://pmem.io/glossary/).

주소변환·TLB 관리 명령도 persistence fence와 다른 기능이다. `mmap` 또는 DAX mapping의 존재만으로 응용의 여러 store가 transaction이 되지는 않는다.

## 복구 가능한 갱신

새 노드의 데이터를 쓴 뒤 head pointer를 갱신하는 자료구조를 생각하자.

1. 새 노드 본문을 기록하고 영속성을 확보한다.
2. head를 새 노드로 바꾼다.
3. head의 영속성을 확보한다.

<figure>
<svg viewBox="0 0 760 160" role="img" aria-label="노드 본문 기록과 영속화, head 갱신과 영속화의 순서, 그 사이 전원 장애가 나면 head가 깨진 노드를 가리키는 위험">
<defs><marker id="pm1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="20" y="30" width="140" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="90" y="54" text-anchor="middle" font-size="9.5" fill="var(--fg)">① 노드 본문 기록</text>
<path d="M160 50 H210" stroke="var(--sub)" stroke-width="1.3" marker-end="url(#pm1)"/>
<rect x="210" y="30" width="110" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="265" y="54" text-anchor="middle" font-size="9.5" fill="var(--fg)">flush+fence</text>
<path d="M320 50 H370" stroke="var(--sub)" stroke-width="1.3" marker-end="url(#pm1)"/>
<rect x="370" y="30" width="140" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="440" y="54" text-anchor="middle" font-size="9.5" fill="var(--fg)">② head 갱신</text>
<path d="M510 50 H560" stroke="var(--sub)" stroke-width="1.3" marker-end="url(#pm1)"/>
<rect x="560" y="30" width="110" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="615" y="54" text-anchor="middle" font-size="9.5" fill="var(--fg)">flush+fence</text>
<rect x="320" y="90" width="190" height="40" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)" stroke-dasharray="4 3"/>
<text x="415" y="110" text-anchor="middle" font-size="9" fill="var(--fg)">여기서 전원 장애면</text>
<text x="415" y="126" text-anchor="middle" font-size="8.5" fill="var(--fg)">head가 아직 안 바뀜 → 안전(옛 상태로 복구)</text>
<path d="M440 90 V70" stroke="var(--cmp)" stroke-width="1.2" stroke-dasharray="2 3"/>
</svg>
<figcaption class="figcap">그림 — ①을 영속화하기 전엔 head가 옛 상태를 가리키므로 안전하다. 순서를 바꿔 head를 먼저 영속화하면, ① 완료 전 장애 시 head가 아직 쓰이지 않은 노드를 가리키는 깨진 상태가 된다</figcaption>
</figure>

순서를 어기면 head는 남았는데 노드 본문이 유실된 상태로 복구될 수 있다. 여러 field를 원자적으로 바꾸려면 undo/redo log·copy-on-write·transaction 같은 절차가 필요하다. cache line 크기와 장애 원자적 쓰기 단위는 같다고 가정하지 않는다. persistent pointer는 재시작 후 mapping 주소가 달라질 수 있어 offset 기반 표현을 사용할 수 있다.

## 가상메모리와 저장 관리

[[05-03_Virtual_Memory_MMU_TLB]]의 주소변환 자체가 반드시 새 단계로 늘어나는 것은 아니다. 추가 난점은 영속 객체의 수명·주소 재배치·allocator metadata·page mapping과 복구 일관성이다. 파일시스템 경로의 `fsync`와 load/store persistent mapping 경로의 flush 절차도 같은 API가 아니다.

## TODO(검증 필요)

- 목표 장치의 persistence domain·장애 원자성·DAX/API 지원을 확인한다. 제품 가용성을 이 노트에서 단정하지 않는다.
- 노드/로그 갱신의 각 단계에 crash를 주입해 재시작 후 불변식을 검사한다.
