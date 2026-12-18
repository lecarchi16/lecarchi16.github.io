---
id: 07-02_GPU_Compiler
title: GPU 컴파일러 · 코드생성
type: concept
domain: [processor]
status: draft
related: ["07-01_GPU_Architecture", "11-08_Compiler_Code_Generation", "11-09_Compiler_Dataflow_Dynamic_Kernels"]
source: ["02_GPU.md 계보7", "https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/nvcc.html", "Study/CS/Computer_Architecture/_Papers/maps/02_GPU.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Zhou_Linear_Layouts.pdf"]
---

# GPU 컴파일러 · 코드생성

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## CUDA에서 실행 코드까지

CUDA C/C++의 host 부분과 device 부분은 다른 도구 경로를 거친다. NVIDIA의 전형적 흐름은 device code→PTX→목표 SM용 cubin이며, cubin의 기계 명령 표현을 보통 SASS라 부른다. PTX는 가상 ISA이므로 PTX 명령 하나가 항상 기계 명령 하나가 되는 것은 아니다. [NVCC 공식 설명](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/nvcc.html).

<figure>
<svg viewBox="0 0 700 150" role="img" aria-label="CUDA device 코드가 PTX(가상 ISA)를 거쳐 cubin(SASS)으로 내려가는 경로, 실행 시 JIT 분기">
<rect x="20" y="40" width="130" height="50" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="85" y="68" text-anchor="middle" font-size="10" fill="var(--fg)">CUDA device 코드</text>
<path d="M150 65 H210" stroke="var(--sub)" stroke-width="1.4"/>
<rect x="210" y="40" width="130" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="275" y="68" text-anchor="middle" font-size="10" fill="var(--fg)">PTX (가상 ISA)</text>
<path d="M340 60 H400" stroke="var(--sub)" stroke-width="1.4"/>
<path d="M340 72 C 370 100 370 120 400 120" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="3 3" fill="none"/>
<rect x="400" y="30" width="140" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="470" y="55" text-anchor="middle" font-size="9.5" fill="var(--fg)">cubin (해당 SM용 SASS)</text>
<rect x="400" y="100" width="140" height="40" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="470" y="125" text-anchor="middle" font-size="9.5" fill="var(--fg)">런타임 JIT → SASS</text>
<text x="590" y="55" font-size="8.5" fill="var(--sub)">미리 컴파일</text>
<text x="590" y="125" font-size="8.5" fill="var(--sub)">첫 실행에 JIT 비용</text>
</svg>
<figcaption class="figcap">그림 — device 코드는 먼저 가상 ISA인 PTX로 내려가고, 거기서 해당 SM 세대의 cubin(SASS)으로 미리 컴파일되거나 실행 시점에 JIT된다</figcaption>
</figure>

fat binary에는 여러 목표의 cubin과 PTX를 함께 넣을 수 있다. 실행 시 호환 cubin을 선택하거나 PTX를 JIT하여 목표 코드로 만들 수 있다. 첫 실행의 JIT 비용과 이후 실행시간을 분리한다. HIP는 이식 가능한 소스 계층이며 AMD에서는 LLVM/AMDGPU 계열로 내려간다. HIP가 항상 PTX→SASS를 거친다고 쓰면 틀린다.

## 컴파일러가 정하는 것과 하드웨어가 정하는 것

컴파일러는 명령 선택·정적 스케줄·레지스터 할당·메모리 주소·동기화·tensor instruction을 결정한다. 응용과 실행기는 block 크기·grid·stream 등을 지정한다. 실행 중 어떤 준비된 warp를 issue할지는 주로 하드웨어 스케줄러의 책임이다. compiler가 모든 warp의 정확한 실행 시점을 고정하는 모델은 아니다.

레지스터를 많이 쓰면 spill을 줄일 수 있지만 resident warp가 줄 수 있다. 레지스터를 강제로 제한해 occupancy를 높여도 local memory spill 때문에 느려질 수 있다. coalescing·shared-memory bank conflict·dependency chain을 함께 본다. [[07-01_GPU_Architecture]]의 자원 제한과 연결된다.

## 텐서 layout과 코드생성

논리 tensor index는 register·lane·warp·shared-memory 위치로 배치된다. layout을 바꾸면 register 이동, warp shuffle, shared-memory 왕복 등의 비용이 생긴다. tensor 명령이 요구하는 tile·정렬·operand 형식에도 맞춰야 한다.

[Linear Layouts](/arch/papers/doc/Reading_List_By_Domain#paper-5b93373ca9f56c4b)는 layout을 $\mathbb F_2$ 위 선형 변환으로 표현해 변환 코드를 체계화하는 연구다. 모든 tensor 연산의 수치 계산을 이진 선형대수로 바꾼다는 뜻은 아니다. [GPU 계보 7](/arch/papers/02_GPU).

## 그래픽스 Shader도 같은 길

그래픽스 Shader도 같은 2단계로 내려간다. GLSL·HLSL은 SPIR-V(Vulkan)나 DXIL(Direct3D 12)이라는 중간 표현이 되고, 드라이버의 백엔드가 파이프라인을 만들 때 실제 GPU ISA로 바꾼다. SPIR-V·DXIL이 PTX 자리, 드라이버 컴파일이 JIT 자리다. 백엔드가 하는 일(명령 선택·레지스터 할당·occupancy 균형)도 같다. API별 경로는 [[01_Shaders_And_Graphics_APIs]]에 있다.

## 다른 컴파일러 노트와의 접점

[[11-08_Compiler_Code_Generation]]은 IR·lowering·일반 최적화, [[11-09_Compiler_Dataflow_Dynamic_Kernels]]은 동적 shape·의존성·실행기 추상화를 다룬다. GPU compiler에서는 최종 PTX/SASS와 register·shared-memory 사용량, 정확한 target을 확인해야 한다. 소스 수준 FLOP 감소가 실제 명령·메모리 비용 감소와 같은지 검증한다.

## TODO(검증 필요)

- 작은 CUDA kernel의 PTX·cubin/SASS·register 수·spill을 동일 toolchain에서 비교한다.
- NVIDIA와 AMD 경로의 실제 중간 산출물을 확인한다. 이 노트의 설명을 compile 실측 결과로 간주하지 않는다.
