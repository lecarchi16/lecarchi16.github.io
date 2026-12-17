---
id: 05_광학_Photonic_인터커넥트
title: 광학/Photonic 인터커넥트
type: concept
domain: [interconnect]
status: draft
---

# 광학/Photonic 인터커넥트

> 🤖 자동 초안 (2026-08-31) — 다음 사람 검토 시 다듬을 것

> 전기 배선의 대역폭·거리·전력 한계를 광 신호로 우회하는 인터커넥트. MoE 전문가병렬 통신량 폭증과 웨이퍼스케일 통합이 맞물리며 이번 여름 4주 연속 다이제스트에 등장 — 아직 전용 노트가 없던 신흥 축.

## 무엇인가
- **문제** — AI 클러스터의 all-to-all 통신량이 GPU 세대마다 폭증하는데, 전기 배선은 대역폭·거리·전력에서 물리적 한계에 부딪힌다.
- **광학의 답** — DWDM(dense wavelength-division multiplexing) 등으로 파장을 여러 채널로 나눠 하나의 광 링크에 여러 신호를 동시에 실어, 전기 배선 대비 훨씬 높은 대역폭·거리 효율을 얻는다.
- **새로 드러난 대가** — 마이크로링공진기(MRR) 기반 광 링크는 열광(thermo-optic) 튜닝에 의존하는데, 워크로드가 유발하는 열 변동을 튜닝 루프가 못 따라가면 통신 구간마다 튜닝 스톨이 반복된다(2026-08-31 다이제스트, Thermal Tuning Overhead 논문에서 처음 정량화).

## 관련 딥다이브 논문 (도메인 큐: `_Papers/domains/05_Interconnect.md`)
- Intel OCI 광 I/O 칩렛 (HC'24)
- Celestial AI 포토닉 패브릭 (HC'25)
- **Thermal Tuning Overhead in Wafer-Scale Optical Interconnects for LLM MoE Training** (2026-08-31 주) — 웨이퍼스케일 DWDM 광인터커넥트의 열광 튜닝 스톨을 크로스레이어(워크로드+패킷+열) 시뮬레이션으로 처음 정량화, 강유전체 기반 전기광학 튜닝 대안으로 MoE 모델별 2.7~3.8배 개선
- Programmable Compute-in-Transit using Integrated Photonics (2026-08-31 주, 나머지 신규 논문 — 초록 미확인)

## 계보·논문 연결
- `_Papers/maps/05_Interconnect.md` 계보 2(스케일업 패브릭 — 광 축)에 편입: Intel OCI → Celestial AI → Thermal Tuning(2026-08-31, 열 문제 최초 정량화).
- 웨이퍼스케일 가속기 신흥개념(`_emerging_terms.md`)과 교집합 — 웨이퍼스케일 통합이 진행될수록 광 인터커넥트의 열 관리가 같이 문제되는 구조.
- 다음 조사 방향: 업계 신호(Ayar Labs·Lightmatter·POET 등 광 인터커넥트 스타트업 로드맵)를 아직 확인 못함 — `_emerging_terms.md`에 "미확인" 표기 유지.
