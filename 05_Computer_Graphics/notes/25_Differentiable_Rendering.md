---
title: 미분 가능 렌더링
source: Kato et al., Differentiable Rendering: A Survey, arXiv:2006.12057 (2020)
type: note
note: Claude 초안. 검수 필요 — 출처 원문 대조 안 됨.
---

# 25. 미분 가능 렌더링 (Differentiable Rendering)

## 개요

렌더링 과정을 미분 가능하게 만들어, 렌더링 이미지와 목표 이미지의 오차를 장면 파라미터(형상·재질·카메라)까지 역전파해 최적화한다.

## 다루는 개념

- 3DGS의 differentiable tile rasterizer: alpha blending이 유효한 gradient를 내도록 설계, Gaussian 파라미터를 SGD로 갱신

## 관련 단원

- [[19_Point_And_Gaussian_Rendering]]
- [[20_Neural_Scene_Representations]]
- [[26_Generative_3D]]

## 강의 자료

- DATA401 Lec11 p50–56(학습)·p57–67(differentiable rasterizer) — `KU/Coursework/2026_Fall/DATA401_데이터시각화/02_Seminars/정리본/11_Gaussian_Splatting.md`
