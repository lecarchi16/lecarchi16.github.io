---
title: Input Assembler — 입력 조립
source: Marschner & Shirley, Fundamentals of Computer Graphics (5th ed) 개념 범위 — 장 번호 미대조. 고정 배선 여부는 README 비교 그림으로 검증.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 05. 입력 조립 (Input Assembly) — Input Assembler

## 개요

파이프라인의 첫 박스. 2단원 모델링에서 만든 정점 버퍼(VBO)·인덱스 버퍼에서 정점 데이터를 읽어 와, 다음 단계(06-1단원 Vertex Shader)가 쓸 수 있는 형태로 모으는 역할만 한다.

## 하는 일

- 정점 버퍼와 인덱스 버퍼를 읽어, "이 drawcall이 그릴 프리미티브(점·선·삼각형)는 이 정점들로 이렇게 구성된다"는 정보를 조립한다.
- topology(프리미티브 종류: point list·line list·triangle list 등) 설정에 따라, 인덱스 배열을 점·선·삼각형으로 묶는다.
- 어떤 attribute(위치·법선·UV 등)가 버퍼의 어느 오프셋·어느 스트라이드에 있는지는 API 쪽에서 미리 설정(input layout, vertex attribute layout)해 둔다 — 이 단계는 그 설정대로 데이터를 읽어 올 뿐이다.
- 인덱스로 정점을 재사용하는 것 자체가 이 스테이지가 생긴 이유 — 2단원의 공유 정점 중복 저장 문제를 해결하려고 인덱스 기반 조립 단계가 파이프라인에 들어갔다(design motivation).
- D3D12는 이 버퍼들을 GPU 메모리에 올린 뒤, 그 바이트를 어떻게 읽을지 적은 디스크립터(1단원 리소스 뷰의 일종)를 따로 만들어 바인딩한다 — 정점 버퍼용은 VBV(Vertex Buffer View), 인덱스 버퍼용은 IBV(Index Buffer View)라 부른다.

## 왜 지금도 고정 배선인가

- GPU 초창기(OpenGL 1.0 고정 기능 파이프라인)부터 지금(DX12/Vulkan)까지 변하지 않은 몇 안 되는 고정 배선 스테이지다.
- "정점 데이터를 읽어서 다음 단계에 넘기는" 작업 자체는 프로그래머가 알고리즘을 바꿀 여지가 거의 없는 단순 데이터 공급 작업이라, 프로그래머블화할 동기가 없었다 — 01단원에서 다룬 프로그래머블화 흐름(정점→픽셀→지오메트리→Tessellation)에 입력 조립은 포함되지 않는다.

## 핵심 정리

- 입력 조립은 2단원의 정점/인덱스 버퍼를 읽어 Vertex Shader에 공급하는, 파이프라인 첫 박스다.
- GPU 초창기부터 지금까지 고정 배선으로 남아 있는 몇 안 되는 스테이지다.
