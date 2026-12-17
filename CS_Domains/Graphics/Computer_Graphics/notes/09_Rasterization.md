---
title: Rasterizer — 래스터화
source: Marschner & Shirley, Fundamentals of Computer Graphics (5th ed) 개념 범위 — 장 번호 미대조.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 09. 래스터화 (Rasterization) — Rasterizer

## 개요

06-2단원(또는 07·08단원의 Tessellation·Geometry Shader를 거친 경우 그 출력)에서 얻은 클립 공간/NDC 좌표의 삼각형을, 실제로 어떤 픽셀을 칠해야 하는지로 바꾸는 단계다. "연속된 기하학적 도형 → 이산적인 픽셀 격자"로 변환하는 것이 래스터화의 본질이며, 지금도 고정 배선(프로그래머가 코드를 쓸 수 없는 영역)이다.

## 클리핑(Clipping)

- 절두체 경계를 넘어가는 삼각형을 그대로 두면 뷰포트 밖 좌표가 계산에 끼어들어 오류가 생긴다. 클리핑은 절두체 경계에서 삼각형을 잘라내거나(필요하면 새 정점을 만들어 다각형을 재구성), 완전히 밖에 있으면 통째로 버린다.
- 클립 공간이라는 이름 자체가 이 연산이 일어나는 좌표 공간에서 왔다 — 6-2단원에서 클립 공간을 만든 이유가 바로 이 클리핑을 쉽게 하기 위해서다.

## Perspective Division과 뷰포트 변환

- Perspective division: 클립 공간 좌표(x,y,z,w)의 각 성분을 w로 나눠 NDC를 얻는다(6-2단원에서 다룬 연산을 실제로 수행하는 지점이 여기).
- 뷰포트 변환(Viewport Transformation): NDC([-1,1] 또는 [0,1] 범위)를 실제 화면의 픽셀 좌표(예: 0–1920, 0–1080)로 매핑하는 스케일+이동 변환 — 뷰포트 struct(TopLeftX/Y, Width, Height, MinDepth, MaxDepth) 값으로 행렬이 정해진다.
- NDC는 y축이 위쪽(+)이지만 화면 좌표는 보통 y축이 아래쪽(+)이라, 이 변환 안에 y축 반전이 포함된다.

## Back-face Culling

- 폴리곤의 앞면/뒷면은 정점의 나열 순서(winding order — 시계 방향 CW 또는 반시계 방향 CCW)로 정의한다. 화면에 투영했을 때 이 순서가 뒤집혀 보이면 "뒷면"으로 판정한다.
- 판정은 2×2 행렬식(화면 공간 2D 외적, signed area)으로 한다 — 세 정점이 이루는 부호 있는 넓이의 부호로 CW/CCW를 가른다. D3D12는 `D3D12_CULL_MODE`(NONE/FRONT/BACK)로, OpenGL ES는 `glEnable(GL_CULL_FACE)`+`glCullFace`+`glFrontFace(GL_CW/CCW)`로 설정한다.
- 불투명한 닫힌 메시(캐릭터·건물 외벽 등)는 카메라에서 보이지 않는 뒷면을 미리 걸러내 래스터화·픽셀 처리 비용을 절반 가까이 줄일 수 있다 — 앞면 방향의 정의는 6-2단원의 좌표계 손(handedness) 관례와 맞물린다.
- 반투명한 닫히지 않은 형태(속이 보이는 유리구 등)는 뒷면도 그려야 하므로 culling을 꺼야 한다 — culling을 켠 채로 그리면 단면도처럼 보이는 실수가 흔하다.

## Scan Conversion

- 삼각형 내부에 포함되는 픽셀을 찾아내는 알고리즘이다. 현대 GPU는 보통 edge equation(엣지 방정식) 방식을 쓴다 — 삼각형의 세 변 각각에 대해 `ax+by+c=0` 형태의 선형 함수를 만들고, 그 값의 부호로 "이 픽셀이 변의 어느 쪽에 있는가"를 판정한다. 세 변 모두에 대해 같은 부호(삼각형 안쪽)인 픽셀만 채운다.
- 픽셀 중심 샘플링 관례: 픽셀의 대표 샘플점은 정수 좌표가 아니라 그 셀의 중심(예: (0.5, 0.5))으로 잡는다 — 텍스처의 텍셀 중심 관례(10-1단원)와 같은 패턴.
- Top-left fill rule: 두 삼각형이 변 하나를 공유할 때, 그 경계 픽셀을 어느 쪽도 안 채우거나(틈) 양쪽 다 채우면(이중 셰이딩) 안 된다 — "top edge"·"left edge"로 정의한 쪽만 포함시키는 타이브레이킹 규칙으로 경계 픽셀의 소유권을 정확히 한쪽에만 준다.
- Bounding Box 최적화: 화면 전체를 스캔하지 않고 삼각형의 화면 공간 bounding box 안쪽 픽셀만 edge equation 테스트 대상으로 좁힌다.
- Barycentric 보간(Barycentric Interpolation): 삼각형 내부의 한 점은 세 꼭짓점의 가중 평균(barycentric 좌표 $\lambda_0, \lambda_1, \lambda_2$, 합이 1)으로 유일하게 표현된다 — 각 가중치는 그 점이 만드는 서브삼각형 면적과 전체 면적의 비율로 구한다. 이 가중치를 이용해 Vertex Shader가 출력한 varying(UV 좌표·법선·색 등)을 삼각형 내부 전체에 걸쳐 부드럽게 보간한다.
	- 원근 투영에서는 화면 공간에서 그냥 선형으로 보간하면 깊이에 따라 왜곡이 생긴다 — perspective-correct interpolation은 각 attribute를 w로 나눈 값과 1/w 자체를 각각 barycentric 보간한 뒤, $\text{attribute} = \tfrac{\sum_i \lambda_i a_i / w_i}{\sum_i \lambda_i / w_i}$로 나눠서 보정한다.

## 핵심 정리

- 래스터화는 클리핑 → perspective division → 뷰포트 변환 → back-face culling → scan conversion 순서로 진행되며, 지금도 고정 배선 스테이지다.
- Back-face culling은 정점 나열 순서(winding order)로 앞/뒷면을 판정해 불필요한 렌더링 비용을 줄인다.
- Scan conversion은 edge equation으로 삼각형 내부 픽셀을 판정하고, barycentric 보간으로 정점 속성을 픽셀마다 부드럽게 전달한다.
- 원근 투영 하에서는 화면 공간 선형 보간이 아니라 perspective-correct 보간이 필요하다.
