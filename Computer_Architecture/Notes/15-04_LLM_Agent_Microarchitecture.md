---
id: 15-04_LLM_Agent_Microarchitecture
title: LLM 에이전트의 자율 마이크로아키텍처 개선 — Agentic Microarchitecture Improvement
type: technology
domain: [emerging, cpu]
status: draft
related: [12_신흥_양자_AI설계공진화, 06_EDA_합성_PR, 기초_시뮬레이션_방법론]
---

# LLM 에이전트의 자율 마이크로아키텍처 개선 — Agentic Microarchitecture Improvement
> LLM 에이전트가 RTL·시뮬레이터·모델을 읽고 병목을 찾아 구조를 직접 고치는 연구. 생성 성능보다 무엇을 oracle로 삼고 어떤 검증을 통과로 인정하느냐가 승부처가 됐다
> 🤖 자동 초안 (2026-12-07) — 다음 사람 검토 시 다듬을 것

## 무엇인가

- 사람이 구조 아이디어를 내고 에이전트가 구현하는 단계를 넘어, 사이클 수준 동작과 합성 결과를 분석해 병목을 찾고 구조 변경까지 에이전트가 맡는 논문이 세 주 연속 나왔다.
- 갈래는 세 가지다.
	- RTL에서 구조 개선: 사이클 단위 RTL 동작과 합성 결과를 분석해 병목 해소 구조를 RTL로 구현한다.
	- 탐색 루프 설계: LLM 진화 탐색이 버린 후보와 실패 경험까지 증거로 모은다. 코드 대신 자연어 명세를 진화시키기도 한다.
	- 모델·검증 계약: 에이전트가 모델을 합성할 때 oracle과 비교하고, 검증 기준을 완화해 구조 변경을 허용한다.
- 비용도 쟁점이다. 후보 평가가 비싸므로 합성 전에 가망 없는 변형을 걸러내는 연구가 함께 나왔다.

## 관련 딥다이브 논문 (갈래별, 날짜 순)

| 갈래 | 논문 | 한 줄 |
|---|---|---|
| RTL 구조 개선 | From Seed to BLOOM (2611.26517) | MiracleGro 에이전트로 SkyWater 130nm에서 IPC 85%·주파수 27% 향상 |
| RTL–시뮬레이터 | BOOMerang (2611.25438) | RTL에서 gem5 모델을 만들고 시뮬레이터 기능을 RTL로 되돌려 번역, 2일 만에 IPC 오차 3% 이내 |
| 하드웨어 발굴 | Lodestone (2611.23663) | 코드가 계산하는 의미로 같은 연산 가족을 찾아 30개 가족, 워크로드 평균 12.6% 가속 |
| 탐색 루프 | DELTA (2611.31767) | 버려진 부모-자식 간선을 증거로 모아 SPEC CPU2017 IPC 55.5% 향상, 모델 비용 $1.56 |
| 탐색 루프 | MOSAIC (2611.31733) | 고득점 코드를 복사하는 대신 이전 평가의 교훈을 저장하는 탐색 컨트롤러 |
| 탐색 루프 | NEVA (2611.33346) | 설계를 자연어 명세로 진화, held-out 단일코어 성능 최대 4.8% 향상 |
| 비용 절감 | Mind the Delta (2611.27035) | 최고 구현을 넘을 수 없는 RTL 후보만 조기에 제거, 전체 평가량 44.9% 절감 |
| 합성 협업 | LLM-Assisted Co-Optimization of RTL and Synthesis (2611.29582) | 영역별로 RTL과 합성 중 병목 쪽을 판별해 함께 최적화, WNS 평균 103.27% 개선 |
| 모델 합성 | Synthesizing Immediate-Response DRAM Latency Models (2611.38375) | Ramulator 2 oracle로 white-box 모델을 합성, 코어 사이클 오차 0.15%에 독립 DRAM 6.4배 가속 |
| 검증 계약 | Beyond Equivalence (2612.01783) | 태스크 수준 검증으로 구조 변경을 허용, area-runtime product 최대 82% 감소 |

## 계보·논문 연결

- 설계 공진화의 큰 그림은 [[15-03_Quantum_AI_For_Design]]에 있다. 이 노트는 그중 LLM 에이전트가 마이크로아키텍처 구조를 직접 바꾸는 부분만 따로 뗀 것이다.
- [[14-06_EDA_Synthesis_PnR]]의 합성·배치배선 흐름이 에이전트 루프의 평가 단계로 들어간다. Mind the Delta와 Co-Optimization이 그 접점이다.
- [[03-03_Simulation_Methodology]]의 사이클 수준 시뮬레이터가 oracle 역할을 한다. DRAM 지연 모델 합성은 01_CPU 지도 계보 4의 시뮬레이터 속도 축과 이어진다.
- 17_Circuit_EDA 지도 계보 1의 에이전트 검증 축(TheoremV·LeanHardware·Gradus)은 같은 주에 검증 게이트를 다루는 짝이다.
- 업계 채택 신호는 OpenAI–Synopsys EDA 모델 개발 보도 한 건뿐이고 단독 출처라 확인하지 못했다.
