---
id: 02-06_Assembler_Linker_Loader
title: 프로그램 변환 — 어셈블러 · 링커 · 로더
type: concept
domain: [fundamentals]
status: draft
related: ["02-01_ISA", "06-02_Privilege_Modes_Protection", "05-03_Virtual_Memory_MMU_TLB"]
source: ["COD RISC-V 2e §2.12", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf"]
---

# 프로그램 변환 — 어셈블러 · 링커 · 로더

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 소스에서 프로세스까지

`C/C++ → assembly → relocatable object → executable/shared object → process`는 논리적 단계다. 도구가 단계를 합치거나 LTO가 링크 시 최적화를 해도 각 단계의 책임은 남는다. *COD 2e §2.12* (PDF p.167)

<figure>
<svg viewBox="0 0 800 160" role="img" aria-label="소스코드가 컴파일러·어셈블러·링커·로더를 거쳐 실행 중인 프로세스가 되는 네 단계 흐름">
<defs><marker id="pg1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="40" width="130" height="50" fill="var(--inset)" stroke="var(--line-2)"/><text x="85" y="60">소스(.c)</text><text x="85" y="76" font-size="8.5" fill="var(--sub)">C/C++</text>
  <rect x="190" y="40" width="130" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="255" y="60">어셈블리(.s)</text><text x="255" y="76" font-size="8.5" fill="var(--sub)">컴파일러</text>
  <rect x="360" y="40" width="130" height="50" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="425" y="60">객체(.o)</text><text x="425" y="76" font-size="8.5" fill="var(--sub)">어셈블러 · relocation 기록</text>
  <rect x="530" y="40" width="130" height="50" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="595" y="60">실행파일</text><text x="595" y="76" font-size="8.5" fill="var(--sub)">링커 · 심볼 해결</text>
  <rect x="700" y="40" width="85" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="742" y="60">프로세스</text><text x="742" y="76" font-size="8.5" fill="var(--sub)">로더</text>
</g>
<path d="M150 65 H190 M320 65 H360 M490 65 H530 M660 65 H700" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#pg1)"/>
<text x="400" y="120" text-anchor="middle" font-size="9" fill="var(--sub)">다른 .o·라이브러리도 링크 단계에서 같이 결합된다 — 한 소스 파일만으론 끝나지 않는 흐름</text>
</svg>
<figcaption class="figcap">그림 — 소스에서 실행 중인 프로세스까지: 각 화살표가 한 도구의 책임 경계다</figcaption>
</figure>

1. 컴파일러는 타입·연산 의미를 분석하고 최적화한 뒤 목표 ISA의 연산·레지스터·호출 규약에 맞춘 코드를 만든다.
2. 어셈블러는 명령을 인코딩하고 section·symbol table·relocation 항목을 갖는 객체 파일을 만든다.
3. 링커는 객체와 라이브러리를 결합해 심볼을 해결하고 주소 배치에 맞춰 참조를 수정한다.
4. 로더와 동적 링커는 실행에 필요한 메모리 매핑과 라이브러리 연결을 준비한다.

## 어셈블러와 재배치

`call foo`의 `foo`가 다른 객체에 정의돼 있으면 어셈블러는 최종 주소를 알 수 없다. 따라서 미해결 심볼과 그 참조를 어떻게 고칠지 relocation으로 기록한다. 모든 라벨이 미해결 심볼인 것은 아니다. 같은 객체 안의 일부 참조는 이미 계산할 수 있다.

객체 파일에는 보통 코드 `.text`, 초기화 데이터 `.data`, 읽기 전용 데이터, 초기값 0인 영역의 크기 정보 `.bss` 등이 있다. `.bss`의 0을 실행 파일에 모두 저장할 필요는 없다. 디버깅 정보와 심볼 정보도 실제 명령 바이트와 다르다.

## 정적·동적 링크

정적 링크는 필요한 라이브러리 코드를 실행 파일에 결합한다. 동적 링크는 공유 객체를 실행 시 연결하며 GOT/PLT 같은 간접 참조를 사용할 수 있다. PIC/PIE는 배치 위치가 달라져도 동작할 수 있게 하며 ASLR과 연결된다. 구현·ABI에 따라 relocation 종류와 지연 심볼 해결 방식은 달라진다.

계산 예: 호출 위치 $P$와 심볼 주소 $S$, 부가 상수 $A$에 대해 PC-relative relocation이 $S+A-P$를 쓰는 형태일 수 있다. 실제 RISC-V 명령 쌍은 즉시값의 범위와 상·하위 비트 분해 규칙을 함께 따라야 한다. 단순히 주소를 명령어에 복사하는 과정은 아니다.

## 로딩과 실행 시작

운영체제는 실행 파일의 segment를 가상주소 공간에 매핑하고 stack·인자·환경·권한을 준비한다. 전체 파일이 미리 물리 메모리에 복사될 필요는 없고 demand paging으로 읽힐 수 있다. 동적 링커가 필요한 공유 객체와 relocation을 처리한 뒤 진입점으로 제어가 넘어간다. 시작 코드는 런타임 초기화를 거쳐 `main`을 부르므로 진입점이 곧 `main`인 것은 아니다.

[[02-01_ISA]]은 실행할 바이트의 의미, [[06-02_Privilege_Modes_Protection]]는 그 바이트를 사용자 모드에서 실행할 권한, [[05-03_Virtual_Memory_MMU_TLB]]는 주소 매핑을 설명한다.

## TODO(검증 필요)

- 작은 2파일 C 예제에서 `objdump`·`readelf`로 미해결 심볼→relocation→최종 호출을 추적한다.
- 사용하는 OS/ABI의 실행 파일 형식과 동적 로딩 순서를 확인한다. ELF 예를 Windows PE에 그대로 적용하지 않는다.
