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

## 누가 무엇을 설치하나 — 컴파일러는 드라이버 안에 있다
일반 사용자는 컴파일러를 설치하지 않는다. **GPU 드라이버를 설치하면 마지막 단계 컴파일러(PTX·SPIR-V → SASS)가 그 안에 라이브러리로 들어 있다.** 컴파일러를 따로 설치하는 사람은 앱을 만드는 개발자뿐이고, 개발자가 만든 앱 안에는 PTX·SPIR-V·SASS가 이미 들어 있다.

| 층 | 어디서 실행되나 | 누가 설치하나 | 들어 있는 것 (NVIDIA 예) |
|---|---|---|---|
| 개발 도구 (CUDA Toolkit, Vulkan SDK) | 개발자 PC의 CPU | 개발자만 | `nvcc`·`ptxas`, `glslc`, 디버거·프로파일러 |
| 사용자 모드 드라이버 | 사용자 PC의 CPU, 앱 프로세스 안 | 모든 사용자 (GPU 드라이버 설치에 포함) | CUDA 드라이버 API, Vulkan 구현, **PTX·SPIR-V → SASS 컴파일러**. Linux에서는 `libcuda.so`, `libnvidia-ptxjitcompiler.so`, `libnvidia-glvkspirv.so`, Windows에서는 `nvcuda.dll`, `nvoglv64.dll` |
| 커널 모드 드라이버 | CPU, OS 커널 안 | 같은 드라이버 설치에 포함 | GPU 메모리·페이지 테이블 관리, 명령 채널(GPFIFO) 생성, 인터럽트 처리, 펌웨어 올리기. Linux `nvidia.ko`, Windows `nvlddmkm.sys` |
| GPU 펌웨어 | GPU 안의 마이크로컨트롤러 (Turing부터 RISC-V 코어인 GSP) | 드라이버 패키지에 들어 있다가 부팅 때 GPU에 올라감 | 초기화, 전원·클록 관리, 일부 자원 관리. **컴파일은 하지 않는다** |
| GPU 하드웨어 | SM·캐시·메모리 컨트롤러 | — | SASS를 실행만 한다 |

- AMD·Intel도 구조가 같다. AMD는 Vulkan 드라이버 안 컴파일러(Linux의 Mesa RADV는 ACO), 커널 드라이버 `amdgpu`, GPU 쪽 명령 처리기 펌웨어(CP·MES)가 있다. Intel은 드라이버 안 IGC 컴파일러와 GuC 펌웨어가 있다.
- 즉 컴파일러는 GPU 칩 위에서 돌지 않는다. **CPU에서 도는 드라이버 라이브러리**가 컴파일하고, 결과(SASS)를 VRAM에 복사해 둔다.

**칩 자체가 번역을 하는 경우**
- **x86 CPU의 디코더**: x86 명령을 내부 µop로 쪼갠다. 컴파일러는 아니고, 명령 하나씩 하드웨어로 번역한다.
- **Transmeta Crusoe(2000), NVIDIA Denver(2014)**: 칩에 딸린 펌웨어가 x86 또는 ARM 코드를 실행 중에 칩 고유 명령으로 다시 컴파일했다(code morphing, dynamic code optimization). "하드웨어에 컴파일러가 들어 있는" 드문 예이고, GPU는 이 방식을 쓰지 않는다.

