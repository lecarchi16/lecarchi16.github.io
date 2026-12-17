---
title: Vertex Shader
source: Marschner & Shirley, Fundamentals of Computer Graphics (5th ed) 개념 범위 — 장 번호 미대조. 프로그래머블 전환 시점은 README 비교 그림으로 검증.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨. 06-1·06-2 두 절의 상위 개요 노트.
---

# 06. Vertex Shader

## 개요

05단원 Input Assembler가 공급한 정점 데이터를 받아, 3·4단원의 변환 수학을 실제로 적용하는 파이프라인 박스. DX8(2001)에서 처음 프로그래머블 스테이지로 등장했다 — 그 전까지는 정점 변환도 Input Assembler처럼 고정 배선(고정 기능 T&L)이었다.

## 왜 두 절로 나누는가

Vertex Shader 하나가 하는 계산은 "정점 하나를 입력받아 다음 단계가 쓸 좌표로 바꾼다"는 점에서 한 덩어리지만, 다이어그램에 별도 박스로 그려지는지 여부로 두 절을 나눈다.

- **6-1. Vertex Processing** — 모델 공간 → 월드 공간 → 뷰 공간 변환, 법선 변환(역전치행렬). 3단원 변환 수학을 2단원 모델 데이터에 직접 적용하는 부분.
- **6-2. Projection** — 뷰 공간 → 클립 공간 → NDC. 다이어그램엔 별도 박스가 없지만, Vertex Shader가 클립 공간 좌표를 출력한다는 것 자체가 이 계산을 셰이더 안에서 포함한다는 뜻이다.

즉 한 셰이더 프로그램이 순서대로 두 계산을 다 하지만, "모델 데이터에 변환 행렬을 적용"과 "그 결과를 화면에 투영"은 쓰는 수학(affine 변환 vs 절두체·원근분할)이 달라서 절을 분리했다.

## 파이프라인에서의 위치

- 입력: 05단원 Input Assembler가 조립한 정점(위치·법선·UV 등 attribute).
- 출력: 변환이 끝난 정점(클립 공간 좌표) + 다음 단계로 넘어갈 varying 데이터.
- 다음 단계로 바로 Rasterizer(9단원)에 가거나, 그 사이에 옵션 박스(Tessellation·7단원 / Geometry Shader·8단원)를 거칠 수 있다 — 이 옵션 박스들은 정점 수 자체를 바꾸는 역할이라, "정점 하나를 1:1로 변환"하는 Vertex Shader와는 성격이 다르다.

## 핵심 정리

- Vertex Shader는 DX8(2001)에서 처음 프로그래머블이 된 박스이며, Input Assembler의 고정 배선 출력을 입력으로 받는다.
- 6-1(Vertex Processing)은 모델→월드→뷰 공간 변환, 6-2(Projection)는 뷰→클립→NDC 변환 — 같은 셰이더 안에서 순서대로 일어나는 계산을 수학 성격에 따라 절만 나눈 것이다.
- 다음 단계는 Rasterizer이거나, 그 사이에 올 수 있는 Tessellation·Geometry Shader 옵션 박스다.
