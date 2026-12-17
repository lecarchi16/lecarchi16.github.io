---
title: 점·Gaussian 기반 렌더링
source: RTR4 13장 Beyond Polygons; Grossman, Point Sample Rendering (MIT 박사논문, 1998); Ren·Pfister·Zwicker, Object space EWA surface splatting, Computer Graphics Forum 21(3), 2002; Kerbl et al., 3D Gaussian Splatting for Real-Time Radiance Field Rendering, ACM TOG 42(4), 2023
type: note
note: Claude 초안. 검수 필요 — 출처 원문 대조 안 됨.
---

# 19. 점·Gaussian 기반 렌더링 (Point- and Gaussian-Based Rendering)

## 개요

폴리곤 대신 점·surfel·Gaussian을 primitive로 쓰는 렌더링. 점을 splat으로 그려 틈을 메우고(EWA 필터), 3D Gaussian Splatting은 사진에서 Gaussian 수백만 개의 위치·covariance·색(SH)·opacity를 학습해 장면을 재현한다. 그리기는 ray tracing이 아니라 래스터화다.

## 다루는 개념

- point sample rendering, surfel(위치·normal·색·반지름)
- 점 렌더링 파이프라인: projection → shading → visibility → image reconstruction
- splat = 색 × alpha mask, 정규화 blending, extended z-buffer(z-threshold)
- screen-space EWA 필터: $J\Sigma J^T + \Sigma_h$
- 3DGS: SfM 초기화 → Gaussian(position·covariance $\Sigma = RSS^TR^T$·SH 색·alpha) → 학습(L1+D-SSIM) → adaptive density control(clone·split·prune)
- tile 기반 differentiable rasterizer: frustum culling → 투영 → tile 복제 → (tile ID, depth) 정렬 → front-to-back alpha blending
- 한계: 정적 장면 가정, 카메라 pose 의존, floater, 반사·투명

## 관련 단원

- [[02_Modeling]]
- [[06-2_Projection]]
- [[11_Output_Merging]]
- [[20_Neural_Scene_Representations]]
- [[21_Sampling_And_Antialiasing]]
- [[25_Differentiable_Rendering]]

## 강의 자료

- DATA401 Lec11 Gaussian Splatting 전체 — 정리본 `KU/Coursework/2026_Fall/DATA401_데이터시각화/02_Seminars/정리본/11_Gaussian_Splatting.md`