### 설치부터 실행까지 하드웨어에서 일어나는 순서
1. **드라이버 설치**: 커널 모드 드라이버, 사용자 모드 드라이버 라이브러리, GPU 펌웨어 파일이 디스크에 깔린다. Vulkan 드라이버는 Vulkan 로더가 찾을 수 있게 자기 위치를 매니페스트(JSON 파일·레지스트리)에 등록한다.
2. **부팅**: OS가 PCIe 장치를 하나씩 열거하며 vendor ID(NVIDIA = `0x10DE`)와 device ID로 GPU를 찾고, 맞는 커널 모드 드라이버를 올린다.
3. **GPU 초기화**: 커널 드라이버가 GPU의 BAR(장치 레지스터 창, VRAM 창)를 CPU 주소 공간에 매핑한다. 펌웨어를 GSP에 올려 GPU를 깨우고, GPU용 페이지 테이블을 만든다.
4. **앱 시작**: CUDA 앱은 CUDA 런타임이 `libcuda`(`nvcuda.dll`)를 불러온다. Vulkan 앱은 Vulkan 로더(`vulkan-1`)가 매니페스트에서 NVIDIA 구현을 찾아 불러온다.
5. **자원 받기**: 사용자 모드 드라이버가 커널 드라이버에 GPU 컨텍스트, VRAM, 명령 채널을 요청한다. 커널 드라이버가 GPU 페이지 테이블과 GPFIFO를 만들어 준다.
6. **최종 컴파일**: 앱에 든 PTX·SPIR-V를 사용자 모드 드라이버 안 컴파일러가 SASS로 바꿔 VRAM에 복사한다. 맞는 SASS가 이미 앱에 있거나 캐시에 있으면 건너뛴다.
7. **실행**: 아래 ③(명령 스트림 → doorbell)과 ④(호스트 인터페이스 → 작업 분배기 → SM)로 이어진다.

## CUDA와 Vulkan — 설치한 컴파일러에서 GPU 하드웨어까지
앱을 만드는 쪽에서 보면 Vulkan도 CUDA처럼 **개발자가 컴파일러를 설치해 빌드하는 경로**다. 두 경로 모두 같은 4단계를 거친다.
1. 빌드할 때 개발자가 설치한 컴파일러가 중간 표현을 만든다.
2. 실행할 때 드라이버 안의 컴파일러가 GPU 기계어(NVIDIA는 SASS)로 바꾼다.
3. CPU가 명령 스트림을 써서 GPU에 일을 넘긴다.
4. GPU 하드웨어가 그리드를 블록으로 쪼개 SM에서 실행한다.

1·2단계(언어·컴파일러·중간 표현)와 API 모양만 다르고, 3·4단계는 같은 하드웨어 경로다.

<figure>
<svg viewBox="0 0 800 292" role="img" aria-label="CUDA·Vulkan 프로그램이 빌드 시 컴파일러, 실행 시 드라이버 컴파일러, 명령 스트림을 거쳐 GPU 호스트 인터페이스·작업 분배기·SM으로 가는 경로">
<defs><marker id="gc2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="364" height="264" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="440" y="16" width="344" height="264" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)">
  <text x="28" y="36">CPU 쪽</text>
  <text x="452" y="36">GPU 하드웨어</text>
</g>
<g font-size="9.5" fill="var(--sub)">
  <text x="28" y="56">① 빌드할 때 — 개발자가 설치한 컴파일러</text>
  <text x="28" y="124">② 실행할 때 — 드라이버 안 컴파일러</text>
  <text x="28" y="192">③ 일 넘기기 — 명령 스트림</text>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="28" y="64" width="168" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="112" y="83">CUDA: nvcc → PTX + SASS</text>
  <rect x="204" y="64" width="164" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="286" y="83">Vulkan: glslc → SPIR-V</text>
  <rect x="28" y="132" width="340" height="30" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="198" y="151">PTX·SPIR-V → SASS, 레지스터 수 결정, 결과는 캐시</text>
  <rect x="28" y="200" width="340" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="198" y="219">pushbuffer: 프로그램 주소 · 버퍼 주소 · 그리드 크기</text>
</g>
<text x="28" y="256" font-size="9" fill="var(--sub)">launch·vkQueueSubmit 뒤 CPU는 기다리지 않고 돌아온다</text>
<g fill="none" stroke="var(--sub)">
  <path d="M198 94 V128" marker-end="url(#gc2)"/>
  <path d="M198 162 V196" marker-end="url(#gc2)"/>
  <path d="M368 215 H404 V70 H452" marker-end="url(#gc2)"/>
