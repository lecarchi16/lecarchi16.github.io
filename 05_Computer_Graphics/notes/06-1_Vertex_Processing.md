---
title: Vertex Shader — Vertex Processing
source: Marschner & Shirley, Fundamentals of Computer Graphics (5th ed) 개념 범위 — 장 번호 미대조. 스테이지 고정/프로그래머블 구분은 README 비교 그림으로 검증.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 06-1. Vertex Processing — Vertex Shader

## 개요

05단원 입력 조립이 공급한 정점 데이터와 3·4단원의 변환 수학을 실제로 결합하는 파이프라인 스테이지다. Vertex Shader 박스 안에서 일어나는 계산.

## 행렬이 쓰이는 공간 체인: Object → World → Camera

정점 하나가 모델 공간에서 출발해 화면에 찍히기까지, 매 단계가 "행렬 하나를 곱해서 다음 공간으로 옮기는" 구조로 이어진다. 이 단원(6-1)이 담당하는 건 그중 앞의 두 화살표다.

```mermaid
flowchart LR
    A["Object/Model Space<br/>(정점의 로컬 좌표 — 2단원)"] -->|ModelMatrix<br/>S·R·T 합성| B["World Space<br/>(모든 오브젝트가 한 좌표계에)"]
    B -->|ViewMatrix<br/>카메라를 원점으로| C["Camera/View Space"]
    C -->|ProjectionMatrix<br/>06-2단원| D["Clip Space"]
    D -->|perspective division<br/>w로 나눔| E["NDC"]
```

- **Object → World (ModelMatrix)**: 이 절의 "①~④" 예제가 바로 이 화살표 하나다 — 오브젝트 고유의 S·R·T를 합쳐 "이 오브젝트가 월드의 어디에, 어떤 크기·방향으로 있는가"를 표현한다. 오브젝트마다 ModelMatrix가 다르다.
- **World → Camera (ViewMatrix)**: 월드 전체를 "카메라가 원점에 있고 -z를 본다"는 기준으로 다시 표현하는 변환 — 아래 "카메라 축과 View 행렬" 절. 장면 전체에 똑같이 적용되는 행렬 하나(오브젝트마다 다르지 않음).
- **Camera → Clip → NDC**: 06-2단원(Projection) 몫 — 원근감을 넣고 화면 밖 클리핑이 가능한 좌표로 바꾼다.

## Vertex Shader: 프로그래머블의 시작

- DX8(2001)에서 처음 프로그래머블 스테이지로 등장했다 — 그 전까지는 정점 변환도 고정 배선(고정 기능 T&L)이었다.
- 입력: 모델 공간 좌표의 정점 하나(위치·법선·UV 등 attribute). 출력: 변환이 끝난 정점(보통 클립 공간 좌표, 06-2단원 투영과 이어짐) + 다음 단계로 넘길 추가 데이터(varying/interpolant — 예: UV 좌표, 월드 공간 법선).
- 핵심 계산: 모델 공간 → 월드 공간 → 뷰 공간 변환을 3단원의 행렬 곱으로 적용한다. $\text{world\_pos} = \text{ModelMatrix} \times \text{local\_pos}$, $\text{view\_pos} = \text{ViewMatrix} \times \text{world\_pos}$.

## 행렬 계산으로 보는 모델→월드 변환

3단원에서 다룬 S·R·T는 각자 이런 4×4 동차좌표 행렬이다(열벡터 관례 — 점을 오른쪽에 곱한다):

$$S(s_x,s_y,s_z) = \begin{bmatrix} s_x&0&0&0\\0&s_y&0&0\\0&0&s_z&0\\0&0&0&1 \end{bmatrix}
\qquad
R_z(\theta) = \begin{bmatrix} \cos\theta&-\sin\theta&0&0\\\sin\theta&\cos\theta&0&0\\0&0&1&0\\0&0&0&1 \end{bmatrix}
\qquad
T(t_x,t_y,t_z) = \begin{bmatrix} 1&0&0&t_x\\0&1&0&t_y\\0&0&1&t_z\\0&0&0&1 \end{bmatrix}$$

