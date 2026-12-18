---
title: Shader와 그래픽스 API
source: Marschner & Shirley, Fundamentals of Computer Graphics (5th ed) 개념 범위 — 장 번호 미대조. API 세대별 스테이지는 README "그림: GPU 하드웨어·API 세대별 발전"에서 검증. Shader 컴파일 경로: https://registry.khronos.org/SPIR-V/ , https://github.com/microsoft/DirectXShaderCompiler
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 01. Shader와 그래픽스 API (Shaders & Graphics APIs)

## 개요

0단원의 파이프라인이 "무엇을 계산하는가"를 정의한다면, 이 단원은 "그 계산을 어떻게 GPU에 실제로 올리는가"를 다룬다. OpenGL 계열은 GLSL, Direct3D 계열은 HLSL로 프로그래머블 스테이지의 코드를 작성하고, 호스트(CPU) 쪽 API 호출로 그 Shader를 GPU 파이프라인에 연결한다.

## GLSL과 OpenGL 프로그램

- GLSL(OpenGL Shading Language)은 C와 비슷한 문법의 Shader 전용 언어다. Vertex Shader·Fragment Shader(이후 Geometry·Tessellation Shader도) 각각을 별도 소스로 작성해 컴파일한다.
- attribute(정점마다 다른 입력, 예: 위치·법선)와 uniform(드로우콜 전체에 동일한 입력, 예: 변환 행렬·조명 색)은 서로 다른 성격의 Shader 입력이다.
	- attribute는 정점 버퍼(VBO)에서 정점 단위로 공급된다.
	- uniform은 CPU에서 한 번 설정하면 그 드로우콜의 모든 정점/프래그먼트가 공유한다.
- Shader 여러 개를 링크해 하나의 "프로그램 객체"로 만들고, `glUseProgram`으로 활성화한 뒤 `glDrawArrays`/`glDrawElements` 같은 drawcall로 실제 렌더링을 지시한다.

## HLSL과 D3D12 리소스 뷰

- HLSL(High-Level Shading Language)은 Direct3D 계열의 Shader 언어로 GLSL과 문법은 다르지만 역할은 같다.
- D3D12는 OpenGL보다 저수준이라, 리소스(텍스처·버퍼)를 GPU에 바인딩하는 과정도 명시적이다 — SRV(Shader Resource View)·CBV(Constant Buffer View)·UAV(Unordered Access View) 같은 "리소스 뷰"를 직접 만들어 Shader에 연결한다.
- 이 저수준성은 DX12/Vulkan 세대(2015–2016)에서 등장했다 — 그 이전(DX11/OpenGL 4.x까지)은 드라이버가 리소스 바인딩·커맨드 스케줄링을 알아서 처리하는 고수준 API였다.

## OpenGL ES 실제 코드 시퀀스

- 컴파일/링크: `glCreateShader`(타입 지정) → `glShaderSource` → `glCompileShader` 로 Vertex/Fragment 각각 컴파일 → `glCreateProgram` → `glAttachShader`(둘 다) → `glLinkProgram` → `glUseProgram`으로 활성화.
- 버퍼 업로드: `glGenBuffers` → `glBindBuffer`(`GL_ARRAY_BUFFER`=정점 데이터 / `GL_ELEMENT_ARRAY_BUFFER`=인덱스) → `glBufferData`(보통 `GL_STATIC_DRAW` 사용법 힌트).
- attribute 연결: 정점 데이터는 보통 위치·법선·UV를 한 배열에 인터리빙(interleaving)해 저장하고, `stride`(한 정점이 차지하는 바이트 수)와 `offset`으로 각 attribute의 시작 위치를 알려준다 — `glEnableVertexAttribArray` + `glVertexAttribPointer`.
- uniform 전달: `glGetUniformLocation`으로 위치를 얻고 `glUniformMatrix4fv` 등으로 값을 올린다. world/view/proj 행렬 같은 매 프레임 바뀌는 uniform은 drawcall 전에 매번 다시 올려야 한다.
- drawcall: 인덱스 배열을 쓰면 `glDrawElements`, 인덱스 없이 정점 배열을 그대로 쓰면 `glDrawArrays`.
- GLSL 타입 체계: `vec4`/`ivec3` 같은 벡터, `mat3`/`mat4`/`mat3x4` 같은 행렬. `layout(location=N)`으로 attribute 슬롯 번호를 명시한다.

## API 저수준화의 세 번째 계열: Metal

- Apple의 Metal(2014)은 Vulkan·D3D12와 같은 저수준 계열이지만 iOS/macOS 전용이고, C++ 기반 저수준 API 위에 Swift용 고수준 래퍼(MetalKit)를 따로 둔다 — 셰이더 언어는 MSL(Metal Shading Language).
- OpenGL/D3D11(고수준, 드라이버가 리소스 바인딩·스케줄링을 알아서 처리)과 Vulkan/D3D12/Metal(저수준, 개발자가 직접 관리) 두 계열로 나뉘는 건 플랫폼과 무관한 공통 분류축이다.
- Vulkan(2016)은 OpenGL의 사실상 후속 저수준 API다 — OpenGL과 하위 호환이 없는 완전히 새 설계이고, 데스크톱·모바일·콘솔을 한 API 하나로 통합하려는 목적을 갖는다(OpenGL/OpenGL ES처럼 플랫폼별로 API가 갈라지지 않는다).

## C++ 쪽 보조 라이브러리: glm