</g>
<text x="410" y="146" font-size="9" fill="var(--sub)">PCIe</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="456" y="56" width="312" height="30" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="612" y="75">호스트 인터페이스 — 명령 스트림을 DMA로 읽는다</text>
  <rect x="456" y="102" width="312" height="30" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="612" y="121">작업 분배기 — 그리드를 블록으로 쪼개 SM에 배정</text>
  <rect x="456" y="148" width="72" height="44" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="492" y="166" font-weight="700">SM 0</text><text x="492" y="181" font-size="9">블록 → warp</text>
  <rect x="536" y="148" width="72" height="44" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="572" y="166" font-weight="700">SM 1</text><text x="572" y="181" font-size="9">블록 → warp</text>
  <rect x="616" y="148" width="72" height="44" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="652" y="166" font-weight="700">SM 2</text><text x="652" y="181" font-size="9">블록 → warp</text>
  <rect x="696" y="148" width="72" height="44" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="732" y="166" font-weight="700">SM N</text><text x="732" y="181" font-size="9">블록 → warp</text>
  <rect x="456" y="208" width="312" height="26" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="612" y="225">L2 캐시</text>
  <rect x="456" y="242" width="312" height="26" rx="5" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/><text x="612" y="259">VRAM — SASS 코드 · 버퍼 · 명령 스트림</text>
</g>
<g fill="none" stroke="var(--sub)">
  <path d="M612 86 V98" marker-end="url(#gc2)"/>
  <path d="M492 132 V144" marker-end="url(#gc2)"/>
  <path d="M572 132 V144" marker-end="url(#gc2)"/>
  <path d="M652 132 V144" marker-end="url(#gc2)"/>
  <path d="M732 132 V144" marker-end="url(#gc2)"/>
</g>
</svg>
<figcaption class="figcap">그림 — 컴파일은 두 번(빌드 때 개발자가 설치한 컴파일러, 실행 때 사용자 PC의 드라이버) 일어나고, 일을 넘기는 것은 메모리에 쓴 명령 스트림이다. GPU 쪽 경로는 CUDA와 Vulkan이 같다</figcaption>
</figure>

**용어 대응**

| CUDA | Vulkan (compute) | NVIDIA 하드웨어 |
|---|---|---|
| 커널 | compute shader | SM에서 실행되는 SASS 프로그램 |
| thread | invocation | warp 안의 레인 하나 |
| warp (32) | subgroup | warp |
| thread block | workgroup | 한 SM에 올라가는 단위(CTA) |
| grid | dispatch (그룹 수 x·y·z) | 작업 분배기가 쪼개는 전체 |
| `__shared__` 변수 | `shared` 변수 | SM 안 shared memory |
| 전역 메모리 포인터 | storage buffer (descriptor로 연결) | VRAM |
| stream | queue + command buffer | 명령 스트림을 받는 채널 |

### ① 빌드할 때 — 개발자가 설치하는 컴파일러
- **CUDA**: CUDA Toolkit을 설치하면 `nvcc`가 생긴다.
	- `nvcc`는 `.cu` 파일을 host 코드와 device 코드로 나눈다. host 코드는 일반 C++ 컴파일러(GCC·MSVC)로 보낸다.
	- device 코드는 NVVM(LLVM 기반)이 PTX로 만들고, `ptxas`가 그 PTX를 대상 세대의 SASS(cubin)로 바꾼다. 둘을 fatbinary로 묶어 실행 파일 안에 넣는다.
	- 예: `nvcc -arch=sm_89 add.cu -o add`로 빌드하고, `cuobjdump -sass add`로 들어간 SASS를 본다.
- **Vulkan**: Vulkan SDK를 설치하면 `glslc`·`glslangValidator`·`spirv-dis`가 생긴다.
	- 셰이더 `add.comp`(GLSL)를 `glslc add.comp -o add.spv`로 SPIR-V로 만든다. SPIR-V는 32비트 word로 된 SSA 형식의 중간 표현이고, 아직 어떤 GPU의 기계어도 아니다. `spirv-dis add.spv`로 내용을 본다.
	- host 코드는 일반 C++ 컴파일러로 빌드하고 Vulkan 로더(`vulkan-1`)에 링크한다.