ModelMatrix는 이 셋을 $M = T \cdot R \cdot S$ 순서로 합성한 것이다(점에는 오른쪽부터, 즉 S가 먼저 적용된다). 숫자를 넣어서 — 균등 스케일 2배, z축 90° 회전, (3,0,0) 이동 — 실제로 끝까지 계산해 보자.

**① 숫자를 넣은 행렬 세 개** (`cos90°=0, sin90°=1` 대입)

$$S = \begin{bmatrix} 2&0&0&0\\0&2&0&0\\0&0&2&0\\0&0&0&1 \end{bmatrix}
\qquad
R_z(90°) = \begin{bmatrix} 0&-1&0&0\\1&0&0&0\\0&0&1&0\\0&0&0&1 \end{bmatrix}
\qquad
T = \begin{bmatrix} 1&0&0&3\\0&1&0&0\\0&0&1&0\\0&0&0&1 \end{bmatrix}$$

**② 행렬끼리 먼저 곱해서 M 하나로 합친다 — M = T·(R·S)**

R·S부터: S가 대각행렬(각 축마다 2배)이라, R의 각 열에 그 열 번호에 해당하는 스케일을 곱하는 것과 같다 — R의 1·2·3열(x,y,z에 대응)은 전부 ×2, 4열(이동 성분이 들어가는 열)은 그대로.

$$R \cdot S = \begin{bmatrix} 0&-1&0&0\\1&0&0&0\\0&0&1&0\\0&0&0&1 \end{bmatrix}
\begin{bmatrix} 2&0&0&0\\0&2&0&0\\0&0&2&0\\0&0&0&1 \end{bmatrix}
= \begin{bmatrix} 0\cdot2&-1\cdot2&0\cdot2&0\\1\cdot2&0\cdot2&0\cdot2&0\\0\cdot2&0\cdot2&1\cdot2&0\\0&0&0&1 \end{bmatrix}
= \begin{bmatrix} 0&-2&0&0\\2&0&0&0\\0&0&2&0\\0&0&0&1 \end{bmatrix}$$

이제 T·(R·S): T의 각 행과 (R·S)의 각 열을 내적한다. 예를 들어 T의 1행 `(1,0,0,3)`과 (R·S)의 1열 `(0,2,0,0)`을 내적하면 $1\cdot 0 + 0\cdot 2 + 0\cdot 0 + 3\cdot 0 = 0$이 M의 (1,1) 성분이다. 네 행 전부 이렇게 계산하면:

$$M = T \cdot (R \cdot S) = \begin{bmatrix} 1&0&0&3\\0&1&0&0\\0&0&1&0\\0&0&0&1 \end{bmatrix}
\begin{bmatrix} 0&-2&0&0\\2&0&0&0\\0&0&2&0\\0&0&0&1 \end{bmatrix}
= \begin{bmatrix} 0&-2&0&3\\2&0&0&0\\0&0&2&0\\0&0&0&1 \end{bmatrix}$$

**③ 이 M을 정점 p=(1,0,0,1)에 한 번만 곱한다 — 행마다 내적**

$$M \cdot p = \begin{bmatrix} 0&-2&0&3\\2&0&0&0\\0&0&2&0\\0&0&0&1 \end{bmatrix}
\begin{bmatrix} 1\\0\\0\\1 \end{bmatrix}
= \begin{bmatrix} 0\cdot1+(-2)\cdot0+0\cdot0+3\cdot1\\2\cdot1+0\cdot0+0\cdot0+0\cdot1\\0\cdot1+0\cdot0+2\cdot0+0\cdot1\\0\cdot1+0\cdot0+0\cdot0+1\cdot1 \end{bmatrix}
= \begin{bmatrix} 3\\2\\0\\1 \end{bmatrix}$$

$M\cdot p = (3, 2, 0, 1)$ → **world_pos = (3, 2, 0)**. 앞 절에서 S→R→T를 점에 하나씩 순서대로 적용해 얻은 결과와 정확히 같다 — 행렬을 먼저 다 곱해 M 하나로 만들어 두고 정점마다 $M\cdot p$ 한 번만 계산하는 것(②+③ 방식)과, 정점마다 S·R·T를 순서대로 세 번 곱하는 것(앞 절 방식)은 결합법칙 때문에 수학적으로 동일한 결과다. Vertex Shader는 정점이 수만~수백만 개라 ②(행렬끼리 미리 합치기)를 CPU에서 한 번만 하고, GPU는 정점마다 ③(합쳐진 M 하나를 곱하는 것)만 반복한다.

