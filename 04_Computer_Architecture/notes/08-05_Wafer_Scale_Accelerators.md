---
id: 08-05_Wafer_Scale_Accelerators
title: 웨이퍼스케일 가속기 — Wafer-Scale Accelerator
type: technology
domain: [processor]
status: draft
related: [03_AI_가속기, 01_CGRA_재구성_어레이, 05_광학_Photonic_인터커넥트, 05_스케일업_패브릭]
---

# 웨이퍼스케일 가속기 — Wafer-Scale Accelerator
> 웨이퍼 한 장 전체를 하나의 칩으로 써서 수십만 개 PE를 같은 웨이퍼 위 연결망으로 잇는 가속기. 칩 경계를 넘는 통신 비용을 없애는 대신 매핑·결함·열·주소 변환 문제가 전면에 나온다.
> 🤖 자동 초안 (2026-11-25) — 다음 사람 검토 시 다듬을 것

## 무엇인가

- 웨이퍼 한 장에 수십만 개 PE를 두고 웨이퍼 위 연결망으로 묶는 구조이며, 대표 상용 사례는 Cerebras WSE 계열이다(WaferTetris 초록의 "hundreds of thousands of PEs interconnected across a single wafer" 서술과 WSE-3 평가에서 확인).
- 칩 경계 대신 PE 격자 위의 **공간 매핑**이 성능을 좌우한다. 템플릿 기반 매핑은 생산성이 높지만 PE 격자 위 고정 기하 배치가 자원을 놀리게 한다는 문제가 WaferTetris의 출발점이다.
- 위 서술 밖의 일반 설명(결함 허용, 전력·냉각 구조 등)은 아직 이 노트에 채우지 않았다. 검토 시 1차 자료로 보강할 것.

## 관련 딥다이브 논문 (주제별, 날짜 순)

| 논점 | 논문 | 한 줄 |
|---|---|---|
| 서빙 매핑 | MOCAP: Memory-Orchestrated Chunked Pipelining for Prefill-Only LLM on Wafer-Scale Chips | 웨이퍼 스케일 칩에서 prefill 전용 LLM을 청크 파이프라인으로 처리 |
| 설계공간 탐색 | Fovea: Physical-Implication-Aware Wafer-Scale DSE | 물리적 함의를 반영한 웨이퍼스케일 설계공간 탐색 |
| 광 인터커넥트 | Thermal Tuning Overhead in Wafer-Scale Optical Interconnects for LLM MoE Training | 웨이퍼스케일 광 인터커넥트의 열 튜닝 지연 분석과 강유전체 기반 완화 |
| 주소 변환 | WaferTrans: IOMMU-free Distributed Virtual Address Translation for Wafer-scale GPUs | 웨이퍼스케일 GPU의 IOMMU 없는 분산 가상 주소 변환 |
| 이종 시스템 | Characterizing Performance Tradeoffs in Heterogeneous GPU-Wafer-Scale Accelerator Systems | GPU와 웨이퍼스케일 가속기를 섞은 시스템의 성능 절충 특성화 |
| 런타임 | MeshRT: Compile-Time Governed Wafer-Scale Runtime for Low-Latency High-Throughput Inference | 컴파일 시간에 통제하는 웨이퍼스케일 런타임 |
| 자유형 매핑 | WaferTetris: Efficient Freeform Mapping on Wafer-Scale Accelerators | 기하 제약 없는 자유형 매핑으로 WSE-3 디코딩에서 템플릿 매핑 대비 최대 4.42배(초록 수치) |

각 논문의 다이제스트 항목은 `_Papers/digests/`의 해당 주차 파일에서 찾는다. 위 표의 한 줄은 제목과 초록에 있는 내용만 적었고 본문 분석은 하지 않았다.

## 계보·논문 연결

- 매핑 축: WaferTetris는 템플릿 매핑의 기하 제약을 풀고, MeshRT는 컴파일 시간 통제로 런타임을 단순하게 하며, MOCAP은 prefill 전용 파이프라인을 짠다. [[08-02_AI_Accelerators]]의 LLM 추론 서빙 계보와 같은 문제를 웨이퍼 단위에서 다룬다.
- 연결망 축: 웨이퍼 위 광 인터커넥트의 열 튜닝 문제는 [[09-08_Photonic_Interconnect]], 주소 변환은 [[08-02_AI_Accelerators]] 쪽 메모리 접근 설계와 이어진다.
- 업계: Cerebras가 CS-5(WSE-5)를 2027 초여름 양산 목표로 두고 Microsoft가 세 번째 하이퍼스케일러 고객이 되었다는 11-14 보도가 있다(The Next Platform, 단독 출처라 미확인).
