---
id: 04_DRAM_교란_보안
title: DRAM 교란·보안 — RowHammer 계열
type: concept
domain: [memory]
status: draft
---

# DRAM 교란·보안 — RowHammer 계열
> 인접 행을 반복 접근하면 물리적으로 비트가 뒤집히는 DRAM의 근본 결함(RowHammer, 2014)에서 출발해, 방어책이 나올 때마다 새 우회 공격이 나오는 창-방패 싸움이 10년 넘게 이어지는 축. PIM 시대엔 "연산 자체가 오염되는" 새 국면으로 번지고 있다.

## 무엇인가
- **RowHammer 원죄** — DRAM 셀이 조밀해질수록 인접 행을 빠르게 반복 접근(hammering)하면 전하가 새어나가 옆 행 비트가 물리적으로 뒤집힌다. 소프트웨어 버그가 아니라 하드웨어 자체의 결함이라 패치로 못 없앤다.
- **ColumnDisturb** — RowHammer의 열(column) 버전. 같은 열을 반복 접근해도 유사한 교란이 발생한다는 최근 발견 — 행 방어만으로는 부족하다는 뜻.
- **방어의 비용** — 표적 행 새로고침(TRR)·리프레시 상향 등 완화책은 전부 성능·전력을 깎아먹는다. 방어를 세게 걸수록 정상 워크로드도 느려지는 트레이드오프가 이 분야의 상수.
- **PIM으로 번진 문제** — Processing-using-Memory(PuM)는 연산 자체가 DRAM 물리 동작(전하 공유 등)을 이용하므로, 교란이 "데이터 오류"가 아니라 "연산 결과 오염"으로 나타나는 새 공격면을 연다.

## 현재 전선 (2026)
같은 주(2026-06-22)에 SAFARI/Mutlu 그룹이 딥다이브 4편을 한 번에 냈을 만큼 활발한 축.

- **ColumnKeeper** (Kakolyris 외, SAFARI, 2026) — ColumnDisturb 취약점에 대한 효율적 완화책. 열 방향 교란 방어의 첫 세대.
- **CODA** (Qureshi, 조지아텍, 2026) — ColumnDisturb를 "거의 공짜로" 완화 — 기존 방어보다 오버헤드를 크게 낮춘 접근.
- **DejaVu** (Luo 외, SAFARI, 2026) — "DRAM 행에 두 번, 신중하게 써야 하는 이유" — 새로운 쓰기 패턴 기반 교란 경로를 보고.
- **동적 로우해머 임계값 관리** (Alajmi·Yang, 2026) — 온도에 따라 실제 해머링 임계값이 달라진다는 관측 기반, 온도 인식 방어로 오버헤드를 줄임.
- **PuDGhost** (Tokuda 외, SAFARI·Takamaeda, 2026) — Processing-using-DRAM 연산이 실칩에서 어떻게 결과 오염을 일으키는지 실측 — "PIM 연산 자체가 공격면"이라는 걸 실물로 증명한 논문.
- **메모리중심컴퓨팅의 보안 함의** (Yuksel 외, SAFARI, 2026) — Processing-in-DRAM 전반의 보안 이득과 새 위협을 정리한 서베이. PuM/PnM이 왜 전통 DRAM과 다른 위협 모델을 갖는지 총정리.

## 왜 중요한가 — 아키텍처 관점
- **완화책 = 설계 예산.** TRR·리프레시 정책은 컨트롤러 실리콘과 전력 예산을 먹는다. 셀 밀도가 오를수록(HBM4·HBF처럼 적층이 깊어질수록) 이 예산은 계속 커진다 — 메모리 세대 전환마다 따라오는 숨은 비용.
- **PIM 채택의 진짜 장벽 중 하나.** PIM이 데이터센터에 들어가려면 "연산 결과를 믿을 수 있는가"가 검증돼야 한다. PuDGhost류 연구는 PIM 상용화 논의에서 성능만큼 다뤄야 할 축.
- **한 그룹(SAFARI/Mutlu)이 계보를 주도.** RowHammer 원 논문(2014)부터 최근 파생까지 동일 계보가 이어져, 이 축을 따라가면 문제의식의 변화(단일 행 → 열 → PIM 연산 오염)가 그대로 보인다.

## 계보·논문 연결
- `04_HBM.md` — HBM3의 온다이 ECC 강화가 왜 들어갔는지의 배경이 이 축(RowHammer survey/retrospective 참고문헌).
- `04_PIM.md` — PuM(센스앰프 연산기 전용) 방식이 이 노트의 위협모델과 직결. PIM 상용화 절에서 상호 참조.
- 도메인 큐 `_Papers/domains/04_Memory.md`: RowHammer(2014, 최초 보고), BlockHammer(2021), CODA, RowhammerThreshold, ColumnKeeper, DejaVu, PuDGhost.
- 도메인 큐 `_Papers/domains/07_Security.md`: MemoryCentricSecurity(PIM 보안 서베이).

## 1차 자료
- RowHammer 최초 보고(Kim 외, 2014) — 도메인 큐 `2014_Kim_Flipping_bits_in_memory_without_accessing_them_An_experimental_study_of_DRAM.pdf`.
- Mutlu 그룹 서베이 2종(`04_HBM.md` §1차 자료에 이미 수집) — `Mutlu_RowHammer-survey.pdf`, `Mutlu_RowHammer-retrospective.pdf`.