- GLSL은 셰이더 코드 안에서 `vec`/`mat` 타입과 그 연산(내적·외적·행렬곱 등)을 언어 차원에서 지원하는데, CPU(C++) 쪽에는 그런 게 기본으로 없다 — glm(OpenGL Mathematics) 라이브러리가 GLSL과 똑같은 타입·함수 이름으로 C++에서 벡터·행렬 연산을 제공해, 셰이더 밖(world/view/projection 행렬 계산 등)에서도 같은 문법을 쓸 수 있게 한다.

## 9개 스테이지 중 진짜 필수인 건 하나뿐

- D3D12 기준으로 파이프라인은 9개 스테이지(IA·Vertex·Hull·Tessellator·Domain·Geometry·Rasterizer·Pixel·OM)로 그려지지만, 그중 반드시 켜야 하는 건 Vertex Shader 하나뿐이다 — 고정 배선 스테이지(IA·Rasterizer·OM)는 꺼지지 않고 항상 돌고, 가운데 4개(Hull·Tessellator·Domain·Geometry)는 전부 옵션이다.
- 즉 가장 단순한 drawcall은 "IA → Vertex Shader → Rasterizer → Pixel Shader → OM" 5단계만으로도 끝까지 그림을 그릴 수 있다 — 나머지는 전부 필요할 때만 끼워 넣는 확장이다.

## 하드웨어 세대와 함께 늘어난 프로그래머블 스테이지

- Vertex Shader(DX8, 2001) → Pixel Shader(DX9, 2002) → Geometry Shader(DX10, 2006 / OpenGL 3.2, 2009) → Tessellation(DX11, 2009 / OpenGL 4.0, 2010) → Compute Shader(DX11/OpenGL 4.3, 2012).
- Compute Shader는 그래픽스 파이프라인 밖에서 동작하는 범용 GPU 연산(GPGPU) 디스패치다 — 래스터화 체인의 한 단계가 아니라 별도로 호출하는 병렬 연산 커널.
- 자세한 세대별 등장 시점·박스 다이어그램은 상위 README의 "그림: GPU 하드웨어·API 세대별 발전" 참고.

## drawcall이 실제로 트리거하는 것

- drawcall(`glDrawArrays`, `ID3D12GraphicsCommandList::DrawInstanced` 등) 한 번이 현재 바인딩된 Shader·버퍼·상태(블렌딩·깊이 테스트 등) 조합으로 파이프라인 전체를 한 번 돌리라는 명령이다.
- 같은 Shader·같은 지오메트리라도 uniform(예: 변환 행렬)을 바꿔 가며 drawcall을 여러 번 호출하면 여러 오브젝트를 각자 다른 위치에 그릴 수 있다.

## Shader가 GPU 명령어가 되기까지

Shader도 컴파일러를 거쳐 GPU 기계어가 된다. 길은 CUDA와 같은 2단계다 — 소스를 먼저 중간 표현(가상 ISA)으로 내리고, 그 GPU의 실제 ISA로는 드라이버 안의 컴파일러가 마지막에 내린다.

| API | 소스 | 오프라인 컴파일러 | 중간 표현 | 실제 ISA로 내리는 곳 |
|---|---|---|---|---|
| OpenGL | GLSL | 없음 | 없음(소스 문자열 그대로) | `glCompileShader` 때 드라이버 |
| Vulkan | GLSL·HLSL | glslang, DXC | SPIR-V | 파이프라인 생성(`vkCreateGraphicsPipelines`) 때 드라이버 |
| Direct3D 12 | HLSL | DXC | DXIL | 파이프라인 상태 객체 생성 때 드라이버 |
| Metal | MSL | metal 툴체인 | AIR(`.metallib`) | 파이프라인 생성 때 드라이버 |
| CUDA(비교) | CUDA C++ | nvcc | PTX | 미리(cubin) 또는 실행 시 JIT |

- SPIR-V·DXIL은 PTX와 같은 자리다. 하나의 중간 표현을 여러 세대·여러 회사 GPU에 배포하고, 마지막 명령어 선택·레지스터 할당·스케줄은 GPU별 백엔드가 한다 — [[07-02_GPU_Compiler]].
- 그래서 드라이버 컴파일 비용이 실행 중에 나온다. 게임에서 새 머티리얼이 처음 보일 때 끊기는 것(shader compile stutter)이 이 비용이고, 파이프라인 캐시·미리 컴파일로 줄인다. CUDA의 첫 실행 JIT 비용과 같은 문제다.
- 컴파일된 Shader는 그래픽스 전용 회로가 아니라 범용 SIMT 코어에서 돈다. 정점·픽셀 하나가 스레드 하나가 되어 warp로 묶이므로, Shader 안의 분기는 warp divergence가 된다 — [[07-01_GPU_Architecture]].

## 핵심 정리

- Shader 코드(GLSL/HLSL)는 프로그래머블 파이프라인 단계의 실제 계산을 정의하고, attribute/uniform은 그 계산에 들어가는 입력을 정점 단위/드로우콜 단위로 구분해 공급한다.
- D3D12/Vulkan 세대의 저수준 API는 리소스 바인딩을 드라이버가 아니라 개발자가 명시적으로 관리한다는 점이 이전 세대(DX11/OpenGL 4.x)와의 핵심 차이다.
- 프로그래머블 스테이지(정점→픽셀→지오메트리→Tessellation→컴퓨트)는 하드웨어 세대를 거치며 순차적으로 늘어났다.
- Compute Shader는 그래픽스 파이프라인의 일부가 아니라 별도로 디스패치하는 범용 GPU 연산이다.