### ② 실행할 때 — 드라이버 안의 컴파일러
- **CUDA**: 프로그램이 처음 GPU를 쓸 때 fatbinary에서 지금 GPU 세대(SM 번호)에 맞는 cubin을 고른다. 맞는 것이 없으면 드라이버가 PTX를 JIT 컴파일하고 결과를 디스크 캐시에 둔다.
- **Vulkan**: `vkCreateShaderModule`에 SPIR-V를 넘기고 `vkCreateComputePipelines`를 부르면, 드라이버가 SPIR-V를 자기 내부 표현으로 바꿔 최적화·레지스터 할당을 하고 SASS를 만든다. 결과는 `VkPipelineCache`로 저장해 다음 실행에서 다시 쓴다.
- 두 경로 모두 이때 **스레드당 레지스터 수와 블록당 shared memory 크기**가 정해진다. 이 값이 한 SM에 동시에 올릴 수 있는 블록 수(occupancy)를 결정한다.
- 만든 SASS 코드는 VRAM에 올라간다.

### ③ 일 넘기기 — CPU가 GPU에 명령을 보내는 방법
- **CUDA**: `add<<<grid, block>>>(args)`는 `cuLaunchKernel` 호출이 된다.
- **Vulkan**: `vkCmdBindPipeline` · `vkCmdBindDescriptorSets` · `vkCmdDispatch(x, y, z)`를 command buffer에 기록하고 `vkQueueSubmit`으로 제출한다.
- 드라이버는 이것을 GPU가 읽는 **명령 스트림**(NVIDIA는 pushbuffer라 부른다)으로 바꿔 메모리에 쓴다. 어떤 SASS 프로그램을 쓸지, 인자와 버퍼 주소, 그리드·블록 크기가 들어간다.
- 그다음 명령 FIFO(GPFIFO)의 끝 위치를 갱신하고, GPU 레지스터에 "새 명령이 있다"는 값을 쓴다(doorbell). 이 레지스터 쓰기가 PCIe를 건너 GPU에 도착한다.
- CPU는 여기서 기다리지 않고 돌아온다(비동기). 끝날 때까지 기다리려면 `cudaDeviceSynchronize` · `vkWaitForFences`를 부른다.

### ④ GPU 하드웨어 안에서
1. **호스트 인터페이스**: 명령 스트림을 DMA로 읽어 해석한다. 어느 프로그램을, 어떤 크기의 그리드로 돌릴지 여기서 안다.
2. **작업 분배기**(NVIDIA 문서의 CUDA Work Distributor): 그리드를 블록(= workgroup) 단위로 쪼갠다. 레지스터·shared memory·warp 슬롯이 남는 SM에 블록을 하나씩 배정한다. 블록 하나는 한 SM 안에서만 실행된다.
3. **SM**:
	- 블록을 32스레드씩 warp로 나눈다.
	- 레지스터 파일에서 스레드마다 ②에서 정한 개수만큼 레지스터를 떼어 주고, 블록에는 shared memory를 떼어 준다.
	- 워프 스케줄러가 준비된 warp를 골라 VRAM에서 가져온 SASS 명령을 발행한다. SM 내부 구조는 [[07-01_GPU_Architecture]].
4. **메모리 접근**: 버퍼 읽기·쓰기는 L1 → L2 → VRAM(GDDR·HBM) 순서로 간다. Vulkan의 storage buffer도 CUDA의 전역 포인터와 같은 경로다.
5. **끝**: 모든 블록이 끝나면 완료 값(펜스·세마포어)을 메모리에 쓰고, 필요하면 인터럽트를 올린다. CPU의 대기 함수가 이 값을 보고 돌아온다.

