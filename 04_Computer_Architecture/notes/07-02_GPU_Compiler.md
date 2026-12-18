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

fat binary에는 여러 목표의 cubin과 PTX를 함께 넣을 수 있다. 실행 시 호환 cubin을 선택하거나 PTX를 JIT하여 목표 코드로 만들 수 있다. 첫 실행의 JIT 비용과 이후 실행시간을 분리한다.

## 회사별 GPU 컴파일러 경로
CUDA는 NVIDIA 전용이다. 회사마다 소스 언어·중간 표현·기계어가 다르고, 가장 크게 갈리는 점은 **어떤 형식으로 배포하고 마지막 변환을 누가 언제 하느냐**다.

| 회사 | 소스 언어 | 컴파일러 | 배포되는 중간 표현 | 기계어 | 실행 시 |
|---|---|---|---|---|---|
| NVIDIA | CUDA C++ | nvcc (NVVM, LLVM 기반) | PTX (가상 ISA) | SASS (cubin) | 맞는 cubin이 없으면 드라이버가 PTX를 JIT |
| AMD | HIP C++ (CUDA와 거의 같은 문법), OpenCL | ROCm의 clang / LLVM AMDGPU 백엔드 | 없음 — 대상 GPU(gfx 번호)마다 기계어를 미리 넣는다 | GCN·CDNA·RDNA ISA (code object) | 넣어 둔 gfx 대상이 아니면 실행할 수 없다 |
| Intel | SYCL (oneAPI DPC++), OpenCL | DPC++ (clang 기반) | SPIR-V | Xe ISA | 드라이버 안의 IGC가 SPIR-V를 JIT, 미리 컴파일(AOT)도 가능 |
| Apple | Metal Shading Language | Metal 컴파일러 (LLVM 기반) | AIR | Apple GPU 기계어 | 드라이버가 최종 변환 |
| 회사 무관 | OpenCL C, Vulkan 셰이더(GLSL·HLSL) | 각 프런트엔드 | SPIR-V | 각 회사 기계어 | 각 드라이버가 변환 |

<figure>
<svg viewBox="0 0 800 236" role="img" aria-label="NVIDIA·AMD·Intel·Apple과 회사 무관 표준의 GPU 컴파일 경로 비교 — 소스, 배포되는 중간 표현, 기계어">
<defs><marker id="gc1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<g font-size="9" letter-spacing="1" font-weight="700" fill="var(--sub)">
  <text x="170" y="22" text-anchor="middle">소스</text>
  <text x="350" y="22" text-anchor="middle">배포되는 중간 표현</text>
  <text x="535" y="22" text-anchor="middle">기계어</text>
  <text x="626" y="22">실행 시</text>
</g>
<g font-size="10" fill="var(--fg)">
  <text x="16" y="54" font-weight="700">NVIDIA</text>
  <text x="16" y="94" font-weight="700">AMD</text>
  <text x="16" y="134" font-weight="700">Intel</text>
  <text x="16" y="174" font-weight="700">Apple</text>
  <text x="16" y="214" font-weight="700">회사 무관</text>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="100" y="34" width="140" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="170" y="54">CUDA C++</text>
  <rect x="280" y="34" width="140" height="30" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="350" y="54">PTX (가상 ISA)</text>
  <rect x="460" y="34" width="150" height="30" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="535" y="54">SASS (cubin)</text>
  <rect x="100" y="74" width="140" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="170" y="94">HIP C++</text>
  <rect x="280" y="74" width="140" height="30" rx="5" fill="var(--inset)" stroke="var(--line-2)" stroke-dasharray="4 3"/><text x="350" y="94" fill="var(--sub)">LLVM IR (배포 안 함)</text>
  <rect x="460" y="74" width="150" height="30" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="535" y="94">GCN·CDNA·RDNA ISA</text>
  <rect x="100" y="114" width="140" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="170" y="134">SYCL (DPC++)</text>
  <rect x="280" y="114" width="140" height="30" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="350" y="134">SPIR-V</text>
  <rect x="460" y="114" width="150" height="30" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="535" y="134">Xe ISA</text>
  <rect x="100" y="154" width="140" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="170" y="174">Metal (MSL)</text>
  <rect x="280" y="154" width="140" height="30" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="350" y="174">AIR</text>
  <rect x="460" y="154" width="150" height="30" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="535" y="174">Apple GPU 기계어</text>
  <rect x="100" y="194" width="140" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="170" y="214">OpenCL · Vulkan</text>
  <rect x="280" y="194" width="140" height="30" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="350" y="214">SPIR-V</text>
  <rect x="460" y="194" width="150" height="30" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="535" y="214">각 회사 기계어</text>
</g>
<g stroke="var(--sub)" fill="none">
  <path d="M240 49 H276" marker-end="url(#gc1)"/><path d="M420 49 H456" marker-end="url(#gc1)"/>
  <path d="M240 89 H276" marker-end="url(#gc1)"/><path d="M420 89 H456" marker-end="url(#gc1)"/>
  <path d="M240 129 H276" marker-end="url(#gc1)"/><path d="M420 129 H456" marker-end="url(#gc1)"/>
  <path d="M240 169 H276" marker-end="url(#gc1)"/><path d="M420 169 H456" marker-end="url(#gc1)"/>
  <path d="M240 209 H276" marker-end="url(#gc1)"/><path d="M420 209 H456" marker-end="url(#gc1)"/>
