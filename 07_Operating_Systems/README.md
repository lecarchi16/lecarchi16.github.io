# 07. Operating Systems — 공부방

<!-- 클러스터 허브 [[Roadmap_OS_SysProg_Claude]]. 강의 보며 `notes/`에 자기 말 정리, `exercises/`에 풀이. 시뮬레이터·xv6 코드는 직접 돌려볼 때까지. -->

## 개요

하드웨어를 추상화해 프로그램에 나눠주는 자원 관리자다. 가상화(프로세스·메모리)·병행성(스레드·락)·영속성(파일시스템)의 세 기둥으로 나뉜다.

- **위치**: 컴퓨터 아키텍처 바로 위, 컴파일러와 같은 높이의 시스템 소프트웨어다. 컴파일러가 프로그램을 기계어로 번역한다면, OS는 번역된 프로그램을 실행하고 CPU·메모리·장치를 나눠준다.
- **아래 층과 맞닿는 곳**: ISA의 특권 부분 — 특권 모드, 인터럽트·예외, 페이지 테이블과 TLB. 컴퓨터 아키텍처의 "OS 접점" 묶음과 가상메모리 노트가 그 경계를 다룬다.
- **컴파일러와 맞닿는 곳**: 시스템 콜과 ABI. 컴파일러가 만든 실행 파일이 OS 위에서 돈다.
- 선수 과목: 컴퓨터구조

## 단원 구조

| 번호 | 구분 | 단원 | 중심 대상 |
|---|---|---|---|
| 01 | 구조 | System Overview | OS의 역할·부팅·시스템 콜 |
| 02 | 구조 | Process | 프로세스 상태·문맥 교환·생성과 종료 |
| 03 | 구조 | Thread | 스레드 모델·사용자/커널 스레드 |
| 04 | 구조 | Kernel Structure | 모놀리식·마이크로커널·모드 전환 |
| 05 | 기능 | CPU Scheduling | FCFS·SJF·RR·MLFQ·비례 배분 |
| 06 | 기능 | IPC와 Synchronization | 락·세마포어·조건 변수·메시지 전달 |
| 07 | 기능 | Deadlock | 발생 조건·예방·회피·탐지 |
| 08 | 기능 | Memory Management | 연속 할당·세그먼테이션·페이징 |
| 09 | 기능 | Virtual Memory | 요구 페이징·페이지 교체·스래싱 |
| 10 | 기능 | Storage and I/O | 디스크 스케줄링·RAID·I/O 하위 시스템 |
| 11 | 기능 | File System | 파일·디렉터리·블록 할당·저널링 |
| 12 | 기능 | Protection and Security | 접근 제어·권한 분리 |
| 13 | 응용과 사례 | Virtualization | 하이퍼바이저·컨테이너 |
| 14 | 응용과 사례 | Networks and Distributed Systems | 네트워크 스택·분산 파일시스템 |
| 15 | 응용과 사례 | Case Studies | Linux·xv6 |

OSTEP의 세 기둥과는 가상화 = 2·4·5·8·9, 병행성 = 3·6·7, 영속성 = 10·11단원으로 대응한다(보안 12, 분산 14는 OSTEP도 별도 부).

<!-- 관리 규칙: CS Atlas 운영체제 분야의 단원 목록이다. 공룡책 10판의 부 구성과 OSTEP을 모두 덮고, DCSS301(Ch01–08)이 채우는 1–8단원을 포함한다. 단원 1개가 `notes/` 노트 1개다(notes/NN_Name.md). 번호는 추가만 하고 이미 쓴 번호는 바꾸지 않는다. 수업을 정리한 단원은 KU 정리본(과목 `_단원구성.md`)에 있으니 노트에서 링크로 잇고 복사하지 않으며, 수업 밖 내용은 노트에 직접 쓴다. OSTEP 장은 로컬 목차, 공룡책(10판) 장은 저자 사이트 목차(os-book.com)로 확인했다. 분야지도 N = OS_분야지도와_숙련로드맵.md의 Linux 커널 소스 대응표 N번(2·3·2·1·9 / 2 / 3 / 3 / 4 / 4 / 6 / 5 / — / 8 / 7 / 10). 깊이는 CS_Core/Systems/Distributed_Systems, 손구현은 CS_Core/Systems/System_Programming과 xv6 랩. -->

### 단원별 수업·교재 대응

1. **System Overview** — DCSS301 1단원 · OSTEP 2 · 공룡책 1–2장
2. **Process** — DCSS301 2단원 · OSTEP 4, 5 · 공룡책 3장
3. **Thread** — DCSS301 3단원 · OSTEP 26, 27 · 공룡책 4장
4. **Kernel Structure** — DCSS301 4단원 · OSTEP 6 · 공룡책 1–2장
5. **CPU Scheduling** — DCSS301 5단원 · OSTEP 7–10 · 공룡책 5장
6. **IPC와 Synchronization** — DCSS301 6단원 · OSTEP 28–31, 33 · 공룡책 3장(IPC), 6–7장
7. **Deadlock** — DCSS301 7단원 · OSTEP 32 · 공룡책 8장
8. **Memory Management** — DCSS301 8단원 · OSTEP 13–20 · 공룡책 9장
9. **Virtual Memory** — 수업 밖 · OSTEP 21–23 · 공룡책 10장
10. **Storage and I/O** — 수업 밖 · OSTEP 36–38, 44 · 공룡책 11–12장
11. **File System** — 수업 밖 · OSTEP 39–43, 45 · 공룡책 13–15장
12. **Protection and Security** — 수업 밖 · OSTEP 53–57 · 공룡책 16–17장
13. **Virtualization** — 수업 밖 · OSTEP 부록 VMM · 공룡책 18장
14. **Networks and Distributed Systems** — 수업 밖 · OSTEP 47–51 · 공룡책 19장
15. **Case Studies** — 수업 밖 · OSTEP 부록 xv6 실습 · 공룡책 20–21장

## 교재
- **Remzi H. Arpaci-Dusseau · Andrea C. Arpaci-Dusseau, _Operating Systems: Three Easy Pieces_ (2018)** — 가상화·병행성·영속성 세 기둥으로 짠 OS 표준 틀. [무료/온라인 (OSTEP)]
- **Abraham Silberschatz · Peter B. Galvin · Greg Gagne, _Operating System Concepts_ (10th ed, 2018)** — 개념 전 범위를 두루 덮는 표준 교과서, 백과사전식 참조용.
- **Andrew S. Tanenbaum · Herbert Bos, _Modern Operating Systems_ (4th ed, 2014)** — 설계 관점에서 실제 OS 구조를 설명하는 정전.

## KU 과목

- **COSE341 운영체제** — 영강, 양경식.
- **DCSS301 운영체제** — 2026-2 수강, 1–8단원.