**④ 직접 돌려보기** — 위 숫자(z=0 평면이라 2D로도 손실 없이 그대로 보인다)를 슬라이더에 넣어보면 같은 결과가 눈으로 보인다: Scale Sx=2, Sy=2 / Rotation θ=90° / Translate Tx=3, Ty=0. 점선 사각형(원본)이 ①~③에서 계산한 그대로 돌고 커지고 밀려서, 강조점(●)이 정확히 (3,2) 자리로 간다 — 아래 "M = T·R·S" 출력값도 방금 ②에서 손으로 구한 행렬과 같은 숫자인지 맞춰보면 된다.

<div data-widget="transform2d"></div>

view_pos도 같은 방식이다 — $\text{view\_pos} = \text{ViewMatrix} \cdot \text{world\_pos}$이고, ViewMatrix는 아래 "카메라 축과 View 행렬" 절의 $[R \mid T]^{-1}$ 합성 행렬을 그대로 4×4로 쓴 것뿐이다.

## 법선 변환

- 위치 좌표는 ModelMatrix를 그대로 곱하면 되지만, 법선은 3단원에서 다룬 대로 ModelMatrix의 역전치행렬(inverse transpose)을 곱해야 한다.
- 이유: 비균등 스케일(예: x축만 2배 늘림)이 있으면, 위치 변환과 같은 행렬을 법선에 그대로 적용할 경우 법선이 더 이상 표면에 수직이 아니게 된다.
- 변환된(월드 공간) 법선은 varying으로 다음 단계(Fragment Shader)까지 보간되어 전달되고, 10-2단원 조명 계산에 쓰인다.

## 카메라 축과 View 행렬

- 카메라는 EYE(위치)·AT(바라보는 대상/방향)·UP(대략적인 위쪽) 세 값으로 정의한다. 이로부터 카메라 공간의 기저(n, u, v)를 구한다: n(카메라가 보는 반대 방향, 즉 -AT 방향)을 먼저 정규화하고, u = UP × n, v = n × u 순서로 서로 직교하는 세 축을 만든다 — 카메라 자체는 항상 -n 방향을 본다.
- View 행렬은 "카메라를 원점에 놓고 월드 전체를 그 기준으로 다시 표현"하는 변환이다 — 카메라 위치를 원점으로 옮기는 T와 카메라 축을 표준축에 맞추는 R을 합성한다. 합성 순서는 API 관례에 따라 다르다(열벡터·좌측곱 OpenGL은 R·T, 행벡터·우측곱 Direct3D 계열은 T·R로 쓰는 식) — 어느 쪽이든 "먼저 옮기고 그다음 돌린다"는 논리는 같고 표기 순서만 반대다.

## 행렬 계산으로 보는 월드→카메라 변환

위 ①~④에서 구한 `world_pos = (3, 2, 0)`을 그대로 이어서, 카메라가 `EYE=(3,0,0)`에 있고 원점 `AT=(0,0,0)`을 보며 `UP=(0,1,0)`인 경우로 View 행렬까지 계산해 보자.

**① 카메라 기저 n, u, v 구하기**

$$n = \text{normalize}(EYE - AT) = \text{normalize}((3,0,0)) = (1,0,0)$$
$$u = \text{normalize}(UP \times n) = (0,1,0) \times (1,0,0) = (0,0,-1)$$
$$v = n \times u = (1,0,0) \times (0,0,-1) = (0,1,0)$$

(마침 세 축 다 이미 단위벡터라 normalize가 따로 할 일이 없는, 계산이 깔끔한 카메라 배치를 골랐다.)

**② View 행렬 = R·T(−EYE)** — 행에 u,v,n을 넣은 회전 R과, 카메라 위치만큼 반대로 옮기는 T(−EYE)를 합성한다.

