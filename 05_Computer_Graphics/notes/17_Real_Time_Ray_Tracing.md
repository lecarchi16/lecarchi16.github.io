---
title: 실시간 레이트레이싱
source: RTR4 26장 Real-Time Ray Tracing(온라인), DXR 발표(Microsoft, 2018-03-19), Bitterli et al., "Spatiotemporal reservoir resampling for real-time ray tracing with dynamic direct lighting", ACM TOG (SIGGRAPH 2020)
type: note
note: Claude 초안. 검수 필요 — 출처 원문 대조 안 됨.
---

# 17. 실시간 레이트레이싱 (Real-Time Ray Tracing)

## 개요

12-2단원의 레이트레이싱 알고리즘을 전용 하드웨어·API(DXR 2018)로 실시간에 돌린다. 픽셀당 샘플이 적어 생기는 잡음은 샘플 재사용(ReSTIR)과 디노이징으로 줄인다.

## 관련 단원

- [[12-2_Global_Illumination]]
- [[21_Sampling_And_Antialiasing]]
- [[27_Performance_And_Acceleration]]
