---
title: Geometry Shader와 Stream Output/Transform Feedback 분기
source: Real-Time Rendering (4th ed) 개념 범위 — 장 번호 미대조. 분기 구조는 README 비교 그림으로 검증.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 08. Geometry Shader

## 개요

DX10(2006)/OpenGL 3.2(2009)에서 등장한 옵션 프로그래머블 박스다. 07단원 Tessellation이 "정점 하나를 여러 개로 늘리는" 세분이라면, Geometry Shader는 "프리미티브(점·선·삼각형) 하나를 입력받아 임의 개수의 새 프리미티브를 출력"하는, 더 자유도 높은 증폭 단계다.

## Vertex Shader와의 차이

- 06-1단원 Vertex Shader는 입력 정점 1개당 출력 정점 1개(1:1)를 보장한다 — 정점을 변환할 뿐 개수를 바꾸지 못한다.
- Geometry Shader는 입력 프리미티브 1개당 출력 프리미티브를 0개(완전히 버림)부터 여러 개까지 자유롭게 낼 수 있다(1:N, N은 0 이상). 예: 삼각형 하나를 보고 그 법선 방향으로 뻗은 선(normal visualization), 포인트 하나를 보고 카메라를 향한 사각형(빌보드)을 만드는 것처럼, 지오메트리 자체를 늘리거나 바꾸는 효과에 쓰인다.

## Stream Output / Transform Feedback — 본선이 아닌 분기

- 이 박스(또는 Geometry Shader가 없으면 Vertex Shader) 직후에서, 그 결과를 래스터화로 보내는 대신(또는 보내면서 동시에) GPU 메모리 버퍼로 빼내는 별도 경로가 있다 — Direct3D는 Stream Output(DX10, 2006), OpenGL은 Transform Feedback(OpenGL 3.0, 2008)이라 부른다.
- 분기점은 고정돼 있지 않고 "마지막으로 활성화된 정점 처리 스테이지 직후"라는 규칙이다 — Geometry Shader가 비활성 상태면 Vertex Shader 직후에서, Geometry Shader가 활성 상태면 그 직후에서 분기한다. 00단원 README 비교 그림의 "메모리 버퍼" 박스가 바로 이 분기다.
- 이렇게 빼낸 데이터는 다음 프레임의 입력(파티클 시뮬레이션의 위치·속도 갱신 등)으로 재사용하거나, CPU로 읽어 디버깅하는 용도로 쓴다 — 래스터화·픽셀 처리를 아예 끄고 이 분기만 쓰는 것도 가능하다(순수 GPU 연산 용도).

## 핵심 정리

- Geometry Shader는 프리미티브 단위로 입력 1개당 임의 개수(0개 포함)의 출력을 낼 수 있어, 정점 단위 1:1 변환만 하는 Vertex Shader보다 자유도가 높다.
- Stream Output/Transform Feedback은 본선의 한 단계가 아니라, 정점 처리 체인의 마지막 활성 스테이지 직후에서 결과를 GPU 메모리로 빼내는 곁가지 경로다.
- 분기점은 Geometry Shader의 활성화 여부에 따라 Vertex Shader 직후 또는 Geometry Shader 직후로 옮겨 다닌다.