$$R = \begin{bmatrix} u_x&u_y&u_z&0\\v_x&v_y&v_z&0\\n_x&n_y&n_z&0\\0&0&0&1 \end{bmatrix}
= \begin{bmatrix} 0&0&-1&0\\0&1&0&0\\1&0&0&0\\0&0&0&1 \end{bmatrix}
\qquad
T(-EYE) = \begin{bmatrix} 1&0&0&-3\\0&1&0&0\\0&0&1&0\\0&0&0&1 \end{bmatrix}$$

$$\text{ViewMatrix} = R \cdot T(-EYE) = \begin{bmatrix} 0&0&-1&0\\0&1&0&0\\1&0&0&0\\0&0&0&1 \end{bmatrix}
\begin{bmatrix} 1&0&0&-3\\0&1&0&0\\0&0&1&0\\0&0&0&1 \end{bmatrix}
= \begin{bmatrix} 0&0&-1&0\\0&1&0&0\\1&0&0&-3\\0&0&0&1 \end{bmatrix}$$

(3행 4열만 눈에 띄게 계산해 보면: $1\cdot(-3) + 0\cdot 0 + 0\cdot 0 + 0\cdot 1 = -3$ — R의 3행 `(1,0,0,0)`과 T(−EYE)의 4열 `(-3,0,0,1)`의 내적이다.)

**③ 이 ViewMatrix를 world_pos=(3,2,0,1)에 곱한다**

$$\text{view\_pos} = \begin{bmatrix} 0&0&-1&0\\0&1&0&0\\1&0&0&-3\\0&0&0&1 \end{bmatrix}
\begin{bmatrix} 3\\2\\0\\1 \end{bmatrix}
= \begin{bmatrix} 0\cdot3+0\cdot2+(-1)\cdot0+0\cdot1\\0\cdot3+1\cdot2+0\cdot0+0\cdot1\\1\cdot3+0\cdot2+0\cdot0+(-3)\cdot1\\1 \end{bmatrix}
= \begin{bmatrix} 0\\2\\0\\1 \end{bmatrix}$$

`view_pos = (0, 2, 0)`. 검산 두 가지로 확인된다 — EYE `(3,0,0,1)`을 같은 ViewMatrix에 넣으면 `(0,0,0,1)`(카메라가 자기 자신의 원점)이 나오고, AT `(0,0,0,1)`을 넣으면 `(0,0,-3,1)`(카메라가 보는 방향 −z로 거리 3)이 나온다 — EYE에서 AT까지 거리가 3이었던 게 그대로 보존된다.

이로써 공간 체인 다이어그램의 앞 두 화살표(Object→World→Camera)를 같은 점 하나로 끝까지 따라간 셈이다: `(1,0,0)` → (①~④, ModelMatrix) → `(3,2,0)` → (여기, ViewMatrix) → `(0,2,0)`.

## Vertex Shader 다음에 오는 옵션 스테이지들

- Vertex Shader 출력은 곧장 투영·래스터화로 가거나, 그 사이에 옵셔널 스테이지(Tessellation — Hull/Domain Shader, Geometry Shader)를 거칠 수 있다.
- 이 옵션 스테이지들은 정점 수를 늘리거나(Tessellation 세분, 07단원) 프리미티브 단위로 새 지오메트리를 생성하는(Geometry Shader, 08단원) 역할이라, "정점 하나를 변환"하는 Vertex Shader의 1:1 매핑과는 성격이 다르다.

## 핵심 정리

- Vertex Shader는 DX8(2001)에서 처음 프로그래머블이 된 영역이며, 05단원 입력 조립의 고정 배선 출력을 입력으로 받는다.
- Vertex Shader의 핵심 계산은 모델→월드→뷰 공간 변환이며, 이는 3단원 변환 행렬을 그대로 적용한 것이다.
- 위치는 변환 행렬을 그대로, 법선은 역전치행렬을 곱해야 표면 수직 성질이 보존된다.
- Tessellation·Geometry Shader 같은 옵션 스테이지는 Vertex Shader 뒤에 올 수 있지만 "정점 하나 변환"과는 다른, 정점 수를 바꾸는 역할을 한다.
