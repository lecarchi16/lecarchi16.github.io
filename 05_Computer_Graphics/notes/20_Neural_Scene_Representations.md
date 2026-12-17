---
title: 신경 장면 표현
source: Mildenhall et al., NeRF: Representing Scenes as Neural Radiance Fields for View Synthesis, ECCV 2020
type: note
note: Claude 초안. 검수 필요 — 출처 원문 대조 안 됨.
---

# 20. 신경 장면 표현 (Neural Scene Representations)

## 개요

장면을 신경망(radiance field)으로 표현하고, 픽셀마다 ray를 따라 샘플을 뽑아 16단원 volume rendering으로 그린다. 여러 사진에서 새 시점을 합성하는 novel view synthesis의 대표 방법이다.

## 관련 단원

- [[16_Volume_Rendering]]
- [[19_Point_And_Gaussian_Rendering]]
- [[25_Differentiable_Rendering]]
- [[26_Generative_3D]]

## 강의 자료

- DATA401 Lec11 p36·p67에서 3DGS의 비교 대상으로 언급(느림·편집 어려움, ray마다 빈 공간 샘플링)