### CUDA와 Vulkan이 실제로 갈리는 곳
- **라이브러리**: CUDA에는 cuBLAS·cuDNN·CUTLASS가 있다. Vulkan은 행렬곱 같은 커널을 직접 짜야 한다.
- **텐서코어**: CUDA는 WMMA·MMA 명령으로 바로 쓴다. Vulkan은 cooperative matrix 확장(`VK_KHR_cooperative_matrix`, NVIDIA의 `VK_NV_cooperative_matrix2`)으로만 쓴다.
- **메모리 표현**: CUDA는 포인터를 그대로 넘긴다. Vulkan은 버퍼를 descriptor로 셰이더에 연결한다(buffer device address 확장을 쓰면 포인터처럼 쓸 수 있다).
- **회사 범위**: CUDA는 NVIDIA 전용이고, Vulkan은 같은 SPIR-V로 AMD·Intel·모바일 GPU에서도 돈다.
- **NVIDIA 드라이버 없이**: Linux에서는 Mesa의 오픈소스 Vulkan 드라이버 NVK와 그 컴파일러 NAK가 SPIR-V에서 SASS를 직접 만든다. NVIDIA 독점 드라이버보다 기능·성능은 뒤처진다.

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

[Linear Layouts](/arch/papers/doc/Reading_List_By_Domain#paper-5b93373ca9f56c4b)는 layout을 $\mathbb F_2$ 위 선형 변환으로 표현해 변환 코드를 체계화하는 연구다. 모든 tensor 연산의 수치 계산을 이진 선형대수로 바꾼다는 뜻은 아니다.

## 다른 컴파일러 노트와의 접점

[[11-08_Compiler_Code_Generation]]은 IR·lowering·일반 최적화, [[11-09_Compiler_Dataflow_Dynamic_Kernels]]은 동적 shape·의존성·실행기 추상화를 다룬다. GPU compiler에서는 최종 PTX/SASS와 register·shared-memory 사용량, 정확한 target을 확인해야 한다. 소스 수준 FLOP 감소가 실제 명령·메모리 비용 감소와 같은지 검증한다.

## 출처
- NVIDIA, *CUDA C++ Programming Guide* — nvcc 컴파일 흐름, fatbinary와 PTX JIT ([NVCC 설명](https://docs.nvidia.com/cuda/cuda-programming-guide/02-basics/nvcc.html))
- NVIDIA, *Parallel Thread Execution ISA* — PTX 가상 ISA
- NVIDIA, *CUDA Binary Utilities* — `cuobjdump`·`nvdisasm`으로 SASS 보기
- NVIDIA, *Kepler GK110 Architecture Whitepaper*(2012) — Grid Management Unit과 CUDA Work Distributor
- NVIDIA, [open-gpu-doc](https://github.com/NVIDIA/open-gpu-doc) — 호스트 인터페이스, GPFIFO·pushbuffer 형식
- NVIDIA, *Linux Driver README* — 드라이버가 설치하는 구성 요소(`libcuda.so`, `libnvidia-ptxjitcompiler.so`, `libnvidia-glvkspirv.so`, `nvidia.ko`)
- NVIDIA, [open-gpu-kernel-modules](https://github.com/NVIDIA/open-gpu-kernel-modules) — 커널 모드 드라이버, GSP 펌웨어
- Khronos, *Vulkan Loader Interface* 문서 — 매니페스트(ICD JSON)로 드라이버를 찾는 방식
- Transmeta, Code Morphing Software(Dehnert 외, CGO 2003) · NVIDIA Denver(Boggs 외, IEEE Micro 2015)
- Khronos, *Vulkan 1.3 Specification* — Shaders, Pipelines(파이프라인 캐시), Command Buffers, Dispatching Commands, Synchronization
- Khronos, *SPIR-V Specification*
- LunarG Vulkan SDK, Google shaderc(`glslc`), Khronos glslang 문서
- AMD ROCm 문서 — HIP, AMDGPU 대상(gfx) 지정
- Intel oneAPI DPC++ 문서 — SYCL, SPIR-V, IGC
- Mesa 문서 — NVK 드라이버와 NAK 컴파일러
- Tenstorrent TT-Metalium·TT-MLIR 문서

## TODO(검증 필요)

- 작은 CUDA kernel의 PTX·cubin/SASS·register 수·spill을 동일 toolchain에서 비교한다.
- NVIDIA와 AMD 경로의 실제 중간 산출물을 확인한다. 이 노트의 설명을 compile 실측 결과로 간주하지 않는다.
