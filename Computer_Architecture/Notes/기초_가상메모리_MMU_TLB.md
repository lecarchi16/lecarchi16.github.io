---
id: 기초_가상메모리_MMU_TLB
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

> "기초" 그룹 6편 중 4편. AI 초안, 사람 검증 전. 겹치는 개념 4개 중 하나 — 세 자료가 정확히 같은 메커니즘을
> 다른 층위(하드웨어 구현 COSE321 / 일반 정책 DCSS301+OSTEP / 설계 원리 COSE222)에서 본다.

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
페이지 테이블 조회 결과를 캐싱하는 **작은 전용 캐시**([[기초_캐시_메모리계층]]과 원리 동일, 대상만
VPN→PFN 매핑). TLB hit이면 페이지 테이블 워크(여러 메모리 접근) 없이 즉시 물리주소를 얻는다.
- TLB miss → 하드웨어(x86) 또는 소프트웨어(MIPS, RISC-V 일부)가 페이지 테이블 워크 수행
- 컨텍스트 스위치(다른 프로세스로 전환) 시 TLB의 매핑이 새 프로세스 것과 안 맞으므로 flush 또는
  ASID(Address Space ID) 태깅으로 프로세스별 구분

## Page Fault — 하드웨어가 OS를 부르는 순간
PTE의 present bit이 0이면(그 페이지가 지금 물리메모리에 없음) MMU가 **page fault 예외**를 발생시켜
OS 커널로 제어를 넘긴다([[기초_인터럽트_예외]] 메커니즘 그대로). OS는:
1. 그 가상주소가 유효한 요청인지 확인(아니면 segfault로 프로세스 종료)
2. 디스크에서 해당 페이지를 물리메모리로 로드 (필요하면 다른 페이지를 먼저 축출 — **페이지 교체 알고리즘**)
3. 페이지 테이블 갱신 후 원래 명령어 재실행

## 페이지 교체 알고리즘 (OS 정책)
- **FIFO**: 가장 먼저 들어온 페이지부터 축출 — 구현 쉬움, 성능 나쁨(Belady's anomaly 가능)
- **LRU**: 가장 오래 안 쓰인 것 — 시간적 지역성 활용, 정확한 구현은 비쌈
- **Clock(Second-chance)**: LRU 근사, reference bit 하나로 원형 큐 순회 — 실제 OS가 많이 씀

이 알고리즘들은 [[기초_캐시_메모리계층]]의 캐시 교체 정책과 **동일한 문제의 다른 예산 구간**이다 — 캐시는
나노초 단위라 하드웨어가 단순한 근사(pseudo-LRU)만 쓰고, 페이지 교체는 디스크 접근(밀리초) 대비 계산비용이
무시할 만해서 OS가 더 정교한 알고리즘을 쓸 여유가 있다.

## 더 깊이 — 이 위에 쌓이는 심화 노트
여기서 다룬 VA→PA 변환은 "한 서버 안"이 전제다. 실제 논문은 이 경계를 넘는다:
- [[05_CXL]] — 가상메모리의 "물리메모리처럼 보이게" 추상화를 **랙 단위로 확장**(메모리 풀링·분리형 아키텍처). 페이지 테이블이 가리키는 물리주소가 로컬 DIMM이 아니라 CXL 스위치 너머일 수 있다는 게 이 노트 모델과의 결정적 차이.
- [[04_PIM]] — 주소 변환(MMU)이 있다는 것 자체가 "데이터 위치가 연산기와 분리돼 있다"는 전제인데, PIM은 그 전제를 깨고 데이터 위치에서 바로 연산한다 — MMU/TLB가 왜 필요 없어지는지가 이 노트를 뒤집어 읽는 포인트.
- [[09_하드웨어_보안]] — TLB는 사이드채널 공격 표면이기도 하다(Meltdown/Spectre류가 투기적 실행+주소변환 타이밍을 악용). 이 노트는 "TLB가 성능을 어떻게 올리는가"만 다뤘지 "그 캐싱 자체가 정보를 흘린다"는 건 안 다룸.

## 여기서 겹치는 과목 (겹침 지점 1/4)
- COSE222(컴퓨터구조) — MMU·TLB 하드웨어 설계, 다단계 페이지 테이블 구조
- DCSS301(운영체제) — 페이지 교체 알고리즘, page fault 핸들링, 메모리 관리 정책 (OSTEP의 Virtualization 파트가 이 관점)
- COSE321(컴퓨터시스템설계, 기수강) — 원본 슬라이드는 `01_Lectures\Lec11_ARM_MMU.md`, 그러나
  **실제로 참고할 건 `05_ExamPrep\2026_Spring_final\COSE321_CSD_심화정리\06_MMU_TLB.md`** — MMU가
  address translation 외에 접근권한/보안(Secure·Non-secure)·cacheability까지 3가지를 담당한다는
  것부터 ARM 페이지 테이블 실제 포맷까지, 기출 10개년(2014~2025) 대조까지 이미 돼 있다.

## 검증 완료 — RISC-V Sv32 / Sv39 PTE 비트필드
(출처: *The RISC-V Instruction Set Manual, Volume II: Privileged Architecture* v20211203 Ratified, Ch.4.3~4.4 —
antigravity 조사, 2026-09-08)
- **Sv32(32비트 PTE, 34비트 물리주소 지원)**: `PPN[1](12비트) | PPN[0](10비트) | RSW(2) | D | A | G | U | X | W | R | V`
- **Sv39(64비트 PTE, 56비트 물리주소 지원)**: `Reserved(10) | PPN[2](26) | PPN[1](9) | PPN[0](9) | RSW(2) | D | A | G | U | X | W | R | V`
- 판정 규칙: `R=0, W=0, X=0`이면 이 엔트리는 리프가 아니라 **다음 레벨 페이지 테이블을 가리키는 포인터**. `R=1` 또는 `X=1`이면 그 자체가 **말단(leaf) 페이지**.

## TODO(남은 것)
- ARM MMU(Lec11)와 이 노트의 일반 모델이 정확히 어디서 갈리는지(짧은/긴 디스크립터 포맷) — COSE321 노트와 교차 검증, 아직 착수 안 함
