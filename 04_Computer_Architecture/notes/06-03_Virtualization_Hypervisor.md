---
id: 06-03_Virtualization_Hypervisor
title: 가상화 — 하이퍼바이저 · 가상머신
type: concept
domain: [fundamentals]
status: draft
related: ["06-02_Privilege_Modes_Protection", "02-03_ISA_ARM", "05-03_Virtual_Memory_MMU_TLB"]
source: ["COD RISC-V 2e §5.6", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf"]
---

# 가상화 — 하이퍼바이저 · 가상머신

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## VM이 가상화하는 것

VM은 게스트 OS에 CPU·메모리·장치가 있는 기계처럼 보이는 실행 환경을 제공한다. 하이퍼바이저는 실제 자원을 분배하고 게스트 사이를 격리한다. 프로세스 격리나 컨테이너가 같은 커널을 공유하는 방식과 구분한다. *COD 2e §5.6* (PDF p.573)

## Trap-and-emulate와 가상화 방식

게스트가 특권 상태나 장치를 조작할 때 trap으로 하이퍼바이저에 제어를 넘기고, 하이퍼바이저가 가상 상태를 갱신해 결과를 돌려준다. 일반 사용자 명령까지 매번 해석하는 것은 아니며 가능한 부분은 직접 실행한다. 고전적인 trap-and-emulate가 성립하려면 민감한 동작을 안전하게 가로채거나 대체할 수 있어야 한다.

- 전가상화: 게스트 OS를 가상화 전용으로 수정하지 않아도 기계 인터페이스를 제공한다. 하드웨어 지원이나 이진 변환 등을 사용할 수 있다.
- 반가상화: 게스트가 hypercall·가상화 전용 드라이버 등 협력 인터페이스를 사용한다.

둘은 실제 시스템에서 섞인다. CPU는 하드웨어 가상화로 실행하고 I/O에는 virtio 같은 협력 드라이버를 사용할 수 있다. Type 1/2 분류는 하이퍼바이저의 배치 방식으로, 전가상화/반가상화와 다른 축이다.

<figure>
<svg viewBox="0 0 760 200" role="img" aria-label="게스트의 민감 동작이 trap으로 하이퍼바이저에 넘어가 처리된 뒤 되돌아오는 흐름">
<defs><marker id="vm1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="20" font-size="12" font-weight="700" fill="var(--fg)">게스트 OS</text>
<rect x="16" y="30" width="200" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="116" y="55" text-anchor="middle" font-size="10" fill="var(--fg)">일반 명령 — 직접 실행</text>
<rect x="16" y="80" width="200" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="116" y="105" text-anchor="middle" font-size="10" fill="var(--fg)">민감 동작(특권 레지스터 등)</text>
<path d="M216 100 H280" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#vm1)"/>
<text x="248" y="92" text-anchor="middle" font-size="8.5" fill="var(--sub)">trap</text>
<text x="300" y="20" font-size="12" font-weight="700" fill="var(--fg)">하이퍼바이저</text>
<rect x="300" y="30" width="200" height="90" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/>
<text x="400" y="55" text-anchor="middle" font-size="10" fill="var(--fg)">가상 상태 확인·갱신</text>
<text x="400" y="75" text-anchor="middle" font-size="9" fill="var(--sub)">(전가상화: 해석/대체</text>
<text x="400" y="90" text-anchor="middle" font-size="9" fill="var(--sub)">반가상화: hypercall 처리)</text>
<path d="M500 100 H560" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#vm1)"/>
<text x="530" y="92" text-anchor="middle" font-size="8.5" fill="var(--sub)">반환</text>
<rect x="560" y="80" width="180" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="650" y="105" text-anchor="middle" font-size="10" fill="var(--fg)">게스트 실행 재개</text>
</svg>
<figcaption class="figcap">그림 — 일반 명령은 직접 실행되고(위), 특권 레지스터 등 민감 동작만 trap으로 하이퍼바이저에 넘어가 처리된 뒤 게스트로 되돌아간다</figcaption>
</figure>

## 하드웨어 지원과 특권

ARM EL2는 하이퍼바이저 제어와 stage-2 translation에 연결된다. x86 VMX는 root/non-root 실행 모드와 VM exit를 제공하며 단순히 ring 번호 하나를 추가하는 구조가 아니다. RISC-V H 확장은 HS/VS/VU 상태 등을 통해 게스트 supervisor 실행을 지원한다. [[02-03_ISA_ARM]], [[06-02_Privilege_Modes_Protection]]와 연결하되 세 ISA의 레벨을 같은 이름으로 대응시키지 않는다.

## 2단계 주소변환과 장치

주소는 일반적으로 `guest VA → guest PA → host PA`로 변환된다. 첫 단계는 게스트 OS, 두 번째는 하이퍼바이저가 관리한다. 두 단계의 페이지 테이블을 걷는 비용이 있으므로 TLB·페이지워크 캐시·큰 페이지가 중요하다. 모든 메모리 접근이 두 번 DRAM에 가는 것은 아니다. 결합된 변환이 TLB에 있으면 테이블 순회를 생략할 수 있다.

장치 에뮬레이션은 호환성이 좋지만 exit 비용이 생긴다. 장치 직접 할당에는 DMA를 제한하는 IOMMU, 인터럽트·리셋·장치 공유 정책도 필요하다. 가상 CPU 격리만으로 DMA 격리가 해결되지 않는다. [[05-03_Virtual_Memory_MMU_TLB]] 참조.

## TODO(검증 필요)

- ARM·VMX·RISC-V H 중 한 환경을 골라 trap 진입·게스트 상태 저장·복귀 흐름을 공식 명세와 대조한다.
- nested page walk와 TLB miss 비용을 실제 VM에서 측정한다. TEE의 보안 보장을 일반 VM 격리와 구분한다.
