---
title: 텍스트 렌더링
source: DATA401 Lec12 Font
type: note
note: Claude 초안. 검수 필요 — 출처 원문 대조 안 됨.
---

# 31. 텍스트 렌더링 (Text Rendering)

## 개요

글자(glyph)를 화면에 읽을 수 있게 그리는 문제. 글자도 기하라서 삼각형과 같은 래스터화·앨리어싱 문제를 가장 작은 스케일에서 겪는다.

## 다루는 개념

- 서체(typeface)와 폰트, baseline·cap height·x-height
- 외곽선(베지어) 글리프 vs 비트맵 글리프
- 글리프 래스터화·hinting
- 그레이스케일 안티앨리어싱·서브픽셀 렌더링
- 3D 장면의 텍스트와 SDF

## 관련 단원

- [[09_Rasterization]]
- [[18_Curves_And_Surfaces]]
- [[21_Sampling_And_Antialiasing]]
- [[22_Perception_And_Color]]

## 강의 자료

- DATA401 Lec12 전반부 — `KU/Coursework/2026_Fall/DATA401_데이터시각화/02_Seminars/정리본/12-1_Font.md`
