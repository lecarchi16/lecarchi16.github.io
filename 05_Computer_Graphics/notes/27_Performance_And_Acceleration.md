---
title: 성능과 가속
source: RTR4 18장 Pipeline Optimization·19장 Acceleration Algorithms·20장 Efficient Shading·23장 Graphics Hardware; Karis·Stubbe·Wihlidal, A Deep Dive into Nanite Virtualized Geometry, SIGGRAPH 2021 Advances
type: note
note: Claude 초안. 검수 필요 — 출처 원문 대조 안 됨.
---

# 27. 성능과 가속 (Performance and Acceleration)

## 개요

병목을 찾아 파이프라인을 최적화하고, 보이지 않거나 작은 것을 덜 그리는 가속 알고리즘. 가상화 지오메트리(Nanite)는 화면 픽셀 수준으로 세분된 메시를 필요한 만큼만 스트리밍해 그린다.

## 관련 단원

- [[02_Modeling]]
- [[13_Mesh_Shader]]
- [[17_Real_Time_Ray_Tracing]]
