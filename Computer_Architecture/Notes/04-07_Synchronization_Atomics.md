---
id: 04-07_Synchronization_Atomics
title: 동기화 — 원자 연산(LR/SC · AMO)
type: concept
domain: [fundamentals]
status: draft
related: ["02-02_ISA_RISC-V", "05-02_Cache_Coherence", "02-07_Memory_Ordering"]
source: ["COD RISC-V 2e §2.11, §6.2", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf", "https://docs.riscv.org/reference/isa/v20260120/unpriv/a-st-ext.html"]
---

# 동기화 — 원자 연산(LR/SC · AMO)

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## load/store 사이에 생기는 경쟁

공유 변수 `x=0`에서 두 스레드가 `load x; add 1; store x`를 실행하면 둘 다 0을 읽고 1을 저장할 수 있다. 각 load/store가 찢어지지 않아도 **읽기–수정–쓰기 전체**는 원자적이지 않다. 원자 연산은 경쟁하는 관찰자에게 그 갱신이 한 번에 일어난 것처럼 보이는 지점을 제공한다. *COD 2e §2.11* (PDF p.164)

## LR/SC와 AMO

LR은 값을 읽고 reservation set을 설정한다. SC는 예약이 유효할 때만 저장하며, 성공하면 0, 실패하면 0이 아닌 값을 반환한다. 실패하면 저장하지 않고 재시도한다. 예약 범위는 구현 의존이며 다른 코어의 충돌 쓰기 등으로 실패할 수 있다. 값이 같다는 사실만으로 성공을 보장하지 않는다.

```asm
retry:
    lr.w t0, (a0)
    addi t1, t0, 1
    sc.w t2, t1, (a0)
    bnez t2, retry
```

이 예는 카운터 갱신의 원자성만 보인다. 다른 공유 데이터의 공개 순서는 별도 문제다.

<figure>
<svg viewBox="0 0 760 220" role="img" aria-label="두 코어가 같은 주소를 LR/SC로 갱신할 때 한쪽만 성공하고 다른 쪽은 재시도하는 흐름">
<defs><marker id="sy1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="18" font-size="11" fill="var(--sub)">시간 →</text>
<path d="M60 18 H740" stroke="var(--sub)" stroke-width="1.1" marker-end="url(#sy1)"/>
<text x="16" y="60" font-size="12" font-weight="700" fill="var(--fg)">코어 A</text>
<rect x="60" y="40" width="110" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="115" y="61" text-anchor="middle" font-size="10" fill="var(--fg)">LR (예약)</text>
<rect x="180" y="40" width="110" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="235" y="61" text-anchor="middle" font-size="10" fill="var(--fg)">add t1,t0,1</text>
<rect x="300" y="40" width="110" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="355" y="56" text-anchor="middle" font-size="10" fill="var(--fg)">SC</text>
<text x="355" y="70" text-anchor="middle" font-size="8.5" fill="var(--fg)">성공(0 반환)</text>
<text x="16" y="138" font-size="12" font-weight="700" fill="var(--fg)">코어 B</text>
<rect x="100" y="118" width="110" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="155" y="139" text-anchor="middle" font-size="10" fill="var(--fg)">LR (예약)</text>
<rect x="220" y="118" width="110" height="34" fill="var(--sub)" fill-opacity="0.2" stroke="var(--sub)" stroke-dasharray="4 3"/>
<text x="275" y="134" text-anchor="middle" font-size="9" fill="var(--sub)">SC 시도</text>
<text x="275" y="148" text-anchor="middle" font-size="8.5" fill="var(--sub)">예약 무효화됨(실패)</text>
<path d="M330 135 C 400 100 400 56 410 56" fill="none" stroke="var(--mem)" stroke-width="1.4" stroke-dasharray="4 3" marker-end="url(#sy1)"/>
<text x="400" y="92" text-anchor="middle" font-size="8.5" fill="var(--mem)">코어 A의 SC 성공이</text>
<text x="400" y="104" text-anchor="middle" font-size="8.5" fill="var(--mem)">B의 예약을 깨뜨림</text>
<rect x="440" y="118" width="110" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="495" y="139" text-anchor="middle" font-size="10" fill="var(--fg)">retry: LR 재시작</text>
</svg>
<figcaption class="figcap">그림 — 코어 A의 SC가 먼저 성공해 메모리를 갱신하면, 같은 주소를 예약했던 코어 B의 예약은 무효화되어 SC가 실패(0이 아닌 값 반환)하고 B는 LR부터 다시 시작한다</figcaption>
</figure>

AMO는 `amoadd`·`amoswap` 등 읽기–수정–쓰기를 한 명령으로 수행한다. A 확장의 LR/SC와 AMO가 기본 재료이며, CAS 전용 명령은 별도 Zacas 확장이므로 모든 A 구현에 있다고 가정하지 않는다. [RISC-V A 명세](https://docs.riscv.org/reference/isa/v20260120/unpriv/a-st-ext.html)

## 잠금·CAS·진행 보장

스핀락은 원자적 swap/CAS로 0→1 획득을 시도하고, 해제 시 release 의미로 0을 공개한다. 획득에는 acquire가 필요하다. RISC-V에서는 해당 명령의 `aq`·`rl` 또는 적절한 fence로 순서를 표현한다. 실제 C/C++ 코드는 표준 atomic·잠금 API를 사용해 컴파일러 재배치도 통제한다. [[02-07_Memory_Ordering]] 참조.

CAS는 예상값과 같으면 교체하고 성공 여부를 알려준다. LR/SC로 CAS 의미를 구현할 수 있지만, 단순 CAS는 값이 A→B→A로 바뀌는 ABA를 감지하지 못한다. 노드 해제·재사용에는 hazard pointer나 epoch 같은 수명 관리가 추가로 필요하다.

- blocking: 잠금 보유자가 멈추면 다른 스레드도 기다릴 수 있다.
- lock-free: 전체 시스템에서 누군가는 진행한다. 개별 스레드는 굶을 수 있다.
- wait-free: 각 연산이 제한된 단계 안에 끝난다.

원자 명령 하나를 썼다고 자료구조 전체가 lock-free가 되지는 않는다. LR/SC의 진행 보장도 명세의 제한된 반복 조건을 따른다.

## 캐시 일관성과의 접점

같은 cache line을 여러 코어가 갱신하면 소유권이 이동한다. 서로 다른 카운터라도 같은 line에 있으면 false sharing이 발생한다. [[05-02_Cache_Coherence]]은 이 통신 비용을, 이 노트는 ISA가 제공하는 원자적 갱신을 다룬다.

## TODO(검증 필요)

- 목표 RISC-V 구현의 reservation 제약과 LR/SC 진행 보장 조건을 원문·실행으로 대조한다.
- 카운터 집중 갱신과 코어별 분산 갱신에서 재시도율·cache line 이동을 측정한다.
