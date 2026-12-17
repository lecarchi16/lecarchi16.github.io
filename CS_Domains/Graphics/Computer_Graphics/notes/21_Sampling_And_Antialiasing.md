---
title: 샘플링과 안티앨리어싱
source: FCG5 10장 Signal Processing·13장 Sampling, PBRT4 8장 Sampling and Reconstruction; Karis, High-Quality Temporal Supersampling, SIGGRAPH 2014 Advances; AMD FidelityFX Super Resolution 1.0(2021-06)
type: note
note: Claude 초안. 검수 필요 — 출처 원문 대조 안 됨.
---

# 21. 샘플링과 안티앨리어싱 (Sampling and Antialiasing)

## 개요

연속 신호를 이산 샘플로 바꾸고 다시 복원하는 이론. 샘플링 주파수가 부족하면 앨리어싱이 생긴다. 이미지·텍스처·글자·소리에 같은 원리가 적용된다.

## 다루는 개념

- 샘플링 정리(Nyquist $f_s > 2f_{\max}$)와 앨리어싱
- 재구성 필터, 저역 통과 필터
- 텍스처 minification과 mipmap(10-1단원)
- 시간축 누적 안티앨리어싱(TAA), 업스케일링(DLSS, FSR)

## 관련 단원

- [[09_Rasterization]]
- [[10-1_Texturing]]
- [[17_Real_Time_Ray_Tracing]]
- [[19_Point_And_Gaussian_Rendering]]
- [[22_Perception_And_Color]]
- [[31_Text_Rendering]]

## 강의 자료

- DATA401 Lec11 p19–24 EWA 필터링 — `KU/Coursework/2026_Fall/DATA401_데이터시각화/02_Seminars/정리본/11_Gaussian_Splatting.md`
- DATA401 Lec12 글자 안티앨리어싱(p17–21)·디지털 오디오 샘플링·양자화(p26–28)·대시보드 앨리어싱 연습(p43–44) — `KU/Coursework/2026_Fall/DATA401_데이터시각화/02_Seminars/정리본/12-1_Font.md`, `12-2_Audio_Data.md`
