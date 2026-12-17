---
title: Vertex Shader — Projection
source: Marschner & Shirley, Fundamentals of Computer Graphics (5th ed) 개념 범위 — 장 번호 미대조.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 06-2. Projection — Vertex Shader의 연장

## 개요

06-1단원에서 뷰(카메라) 공간까지 옮긴 정점을, 실제로 화면에 투영했을 때의 좌표(클립 공간 → NDC)로 바꾸는 단계다. 다이어그램에 별도 박스로 그려지지는 않지만, Vertex Shader가 출력을 클립 공간 좌표로 내놓는다는 것 자체가 이 투영 행렬을 Shader 안에서 적용한다는 뜻이다 — (옵션으로 07·08단원의 Tessellation·Geometry Shader를 거칠 수 있지만) Rasterizer(9단원) 직전까지는 여전히 이 계산의 연장선이다. "3D를 2D로 어떻게 납작하게 누르는가"와 "그 역으로 2D 화면 좌표에서 3D 광선을 어떻게 복원하는가"를 함께 다룬다.

## 절두체(Frustum)와 원근/직교 투영

- 절두체는 카메라가 실제로 볼 수 있는 3D 공간의 범위다 — near plane과 far plane 사이, 그리고 시야각(fovy, aspect)이 만드는 4개의 옆면으로 둘러싸인 6면체.
	- 원근 투영(perspective projection): 절두체가 카메라에서 멀어질수록 넓어지는 각뿔대(frustum) 모양 — 멀리 있는 물체가 작게 보이는 원근감을 만든다. 핀홀 카메라(pinhole camera) 모델 — 초점(COP, Center of Projection)을 지나는 광선들이 이미지 평면(focal length 거리)에 맺히는 것 — 이 이 투영의 물리적 비유다.
	- 직교 투영(orthographic projection): 절두체가 직육면체 — 거리와 무관하게 크기가 일정하다. CAD·설계 도면, UI 렌더링에 쓰인다.
- 투영 행렬은 이 절두체 안의 점들을 정규화된 좌표 범위(클립 공간)로 매핑하는 4×4 행렬이다 — 원근 투영 행렬은 `cot(fovy/2)/aspect` 같은 항으로 구성되고, w 성분에 -z(또는 z, 컨벤션에 따라)를 넣어, 3단원에서 다룬 perspective division(각 성분을 w로 나누는 것)이 실제로 "멀수록 작게"를 만들어내도록 설계되어 있다.
- Culling과 Clipping은 처리 단위가 다르다: culling은 절두체 밖에 통째로 있는 오브젝트/프리미티브를 아예 테스트에서 제외하는 것(view-frustum culling), clipping은 절두체 경계에 걸친 삼각형을 실제로 잘라 새 정점을 만드는 것 — 둘 다 "불필요한 계산을 줄인다"는 목적은 같지만 세밀도가 다르다.
- 이 왜곡이 만드는 실제 문제 하나: 같은 높이의 3D 막대도 카메라에서 거리가 다르면 화면상 높이가 달라져 수치를 왜곡해 전달한다(Tufte의 Lie Factor) — 투영 자체가 만드는 부작용이라, 3D 막대그래프 같은 데이터 시각화에서 특히 조심해야 하는 지점이다.

<div data-widget="projection"></div>

## 클립 공간과 NDC

- 클립 공간(clip space): 투영 행렬을 곱한 직후, 아직 w로 나누지 않은 동차좌표 상태. 이 단계에서 절두체 밖으로 나간 프리미티브를 잘라내는(clipping) 작업을 한다 — 실제 클리핑 연산 자체는 9단원 래스터화에서 다룬다.
- NDC(Normalized Device Coordinates): 클립 공간 좌표를 w로 나눠(perspective division) 얻는, 보통 [-1, 1] 범위로 정규화된 좌표. API마다 z 범위 컨벤션이 다르다(OpenGL은 전통적으로 [-1,1], Direct3D는 [0,1]).

## 관례 차이: RHS/LHS, z 범위

- 좌표계 손(handedness): OpenGL은 전통적으로 오른손 좌표계(RHS, Right-Handed System)를 쓰고, Direct3D는 왼손 좌표계(LHS)를 관례로 쓴다. 이건 API의 하드웨어적 제약이 아니라 역사적 관례라, 어느 쪽이든 행렬 구성만 맞추면 반대 손 좌표계로도 렌더링할 수 있다.
- NDC z 범위: OpenGL [-1,1] vs Direct3D [0,1] — depth buffer 정밀도 분배에 영향을 준다(0,1] 범위가 근거리 정밀도를 더 잘 쓰는 특성이 있어 현대 엔진은 OpenGL에서도 종종 D3D 스타일 깊이 범위를 흉내 낸다).
- 앞면 방향(winding order)과 back-face culling의 "앞"을 정하는 기준도 손 좌표계 선택과 맞물려 있다 — 9단원 래스터화의 back-face culling 참고.

## 화면 공간 객체 조작 (투영의 역연산)

- 피킹(picking): 마우스 클릭 같은 화면 좌표(2D)에서, 그 픽셀 위치에 어떤 3D 오브젝트가 있는지 찾아내는 작업. 투영이 "3D → 화면"이라면 피킹은 그 역방향 "화면 → 3D"다.
- 가장 흔한 구현: 화면 좌표 → NDC → (역투영 행렬) → 뷰 공간 → (역뷰 행렬) → 월드 공간으로 광선(ray)을 하나 만들고, 그 광선이 씬의 어떤 오브젝트와 교차하는지 검사한다(레이캐스팅). 이는 12-2단원 레이트레이싱의 교차 검사와 같은 연산을 재사용하는 셈이다.
- 깊이 버퍼를 읽어 특정 화면 픽셀의 월드 좌표를 역으로 복원하는 방식(깊이 기반 언프로젝션)도 널리 쓰인다.

## 핵심 정리

- 투영 행렬은 절두체(원근 또는 직교) 안의 점을 클립 공간으로 매핑하며, 원근 투영의 w 성분 설계가 perspective division과 맞물려 원근감을 만든다.
- 클립 공간(w로 나누기 전) → NDC(w로 나눈 뒤, 정규화된 좌표)의 순서이며, API마다 z 범위·손 좌표계 컨벤션이 다르다.
- RHS/LHS, z 범위, 앞면 방향은 하드웨어 제약이 아니라 API별 역사적 관례다.
- 화면 공간 객체 조작(피킹)은 투영의 역연산으로, 화면 좌표에서 3D 광선을 복원해 씬과 교차 검사하는 것이 핵심이다.
