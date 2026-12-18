---
id: 05-03_Virtual_Memory_MMU_TLB
title: 가상메모리 · MMU · TLB (기초)
type: concept
domain: [fundamentals]
status: reviewed
source: ['DDCA(Harris&Harris, RISC-V edition) Ch.8 Memory Systems + OSTEP(Wisconsin) Virtualization 파트
    — 표준 교과서 지식']
related: [기초_캐시_메모리계층, 기초_인터럽트_예외, 05_CXL, 04_PIM, 09_하드웨어_보안]
legacy_cross_link_note: COSE222_컴퓨터구조(2026-2, 김영근) · DCSS301_운영체제(가상메모리 정책) · COSE321 05_ExamPrep\2026_Spring_final\COSE321_CSD_심화정리\06_MMU_TLB.md(★진짜
  개념 노트, 강의노트+STT+기출 10개년 대조)
legacy_status_note: draft-verified (antigravity가 Sv32/Sv39 PTE 비트필드 검증 + COSE321 기존 심화정리로 링크 정정, 2026-09-08)
---

# 가상메모리 · MMU · TLB (기초)

## 왜 가상메모리인가 — 세 가지 목표
1. **격리(Isolation)**: 프로세스마다 자기만의 주소공간을 봐서 서로의 메모리를 실수로/악의적으로 못 건드림
2. **투명성(Transparency)**: 각 프로세스는 자신이 메모리 전체(예: 4GB)를 독점하는 것처럼 느낌 — 실제 물리메모리보다 클 수도 있음
3. **효율(Efficiency)**: 하드웨어(MMU) 지원으로 이 추상화의 비용을 최소화

## 주소 변환 — 가상주소 → 물리주소
```
가상주소(VA) --[MMU: 페이지 테이블 조회]--> 물리주소(PA)
```
- 이 변환을 하는 하드웨어 유닛이 **MMU(Memory Management Unit)**
- 변환 규칙(페이지 테이블)은 OS가 만들고, MMU는 그걸 매 메모리 접근마다 하드웨어 속도로 적용

## 페이징(Paging)
가상/물리 주소공간을 고정 크기 **페이지**(보통 4KB) 단위로 쪼갠다.
```
가상주소 = [ Virtual Page Number (VPN) | Page Offset ]
물리주소 = [ Physical Frame Number (PFN) | Page Offset ]   ← Offset은 변환 없이 그대로 복사
```
페이지 테이블은 VPN → PFN 매핑을 저장. 각 엔트리(PTE)는 매핑 외에 **valid bit**(매핑 존재 여부),
**present bit**(물리메모리에 실제로 있는지, 없으면 page fault), **dirty bit**, **접근권한 bit**(읽기/쓰기/실행)를 포함.

## 다단계 페이지 테이블 (Multi-level)
32비트/64비트 주소공간을 단일 큰 테이블로 만들면 크기가 너무 커진다(대부분 미사용 영역까지 할당됨).
해법: 트리 구조(예: x86-64는 4단계) — 상위 레벨이 비어있으면 하위 테이블 자체를 안 만들어도 됨(sparse).
비용: 변환 1회에 메모리 접근 여러 번(레벨 수만큼) 필요 — 이게 TLB가 필요한 이유.

## TLB (Translation Lookaside Buffer)
페이지 테이블 조회 결과를 캐싱하는 **작은 전용 캐시**([[05-01_Cache_Memory_Hierarchy]]과 원리 동일, 대상만
VPN→PFN 매핑). TLB hit이면 페이지 테이블 워크(여러 메모리 접근) 없이 즉시 물리주소를 얻는다.
- TLB miss → 하드웨어(x86) 또는 소프트웨어(MIPS, RISC-V 일부)가 페이지 테이블 워크 수행
- 컨텍스트 스위치(다른 프로세스로 전환) 시 TLB의 매핑이 새 프로세스 것과 안 맞으므로 flush 또는
  ASID(Address Space ID) 태깅으로 프로세스별 구분

## 계산 예시 — 0xABCDEA70 한 주소를 끝까지 따라가기
[[05-01_Cache_Memory_Hierarchy]]의 주소 분해 예시와 같은 주소를 쓴다. 페이징도 캐시처럼 **주소를 비트 구간으로 자르고, 앞 구간으로 표를 찾고, 오프셋은 그대로 붙이는** 계산이다.

| | 캐시 | 페이징 |
|---|---|---|
| 주소를 나누는 방식 | Tag \| Index \| Offset | VPN \| Offset (VPN을 다시 단계별 인덱스로) |
| Offset 비트 수를 정하는 것 | 라인 크기 (64B → 6비트) | 페이지 크기 (4KB → 12비트) |
| Index가 고르는 것 | 캐시 세트 | 각 단계 페이지 테이블의 엔트리 |
| 맞는지 확인 | Tag 비교 | PTE의 V 비트 (TLB에서는 Tag 비교) |
| 결과 | 데이터 라인 | PPN — 오프셋을 붙이면 물리주소 |

### 1. 페이지 크기로 오프셋 자르기
- 4KB = 2¹² → 오프셋 12비트, VPN = 32 − 12 = 20비트.
- 16진수 한 자리가 4비트라 하위 3자리가 그대로 오프셋이다.
```
VA = 0xABCDEA70  →  VPN = 0xABCDE,  offset = 0xA70
```

### 2. TLB 먼저 — TLB도 캐시라서 계산이 같다
- 예로 64엔트리 4-way TLB를 두면 세트 = 64 / 4 = 16개 → TLB 인덱스 4비트.
- TLB 인덱스 = VPN 하위 4비트 = 0xE (14번 세트), TLB 태그 = VPN 나머지 16비트 = 0xABCD.
- hit → 저장된 PPN을 바로 쓴다. miss → 아래 페이지 테이블 워크.

### 3. 단일 단계 페이지 테이블이라면
- PTE 주소 = 페이지 테이블 베이스 + VPN × 4 (PTE 4바이트).
```
PTE 주소 = base + 0xABCDE × 4 = base + 0x2AF378
```
- 테이블 크기 = 2²⁰ 엔트리 × 4B = 4MB. 쓰지 않는 영역까지 프로세스마다 4MB를 잡아야 해서 다단계로 쪼갠다.

### 4. 2단계 페이지 테이블 — RISC-V Sv32 (10 · 10 · 12)
- VPN 20비트를 다시 10비트 두 개로 나눈다.
```
0xABCDEA70 = 1010101111  0011011110  101001110000
             VPN[1]      VPN[0]      offset
             0x2AF=687   0x0DE=222   0xA70
```
- **왜 10비트씩인가**: 테이블 하나 = 2¹⁰ 엔트리 × 4B = 4KB = 정확히 페이지 하나. 테이블도 페이지 단위로 할당된다.
- 워크 과정 (satp.PPN = 0x80000이라고 가정):
	1. 1단계 PTE 주소 = 0x80000 × 4096 + 687 × 4 = 0x80000000 + 0xABC = **0x80000ABC**. 읽은 PTE가 V=1, R=W=X=0이면 리프가 아니라 다음 테이블을 가리키는 포인터다. 여기서는 PPN = 0x80001.
	2. 2단계 PTE 주소 = 0x80001 × 4096 + 222 × 4 = 0x80001000 + 0x378 = **0x80001378**. 읽은 PTE가 V=1, R=1, W=1이면 리프다. 여기서는 PPN = 0x12345.
	3. 물리주소 = 0x12345 × 4096 + 0xA70 = **0x12345A70**.
- TLB miss 한 번의 비용: PTE 읽기 2번 + 데이터 읽기 1번 = 메모리 접근 3번. x86-64처럼 4단계면 5번이다.

<figure>
<svg viewBox="0 0 800 330" role="img" aria-label="가상주소 0xABCDEA70을 Sv32 2단계 페이지 테이블로 물리주소 0x12345A70까지 변환하는 과정">
<defs><marker id="vm1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="40" y="16" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">가상주소 0xABCDEA70 (Sv32, 4KB 페이지)</text>
<g font-size="9" text-anchor="middle" fill="var(--sub)"><text x="152" y="31">31 … 22</text><text x="377" y="31">21 … 12</text><text x="625" y="31">11 … 0</text></g>
<rect x="40" y="36" width="225" height="40" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="265" y="36" width="225" height="40" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="490" y="36" width="270" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<g text-anchor="middle" fill="var(--fg)">
  <text x="152" y="53" font-size="11" font-weight="700">VPN[1] · 10비트</text><text x="152" y="69" font-size="10" fill="var(--sub)">0x2AF = 687</text>
  <text x="377" y="53" font-size="11" font-weight="700">VPN[0] · 10비트</text><text x="377" y="69" font-size="10" fill="var(--sub)">0x0DE = 222</text>
  <text x="625" y="53" font-size="11" font-weight="700">offset · 12비트</text><text x="625" y="69" font-size="10" fill="var(--sub)">0xA70</text>
</g>
<rect x="28" y="196" width="80" height="40" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="68" y="212" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">satp</text>
<text x="68" y="227" text-anchor="middle" font-size="9" fill="var(--sub)">PPN 0x80000</text>
<path d="M108 216 H120" fill="none" stroke="var(--sub)" marker-end="url(#vm1)"/>
<rect x="124" y="100" width="160" height="156" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="204" y="117" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">1단계 테이블</text>
<text x="204" y="131" text-anchor="middle" font-size="9" fill="var(--sub)">1024 × 4B = 4KB</text>
<text x="204" y="168" text-anchor="middle" font-size="12" fill="var(--sub)">⋮</text>
<rect x="132" y="196" width="144" height="40" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="204" y="212" text-anchor="middle" font-size="9.5" fill="var(--fg)">[687] @ 0x80000ABC</text>
<text x="204" y="227" text-anchor="middle" font-size="9" fill="var(--sub)">PPN 0x80001 · 포인터</text>
<rect x="380" y="100" width="160" height="156" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<text x="460" y="117" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">2단계 테이블</text>
<text x="460" y="131" text-anchor="middle" font-size="9" fill="var(--sub)">1024 × 4B = 4KB</text>
<text x="460" y="168" text-anchor="middle" font-size="12" fill="var(--sub)">⋮</text>
<rect x="388" y="196" width="144" height="40" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="460" y="212" text-anchor="middle" font-size="9.5" fill="var(--fg)">[222] @ 0x80001378</text>
<text x="460" y="227" text-anchor="middle" font-size="9" fill="var(--sub)">PPN 0x12345 · 리프 (R W)</text>
<path d="M152 76 V96" fill="none" stroke="var(--sub)" marker-end="url(#vm1)"/>
<text x="160" y="92" font-size="9" fill="var(--sub)">687번 엔트리</text>
<path d="M390 76 V96" fill="none" stroke="var(--sub)" marker-end="url(#vm1)"/>
<text x="398" y="92" font-size="9" fill="var(--sub)">222번 엔트리</text>
<path d="M276 216 H376" fill="none" stroke="var(--sub)" marker-end="url(#vm1)"/>
<text x="330" y="208" text-anchor="middle" font-size="9" fill="var(--sub)">다음 테이블</text>
<path d="M532 216 H600 V272" fill="none" stroke="var(--sub)" marker-end="url(#vm1)"/>
<path d="M700 76 V272" fill="none" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#vm1)"/>
<text x="708" y="166" font-size="9" fill="var(--sub)">변환 없이</text>
<text x="708" y="180" font-size="9" fill="var(--sub)">그대로</text>
<text x="40" y="301" font-size="11" font-weight="700" fill="var(--fg)">물리주소 = 0x12345A70</text>
<rect x="300" y="276" width="340" height="40" rx="4" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<rect x="640" y="276" width="120" height="40" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="470" y="301" text-anchor="middle" font-size="11" fill="var(--fg)">PPN 0x12345</text>
<text x="700" y="301" text-anchor="middle" font-size="11" fill="var(--fg)">0xA70</text>
</svg>
<figcaption class="figcap">그림 — VPN[1]로 1단계 테이블의 687번 엔트리를, 거기 적힌 PPN과 VPN[0]으로 2단계 테이블의 222번 엔트리를 찾고, 마지막 PPN 뒤에 오프셋을 그대로 붙인다</figcaption>
</figure>

### 5. ARMv7 짧은 디스크립터 — Cortex-A9 (12 · 8 · 12)
- 같은 주소를 ARMv7 4KB small page 기준으로 자르면 16진수 자리 경계와 맞아서 손계산이 쉽다.
```
0xABCDEA70  →  VA[31:20] = 0xABC (2748)   1단계 인덱스: 4096엔트리 × 4B = 16KB 테이블
               VA[19:12] = 0xDE  (222)    2단계 인덱스: 256엔트리 × 4B = 1KB 테이블
               VA[11:0]  = 0xA70          오프셋
```
- 1단계 디스크립터 주소 = TTBR0가 가리키는 테이블 베이스 + 0xABC × 4 = 베이스 + **0x2AF0**.
- 2단계 디스크립터 주소 = 1단계 디스크립터에 적힌 2단계 테이블 베이스 + 0xDE × 4 = 베이스 + **0x378**.
- 1단계 디스크립터가 1MB **section**이면 2단계 없이 끝난다: 물리주소 = section 베이스(상위 12비트) + VA[19:0] = section 베이스 + **0xDEA70**.

### 6. 캐시와 만나는 지점 — VIPT
- L1 캐시는 TLB 결과를 기다리지 않으려고 세트 인덱스를 가상주소에서 뽑는다(virtually indexed). 인덱스 + 라인 오프셋 비트가 페이지 오프셋 12비트 안에 있으면 그 비트는 변환해도 바뀌지 않으니 안전하다.
- 태그 비교는 TLB가 준 물리 PPN으로 한다(physically tagged). 그래서 TLB 조회와 캐시 세트 읽기가 동시에 진행된다.
- 예: 32KB 8-way 64B 라인 → 세트 = 32KB / (8 × 64B) = 64개 → 인덱스 6비트 + 오프셋 6비트 = 12비트 = 페이지 오프셋.
```
0xA70 = 1010 0111 0000  →  캐시 인덱스 = VA[11:6] = 101001 = 0x29 (41번 세트)
                            라인 오프셋 = VA[5:0]  = 110000 = 0x30 (48번째 바이트)
```
- 같은 32KB를 4-way로 만들면 세트 128개 → 인덱스 7 + 오프셋 6 = 13비트 > 12. 인덱스 한 비트가 변환 대상이 되어 같은 물리 라인이 두 세트에 들어갈 수 있다(앨리어싱). L1 용량을 키울 때 way 수를 같이 늘리는 이유다.

## Page Fault — 하드웨어가 OS를 부르는 순간
PTE의 present bit이 0이면(그 페이지가 지금 물리메모리에 없음) MMU가 **page fault 예외**를 발생시켜
OS 커널로 제어를 넘긴다([[06-01_Interrupts_Exceptions]] 메커니즘 그대로). OS는:
1. 그 가상주소가 유효한 요청인지 확인(아니면 segfault로 프로세스 종료)
2. 디스크에서 해당 페이지를 물리메모리로 로드 (필요하면 다른 페이지를 먼저 축출 — **페이지 교체 알고리즘**)
3. 페이지 테이블 갱신 후 원래 명령어 재실행

## 페이지 교체 알고리즘 (OS 정책)
| 알고리즘 | 내보내는 페이지 | 필요한 하드웨어 정보 | 특징 |
|---|---|---|---|
| OPT (Belady) | 앞으로 가장 늦게 다시 쓸 페이지 | 미래 참조 — 실제로는 불가능 | 다른 알고리즘을 재는 하한 |
| FIFO | 가장 먼저 들어온 페이지 | 없음 | 프레임을 늘려도 폴트가 늘 수 있다(Belady's anomaly) |
| LRU | 가장 오래 안 쓴 페이지 | 접근마다 시각 기록 | 정확히 구현하면 너무 비싸다 |
| Clock (Second-chance) | 참조 비트가 0인 페이지. 1이면 0으로 지우고 다음으로 | PTE의 참조(A) 비트 | LRU 근사, 원형 큐 하나 |
| Enhanced clock (NRU) | (참조, 수정) 비트가 (0,0)인 것부터 | 참조 비트 + dirty 비트 | 깨끗한 페이지를 먼저 버려 디스크 쓰기를 줄인다 |
| Aging (LFU 근사) | 주기마다 참조 비트를 시프트해 쌓은 값이 가장 작은 페이지 | 참조 비트 | 최근성과 빈도를 같이 본다 |
| Working set / WSClock | 최근 τ 시간 안에 쓰지 않은 페이지 | 참조 비트 + 마지막 사용 시각 | 프로세스마다 실제로 필요한 페이지 수를 추적 |

### 계산 예시 — 같은 참조열, 프레임 3개
참조열 `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1`(20번 참조)에서 페이지 폴트 수:

| 알고리즘 | 폴트 | 비고 |
|---|---|---|
| OPT | 9 | 하한 |
| LRU | 12 | |
| Clock | 14 | 새로 들어온 페이지의 참조 비트를 1로 두는 방식 |
| FIFO | 15 | |

- 처음 세 번(7, 0, 1)은 어느 알고리즘이든 빈 프레임을 채우는 강제 폴트다.
- 네 번째 참조 2에서 처음 고른다: FIFO는 가장 먼저 들어온 7, LRU도 가장 오래 안 쓴 7, OPT는 앞으로 가장 늦게 쓰는 7을 내보낸다. 갈림은 그 뒤 `3`에서 시작한다 — FIFO는 0을, LRU는 1을 내보낸다(0은 바로 전에 썼으므로).
- **Belady's anomaly**: 참조열 `1 2 3 4 1 2 5 1 2 3 4 5`에서 FIFO는 프레임 3개일 때 9번, 4개일 때 10번 폴트가 난다. LRU·OPT는 프레임을 늘리면 폴트가 줄기만 한다(스택 알고리즘).

### 실제 OS는 거의 비슷한가 — Clock 계열로 수렴한다
- 하드웨어(MMU)가 OS에 주는 정보는 PTE의 **참조(A) 비트와 dirty(D) 비트**뿐이다. 접근 시각은 없다. 그래서 실제 OS는 모두 "참조 비트로 LRU를 근사"하는 Clock 계열을 쓴다.
- 차이는 세부 운영에 있다:
	- **Linux**: active/inactive 두 리스트로 나누고, 파일 페이지와 익명 페이지(힙·스택)를 따로 관리한다. 6.1부터 세대를 여러 개로 나누는 MGLRU(Multi-Gen LRU)가 들어왔다.
	- **Windows**: 프로세스마다 working set을 두고, 참조 비트로 나이를 매겨 오래된 페이지부터 잘라낸다(trimming).
- 정리하면 시험에 나오는 알고리즘은 많아도, 실제 구현의 차이는 "리스트를 몇 개 두는가, 어떤 페이지를 먼저 버리는가, 언제 미리 비워두는가"다.

### 교체 말고 다른 정책 축
- **가져오기(fetch)**: 폴트가 난 페이지만 가져오는 demand paging이 기본이다. 파일을 순서대로 읽으면 다음 페이지들을 미리 읽는 readahead(prepaging)를 같이 쓴다.
- **할당(allocation)**: 프로세스마다 프레임 수를 고정할지 바꿀지, 교체 후보를 자기 프레임에서만 고를지(local) 전체에서 고를지(global).
- **정리(cleaning)**: dirty 페이지를 교체 순간에 쓰면 폴트가 디스크 쓰기까지 기다린다. 그래서 백그라운드에서 미리 써두어 깨끗한 페이지를 확보한다(Linux의 writeback·kswapd).
- **스래싱 대응**: 프레임이 working set보다 적으면 폴트 처리에 시간을 다 쓴다. working set 크기나 페이지 폴트 빈도(PFF)를 보고 프로세스 수를 줄이거나 프레임을 더 준다.

이 알고리즘들은 [[05-01_Cache_Memory_Hierarchy]]의 캐시 교체 정책과 **동일한 문제의 다른 예산 구간**이다 — 캐시는
나노초 단위라 하드웨어가 단순한 근사(pseudo-LRU)만 쓰고, 페이지 교체는 디스크 접근(밀리초) 대비 계산비용이
무시할 만해서 OS가 더 정교한 알고리즘을 쓸 여유가 있다.

## 더 깊이 — 이 위에 쌓이는 심화 노트
여기서 다룬 VA→PA 변환은 "한 서버 안"이 전제다. 실제 논문은 이 경계를 넘는다:
- [[09-03_CXL]] — 가상메모리의 "물리메모리처럼 보이게" 추상화를 **랙 단위로 확장**(메모리 풀링·분리형 아키텍처). 페이지 테이블이 가리키는 물리주소가 로컬 DIMM이 아니라 CXL 스위치 너머일 수 있다는 게 이 노트 모델과의 결정적 차이.
- [[05-07_PIM_NDP]] — 주소 변환(MMU)이 있다는 것 자체가 "데이터 위치가 연산기와 분리돼 있다"는 전제인데, PIM은 그 전제를 깨고 데이터 위치에서 바로 연산한다 — MMU/TLB가 왜 필요 없어지는지가 이 노트를 뒤집어 읽는 포인트.
- [[12-01_Hardware_Security]] — TLB는 사이드채널 공격 표면이기도 하다(Meltdown/Spectre류가 투기적 실행+주소변환 타이밍을 악용). 이 노트는 "TLB가 성능을 어떻게 올리는가"만 다뤘지 "그 캐싱 자체가 정보를 흘린다"는 건 안 다룸.

## 여기서 겹치는 과목 (겹침 지점 1/4)
- COSE222(컴퓨터구조) — MMU·TLB 하드웨어 설계, 다단계 페이지 테이블 구조
- DCSS301(운영체제) — 페이지 교체 알고리즘, page fault 핸들링, 메모리 관리 정책 (OSTEP의 Virtualization 파트가 이 관점)
- COSE321(컴퓨터시스템설계) — ARM MMU 강의(Lec11)가 MMU가 address translation 외에
  접근권한/보안(Secure·Non-secure)·cacheability까지 3가지를 담당한다는 것과 ARM 페이지 테이블 실제
  포맷을 다룬다.

## 검증 완료 — RISC-V Sv32 / Sv39 PTE 비트필드
(출처: *The RISC-V Instruction Set Manual, Volume II: Privileged Architecture* v20211203 Ratified, Ch.4.3~4.4 —
antigravity 조사, 2026-09-08)
- **Sv32(32비트 PTE, 34비트 물리주소 지원)**: `PPN[1](12비트) | PPN[0](10비트) | RSW(2) | D | A | G | U | X | W | R | V`
- **Sv39(64비트 PTE, 56비트 물리주소 지원)**: `Reserved(10) | PPN[2](26) | PPN[1](9) | PPN[0](9) | RSW(2) | D | A | G | U | X | W | R | V`
- 판정 규칙: `R=0, W=0, X=0`이면 이 엔트리는 리프가 아니라 **다음 레벨 페이지 테이블을 가리키는 포인터**. `R=1` 또는 `X=1`이면 그 자체가 **말단(leaf) 페이지**.

## TODO(남은 것)
- ARM MMU(Lec11)와 이 노트의 일반 모델이 정확히 어디서 갈리는지(짧은/긴 디스크립터 포맷) — COSE321 노트와 교차 검증, 아직 착수 안 함