</g>
<g font-size="9" fill="var(--sub)">
  <text x="626" y="53">드라이버가 PTX를 JIT</text>
  <text x="626" y="93">gfx 대상별로 미리 컴파일</text>
  <text x="626" y="133">IGC가 JIT (AOT도 가능)</text>
  <text x="626" y="173">드라이버가 최종 변환</text>
  <text x="626" y="213">표준 중간 표현</text>
</g>
</svg>
<figcaption class="figcap">그림 — 회사별 GPU 컴파일 경로. 색칠한 가운데 칸이 배포되는 이식 가능한 중간 표현이고, AMD는 이 칸 없이 대상 GPU별 기계어를 미리 만들어 넣는다</figcaption>
</figure>

**회사 사이를 잇는 층**
- **HIP**: CUDA와 문법이 거의 같아서 HIPIFY 도구로 CUDA 소스를 기계적으로 옮긴다. HIP 코드는 NVIDIA에서도 CUDA 경로로 컴파일된다. HIP가 AMD에서 PTX를 거친다고 쓰면 틀린다.
- **AMD의 대상 지정**: 기계어를 gfx 번호(예: CDNA3 = gfx942)마다 만들어야 해서, 새 GPU가 나오면 다시 컴파일해야 한다. 최근 LLVM에는 여러 세대를 한 번에 겨냥하는 generic 대상이 추가됐다.
- **Triton**: 파이썬으로 쓴 커널을 Triton IR → TritonGPU IR(MLIR) → LLVM IR로 내린 뒤, NVIDIA는 PTX로, AMD는 AMDGCN 기계어로 만든다. PyTorch의 `torch.compile`(Inductor)이 GPU용 커널을 Triton으로 생성한다.

## GPU가 아닌 AI 가속기의 컴파일러
Tenstorrent·TPU 같은 칩은 GPU가 아니라 **AI 가속기**다. 첫 화면 기준으로 NPU 층에 속한다. SIMT 스레드를 하드웨어가 스케줄하는 GPU와 달리, 타일을 어느 코어에 두고 데이터를 언제 옮길지를 컴파일러가 명시적으로 짜는 비중이 크다.

| 회사·칩 | 소프트웨어 | 특징 |
|---|---|---|
| Tenstorrent (Wormhole·Blackhole) | TT-Metalium(저수준), TT-MLIR(컴파일러), TT-Forge(PyTorch·JAX 연결) | Tensix 코어를 격자로 깔고, 코어마다 작은 RISC-V 코어 5개가 데이터 이동과 연산을 나눠 지휘한다. Metalium에서는 읽기·연산·쓰기 커널을 따로 짠다 |
| Google TPU | XLA | 연산 그래프(HLO)를 받아 TPU 명령으로 내린다 |
| AWS Trainium·Inferentia | Neuron 컴파일러 | 프레임워크 그래프를 Neuron 코어용으로 컴파일 |

가속기 하드웨어 자체는 AI 가속기 노트(NPU 층)에서 다룬다.

## 컴파일러가 정하는 것과 하드웨어가 정하는 것

컴파일러는 명령 선택·정적 스케줄·레지스터 할당·메모리 주소·동기화·tensor instruction을 결정한다. 응용과 실행기는 block 크기·grid·stream 등을 지정한다. 실행 중 어떤 준비된 warp를 issue할지는 주로 하드웨어 스케줄러의 책임이다. compiler가 모든 warp의 정확한 실행 시점을 고정하는 모델은 아니다.

레지스터를 많이 쓰면 spill을 줄일 수 있지만 resident warp가 줄 수 있다. 레지스터를 강제로 제한해 occupancy를 높여도 local memory spill 때문에 느려질 수 있다. coalescing·shared-memory bank conflict·dependency chain을 함께 본다. [[07-01_GPU_Architecture]]의 자원 제한과 연결된다.

## 텐서 layout과 코드생성

논리 tensor index는 register·lane·warp·shared-memory 위치로 배치된다. layout을 바꾸면 register 이동, warp shuffle, shared-memory 왕복 등의 비용이 생긴다. tensor 명령이 요구하는 tile·정렬·operand 형식에도 맞춰야 한다.

[Linear Layouts](/arch/papers/doc/Reading_List_By_Domain#paper-5b93373ca9f56c4b)는 layout을 $\mathbb F_2$ 위 선형 변환으로 표현해 변환 코드를 체계화하는 연구다. 모든 tensor 연산의 수치 계산을 이진 선형대수로 바꾼다는 뜻은 아니다. [GPU 계보 7](/arch/papers/02_GPU).

## 다른 컴파일러 노트와의 접점

[[11-08_Compiler_Code_Generation]]은 IR·lowering·일반 최적화, [[11-09_Compiler_Dataflow_Dynamic_Kernels]]은 동적 shape·의존성·실행기 추상화를 다룬다. GPU compiler에서는 최종 PTX/SASS와 register·shared-memory 사용량, 정확한 target을 확인해야 한다. 소스 수준 FLOP 감소가 실제 명령·메모리 비용 감소와 같은지 검증한다.

## TODO(검증 필요)

- 작은 CUDA kernel의 PTX·cubin/SASS·register 수·spill을 동일 toolchain에서 비교한다.
- NVIDIA와 AMD 경로의 실제 중간 산출물을 확인한다. 이 노트의 설명을 compile 실측 결과로 간주하지 않는다.
