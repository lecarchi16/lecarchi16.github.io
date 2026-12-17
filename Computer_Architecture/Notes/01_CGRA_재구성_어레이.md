---
id: 01_CGRA_재구성_어레이
title: CGRA — Coarse-Grained Reconfigurable Array
type: concept
domain: [processor]
status: draft
related: [01_DSA_도메인특화아키텍처, 03_AI_가속기, 10_FPGA_재구성컴퓨팅]
---

# CGRA — Coarse-Grained Reconfigurable Array
> 워드 단위 연산 소자(PE)를 격자로 깔고 배선·연산을 설정으로 바꿔 쓰는 공간 데이터플로 가속기. FPGA보다 거칠고 ASIC보다 유연한 중간 지점.
> 🤖 자동 초안 (2026-10-19) — 다음 사람 검토 시 다듬을 것

## 무엇인가
- **구조** — PE(ALU·레지스터) 격자와 이웃 간 배선으로 이루어지고, 설정(configuration)이 각 PE의 연산과 라우팅을 정한다. 커널의 데이터플로 그래프를 격자 위에 공간적으로 배치해 실행한다.
- **FPGA와 차이** — FPGA는 비트 단위 LUT, CGRA는 워드 단위 PE라서 설정 비용과 면적이 작은 대신 표현할 수 있는 연산이 제한된다.
- **핵심 난제** — 커널을 격자에 배치·시간 다중화하는 매퍼(컴파일러)의 품질이 성능을 결정한다.

## 계보·논문 연결
- Plasticine(2017) — 병렬 패턴용 CGRA, SambaNova RDU의 뿌리 → [[10_FPGA_재구성컴퓨팅]] 도메인 큐
- CGRA 트레이드오프 평가(Belda, 2026, EPFL) → [[10_FPGA_재구성컴퓨팅]] 도메인 큐
- 2026-10-05 주차: STELLA(16nm 칩)·CONFERM(재귀 인지 매퍼) — 칩과 컴파일러 쌍
- 2026-10-19 주차: TALU — RISC-V execute 단계를 ALU 타일 격자로 바꾼 공간 패브릭 계열(엄밀히는 CGRA 변형, 도메인 큐 01_CPU)
- 관련 노트: [[01_DSA_도메인특화아키텍처]] · [[03_AI_가속기]] · [[10_FPGA_재구성컴퓨팅]]
