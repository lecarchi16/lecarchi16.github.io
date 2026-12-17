---
title: Tessellation — Hull Shader·Tessellator·Domain Shader
source: Real-Time Rendering (4th ed) 개념 범위 — 장 번호 미대조. 스테이지 구성·고정/프로그래머블 구분은 README 비교 그림(DX11/OpenGL 4.0 세대)으로 검증.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 07. Tessellation — Hull/Tessellator/Domain Shader 박스 3개

## 개요

06-1단원 Vertex Shader와 9단원 Rasterizer 사이, DX11(2009)/OpenGL 4.0(2010)에서 새로 끼워진 옵션 박스 3개다. 저해상도로 모델링한 거친 메시(제어점)를 GPU가 실시간으로 더 잘게 쪼개 매끄러운 곡면으로 만드는 게 목적이다 — 02단원 모델링에서 애초에 고해상도 메시를 만들어 두는 것과 달리, 메모리에는 거친 데이터만 두고 렌더링 시점에만 세분화한다.

## 왜 세 박스로 나뉘어 있는가

- Hull Shader: 입력 제어점(patch)마다 한 번 실행되는 프로그래머블 스테이지. 각 패치를 얼마나 세분할지(세분 계수, tessellation factor)를 계산해 다음 박스에 넘긴다 — 06-1단원 Vertex Shader와 비슷하게 "패치당 한 번" 실행되는 프로그래머블 단계.
- Tessellator(OpenGL에서는 Tessellation Primitive Generator): Hull Shader가 정한 세분 계수에 따라 실제로 새 정점(파라미터 공간 좌표, u/v값)을 몇 개 만들지 결정하는 고정 배선 스테이지 — "옵션이지만 프로그래머블은 아니다"라는, 이 분야에서 드문 조합이다. 세분 패턴(격자형·부채꼴형 등)을 고르는 설정만 할 뿐 Shader 코드를 쓸 수 없다.
- Domain Shader(OpenGL은 Tessellation Evaluation Shader): Tessellator가 만든 각 새 파라미터 좌표(u,v)를 입력받아 실제 3D 위치로 변환하는 프로그래머블 스테이지. "새로 생긴 정점 하나하나를 어디에 배치할지" 계산하므로 역할 자체는 06-1단원 Vertex Shader와 비슷하다(그래서 OpenGL이 이 박스를 아예 "Tessellation **Evaluation** Shader"라 부른다 — 만든 정점의 실제 위치를 "평가"한다는 뜻).

## Inner/Outer Tessellation Level과 Domain Shader의 역할

- Hull Shader는 패치를 얼마나 세분할지를 안쪽과 가장자리로 나눠 따로 지정한다 — 쿼드 패치 기준 `gl_TessLevelInner[0/1]`(내부 격자 밀도)와 `gl_TessLevelOuter[0..3]`(4개 변 각각의 밀도)을 독립적으로 설정할 수 있다. 가장자리 레벨을 이웃 패치와 맞추지 않으면 패치 경계에 틈(크랙)이 생긴다.
- Tessellator(OpenGL의 Tessellation Primitive Generator)는 이 레벨에 따라 새 정점의 파라미터 좌표만 만든다 — 쿼드면 (u,v), 삼각형 패치면 barycentric (u,v,w).
- Domain Shader(= Tessellation Evaluation Shader)는 Hull Shader가 넘긴 원래 제어점(patch)과 Tessellator가 만든 파라미터 좌표를 받아 실제 3D 정점 위치로 바꾼다 — 삼각형 패치라면 $\text{vertex} = P_0\,u + P_1\,v + P_2\,w$ 식으로 barycentric 가중합을 그대로 쓴다(텍스처 좌표 등 다른 attribute도 같은 가중치로 보간). Domain Shader는 호출마다 정점을 정확히 1개 내놓아야 한다(늘리거나 버릴 수 없음 — 그건 다음 단계인 08단원 Geometry Shader의 역할).
- Tessellation이 켜지면 클립 공간 좌표를 내놓는 역할이 Vertex Shader에서 Domain Shader로 넘어간다 — Vertex Shader는 제어점을 그대로 패스스루만 하는 경우가 많다.

## Displacement Mapping과의 결합

- 노멀 매핑(10-1단원)은 셰이딩용 법선만 바꿔치기할 뿐 실제 지오메트리는 그대로라서, 실루엣이 매끈하게 남고 돌기끼리 서로를 가리는(self-occlusion) 효과가 안 생긴다.
- Displacement Mapping은 이 한계를 Tessellation과 결합해 해결한다: (1) 기본 표면을 Tessellation으로 잘게 쪼갠 뒤, (2) 새로 생긴 각 정점을 높이맵(height map)에서 읽은 값만큼 그 지점의 법선 방향으로 실제로 밀어낸다(displace) — 결과적으로 진짜 울퉁불퉁한 지오메트리가 생겨 실루엣도 거칠어진다.
- 기본 모델 → 노멀 매핑 → Displacement Mapping(진짜 요철 지오메트리) 순으로 비교하면, 뒤로 갈수록 실루엣이 점점 거칠어지는 차이가 뚜렷하다.

## 왜 정점 수를 미리 늘려 저장하지 않는가

- LoD(02단원)와 같은 동기다 — 카메라에 가까운 패치는 많이 세분하고(디테일 필요), 먼 패치는 적게 세분해서(어차피 화면에서 작게 보임) 매 프레임 세분 정도를 동적으로 바꿀 수 있다.
- 메시를 미리 고해상도로 만들어 두면 저장 공간과 메모리 대역폭을 거리와 무관하게 항상 최대로 쓰지만, Tessellation은 필요한 만큼만 그때그때 생성한다.

## 핵심 정리

- Tessellation은 Hull Shader(세분 계수 계산, 프로그래머블) → Tessellator(새 정점 좌표 생성, 고정 배선) → Domain Shader(그 좌표를 실제 3D 위치로 변환, 프로그래머블) 세 박스로 이뤄진 하나의 기능 단위다.
- 가운데 Tessellator만 고정 배선인 이유는 "몇 개의 점을 어떤 패턴으로 생성할지"가 범용 설정으로 충분히 표현되고, 코드로 바꿀 이유가 없는 작업이기 때문이다.
- DX11/OpenGL 4.0(2009–2010)에서 도입됐으며, 목적은 거리별로 세분 정도를 동적으로 바꿔 저장 비용 없이 디테일을 조절하는 것이다.
