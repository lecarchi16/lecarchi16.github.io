---
id: 07-06_Tensor_Core_Design
title: GPU 코어 설계 II — 텐서코어
type: concept
domain: [processor]
status: draft
related: ["07-05_CUDA_Core_Design", "07-01_GPU_Architecture", "08-02_AI_Accelerators", "10-03_Low_Precision_Formats", "01-04_Digital_Building_Blocks"]
source: ["Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/GPU/NVIDIA_Volta_V100_whitepaper.pdf", "Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/GPU/NVIDIA_Ampere_A100_whitepaper.pdf", "Study/CS/Computer_Architecture/_Datasheets/nvidia-h100-tensor-core-hopper-whitepaper.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2018_Raihan_Modeling_Deep_Learning.pdf"]
---

# GPU 코어 설계 II — 텐서코어
[[07-05_CUDA_Core_Design]]의 FP32 레인 옆에 붙은 행렬 곱-누산(MMA) 전용 유닛이다. 같은 processing block의 레지스터 파일을 쓰면서, FMA 한 개가 아니라 작은 행렬곱 하나를 한 사이클에 끝낸다.

## 텐서코어가 하는 연산
- Volta 텐서코어 하나는 매 사이클 $4 \times 4$ 행렬 연산 $D = A \times B + C$를 한다.
	- $A$, $B$: FP16
	- $C$, $D$: FP16 또는 FP32
- 출력 원소 하나는 $d_{ij} = c_{ij} + \sum_{k=0}^{3} a_{ik} b_{kj}$다. 곱 4개와 덧셈이 필요하다.
- 출력 16개 × 곱 4개 = **FMA 64개/사이클**이다.
- FP16 곱은 정밀도를 잃지 않는 전체 폭으로 만들고, FP32 덧셈으로 다른 곱들과 누산한다(mixed precision).

### 처리량 계산 — V100
| 항목 | FP32 코어 | 텐서코어 |
|---|---|---|
| SM당 유닛 | 64 | 8 |
| 유닛당 FMA/사이클 | 1 | 64 |
| SM당 FMA/사이클 | 64 | 512 |
| GPU 전체(80 SM, 1530 MHz) | 5120 × 2 × 1.53 G = 15.7 TFLOPS | 640 × 64 × 2 × 1.53 G = 125 TFLOPS |

- FMA 하나 = FLOP 2개(곱 1 + 합 1)로 센다.
- 같은 칩에서 행렬곱만 8배 빠르다. 이 차이가 어디서 오는지가 아래 두 절이다.

## 왜 싸게 빠른가 ① — 곱셈기가 작다
- $n$비트 배열 곱셈기는 부분곱 AND 게이트 $n^2$개와 가산기 $n-1$줄이다([[01-04_Digital_Building_Blocks]]).
- 가수 폭(숨은 1 포함):

| 형식 | 가수 폭 | 곱셈기 규모 $\propto n^2$ | FP32 대비 |
|---|---|---|---|
| FP32 | 24 | 576 | 1 |
| TF32 | 11 | 121 | 0.21 |
| FP16 | 11 | 121 | 0.21 |
| BF16 | 8 | 64 | 0.11 |
| FP8 E4M3 | 4 | 16 | 0.03 |

- FP16 곱셈기 5개 가까이가 FP32 곱셈기 하나 면적에 들어간다. 정밀도를 낮추면 같은 면적에 곱셈기를 더 넣을 수 있다. 세대마다 저정밀 형식이 추가된 이유다([[10-03_Low_Precision_Formats]]).
- 누산은 FP32로 남긴다. 덧셈 횟수가 많아 반올림 오차가 쌓이는 쪽이 누산이기 때문이다.

## 왜 싸게 빠른가 ② — 피연산자를 다시 쓴다
- FP32 FMA 1개: 레지스터에서 3개(a, b, c)를 읽어 연산 1번이다. 연산당 읽기 3개.
- $4 \times 4 \times 4$ MMA 1개: $A$ 16개 + $B$ 16개 + $C$ 16개 = 48개를 읽어 FMA 64번이다. 연산당 읽기 0.75개.
	- $A$의 원소 하나는 $B$의 열 4개와 곱해지고, $B$의 원소 하나는 $A$의 행 4개와 곱해진다. 한 번 읽은 값을 유닛 안 배선으로 4번 쓴다.
- 일반화: $m \times n \times k$ MMA는 FMA $mnk$번에 읽기 $mk + kn + mn$개다.

| MMA 모양 | FMA | 읽기 | FMA / 읽기 |
|---|---|---|---|
| 1 × 1 × 1 (FMA) | 1 | 3 | 0.33 |
| 4 × 4 × 4 (Volta) | 64 | 48 | 1.33 |
| 8 × 4 × 8 (A100) | 256 | 128 | 2.0 |
| 16 × 8 × 16 | 2,048 | 512 | 4.0 |

- 전력의 큰 몫이 연산이 아니라 피연산자 이동(레지스터 파일 읽기·배선)이다. 모양이 클수록 같은 연산을 더 적은 이동으로 한다. 이것이 행렬 연산을 전용 유닛으로 뺀 이유이고, NPU의 systolic array([[08-02_AI_Accelerators]])도 같은 원리다.

## 내부 구조 — 4원소 내적 단위 16개
- Raihan 외(2019)는 Volta를 microbenchmark로 분석해 다음 구조를 제시했다.
	- 텐서코어 하나 = **4원소 내적(FEDP, four-element dot product) 단위 16개**
	- FEDP 하나 = FP16 곱셈기 4개 + FP32 덧셈 트리 + 누산기
	- 파이프라인 4단: 1단에서 곱 4개를 병렬로, 나머지 3단에서 덧셈
- 16개 FEDP가 출력 $4 \times 4$의 원소 하나씩을 맡아 한 사이클에 $4 \times 4 \times 4$를 끝낸다.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="텐서코어 구조: 4×4 출력마다 4원소 내적 단위가 하나씩 있고, 내적 단위는 곱셈기 4개와 덧셈 트리와 누산기로 이루어진다">
<defs><marker id="tc1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="330" height="268" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="366" y="16" width="418" height="268" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)"><text x="28" y="36">텐서코어 1개 = FEDP 16개</text><text x="378" y="36">FEDP 1개 — 출력 원소 d_ij 하나</text></g>
<g fill="var(--accent-soft)" stroke="var(--accent)">
<rect x="56" y="58" width="56" height="44" rx="4"/><rect x="122" y="58" width="56" height="44" rx="4"/><rect x="188" y="58" width="56" height="44" rx="4"/><rect x="254" y="58" width="56" height="44" rx="4"/>
<rect x="56" y="110" width="56" height="44" rx="4"/><rect x="122" y="110" width="56" height="44" rx="4"/><rect x="188" y="110" width="56" height="44" rx="4"/><rect x="254" y="110" width="56" height="44" rx="4"/>
<rect x="56" y="162" width="56" height="44" rx="4"/><rect x="122" y="162" width="56" height="44" rx="4"/><rect x="188" y="162" width="56" height="44" rx="4"/><rect x="254" y="162" width="56" height="44" rx="4"/>
<rect x="56" y="214" width="56" height="44" rx="4"/><rect x="122" y="214" width="56" height="44" rx="4"/><rect x="188" y="214" width="56" height="44" rx="4"/><rect x="254" y="214" width="56" height="44" rx="4"/>
</g>
<g font-size="10" fill="var(--fg)" text-anchor="middle">
<text x="84" y="84">d00</text><text x="150" y="84">d01</text><text x="216" y="84">d02</text><text x="282" y="84">d03</text>
<text x="84" y="136">d10</text><text x="150" y="136">d11</text><text x="216" y="136">d12</text><text x="282" y="136">d13</text>
<text x="84" y="188">d20</text><text x="150" y="188">d21</text><text x="216" y="188">d22</text><text x="282" y="188">d23</text>
<text x="84" y="240">d30</text><text x="150" y="240">d31</text><text x="216" y="240">d32</text><text x="282" y="240">d33</text>
</g>
<g font-size="9" fill="var(--sub)" text-anchor="middle"><text x="34" y="84">A행0</text><text x="34" y="136">A행1</text><text x="34" y="188">A행2</text><text x="34" y="240">A행3</text></g>
<g font-size="10" fill="var(--fg)" text-anchor="middle">
<rect x="390" y="56" width="80" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="430" y="75">a_i0 × b_0j</text>
<rect x="490" y="56" width="80" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="530" y="75">a_i1 × b_1j</text>
<rect x="590" y="56" width="80" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="630" y="75">a_i2 × b_2j</text>
<rect x="690" y="56" width="80" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="730" y="75">a_i3 × b_3j</text>
<rect x="440" y="120" width="80" height="30" rx="4" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="480" y="139">+</text>
<rect x="640" y="120" width="80" height="30" rx="4" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="680" y="139">+</text>
<rect x="540" y="176" width="80" height="30" rx="4" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="580" y="195">+</text>
<rect x="540" y="232" width="80" height="30" rx="4" fill="var(--mem)" fill-opacity="0.2" stroke="var(--mem)"/><text x="580" y="251">+ c_ij → d_ij</text>
</g>
<g fill="none" stroke="var(--sub)">
<path d="M430 86 V103 H470 V120" marker-end="url(#tc1)"/><path d="M530 86 V103 H490 V120" marker-end="url(#tc1)"/>
<path d="M630 86 V103 H670 V120" marker-end="url(#tc1)"/><path d="M730 86 V103 H690 V120" marker-end="url(#tc1)"/>
<path d="M480 150 V163 H570 V176" marker-end="url(#tc1)"/><path d="M680 150 V163 H590 V176" marker-end="url(#tc1)"/>
<path d="M580 206 V232" marker-end="url(#tc1)"/>
</g>
<g font-size="9" fill="var(--sub)"><text x="378" y="50">1단 곱 4개(FP16)</text><text x="378" y="200">2~3단 덧셈</text><text x="378" y="256">4단 누산(FP32)</text></g>
</svg>
<figcaption class="figcap">그림 — Volta 텐서코어 구조(Raihan 외 2019의 제안). 왼쪽 칸 하나가 오른쪽의 4원소 내적 단위 하나다. 같은 행의 칸들은 A의 같은 행을, 같은 열의 칸들은 B의 같은 열을 받는다.</figcaption>
</figure>

### 워프가 텐서코어를 쓰는 방식
- 프로그래머는 워프 단위 명령으로 쓴다. CUDA `wmma::mma_sync`(PTX `wmma.mma`, `mma.sync`)가 워프 전체로 $16 \times 16 \times 16$ 같은 큰 타일을 계산한다.
- Volta SASS에서는 이것이 `HMMA` 명령 여러 개로 풀린다. 피연산자는 각 스레드의 레지스터에 흩어진 행렬 조각(fragment)이다.
- 스레드 4개를 threadgroup이라 하고, 워프에는 8개가 있다. threadgroup 둘이 짝(octet)을 지어 출력의 $8 \times 8$ 부분을 함께 맡는다. 워프 하나에 octet 4개다.
- 워프 전체의 `HMMA` 하나는 사이클당 FEDP 32개 분량의 일을 낸다. 텐서코어 하나는 16개라, processing block마다 텐서코어가 2개 있어야 최대 처리량이 나온다. 위 V100 구성표의 "block당 2개"와 맞는다.

## Verilog — INT8 4원소 내적과 4×4×4 MMA
FP16 곱셈기 대신 INT8 곱셈기로 같은 구조를 만든다(Turing 이후 텐서코어의 INT8 모드에 해당). 출력 16개마다 `dp4` 하나를 두어 한 번에 $D = A \times B + C$를 낸다.

```verilog
// 4원소 내적 단위: 곱 4개를 병렬로 만들고 덧셈 트리로 줄여 누산값에 더한다
module dp4 (
	input  wire signed [7:0]  a0, a1, a2, a3, b0, b1, b2, b3,
	input  wire signed [31:0] acc,
	output wire signed [31:0] out
);
	wire signed [15:0] p0 = a0 * b0, p1 = a1 * b1, p2 = a2 * b2, p3 = a3 * b3;
	wire signed [16:0] s01 = p0 + p1, s23 = p2 + p3;
	assign out = acc + (s01 + s23);
endmodule

// 4×4×4 MMA: 출력 원소 16개마다 dp4 하나 → D = A×B + C를 한 번에
module mma4 (
	input  wire [8*16-1:0]  A,   // 행 우선, A[i][k] = A[8*(4*i+k) +: 8]
	input  wire [8*16-1:0]  B,   // 행 우선, B[k][j] = B[8*(4*k+j) +: 8]
	input  wire [32*16-1:0] C,
	output wire [32*16-1:0] D
);
	genvar i, j;
	generate
		for (i = 0; i < 4; i = i + 1) begin : row
			for (j = 0; j < 4; j = j + 1) begin : col
				dp4 u (
					.a0(A[8*(4*i+0) +: 8]), .a1(A[8*(4*i+1) +: 8]), .a2(A[8*(4*i+2) +: 8]), .a3(A[8*(4*i+3) +: 8]),
					.b0(B[8*(4*0+j) +: 8]), .b1(B[8*(4*1+j) +: 8]), .b2(B[8*(4*2+j) +: 8]), .b3(B[8*(4*3+j) +: 8]),
					.acc(C[32*(4*i+j) +: 32]), .out(D[32*(4*i+j) +: 32]));
			end
		end
	endgenerate
endmodule
```
- 무작위 행렬 20,000쌍에서 출력 16개 모두가 소프트웨어 3중 루프 결과와 같았다.
- 곱 결과는 16비트, 둘을 더하면 17비트, 넷을 더하면 18비트다. 누산기를 32비트로 두는 이유는 $k$ 방향으로 수천 번 더해도 넘치지 않게 하기 위해서다.
- 실제 칩은 이 조합 회로 사이에 파이프라인 레지스터를 넣어 4단으로 나눈다([[01-03_Sequential_Logic]]의 타이밍 계산).

## 세대별 변화
| 세대 | 텐서코어 | 주요 변화 |
|---|---|---|
| Volta V100 (2017) | SM당 8개, 개당 FP16 FMA 64개/사이클 ($4 \times 4 \times 4$) | 첫 텐서코어, FP16 입력 + FP32 누산 |
| Turing (2018) | SM당 8개 | INT8·INT4 모드 추가 |
| Ampere A100 (2020) | SM당 4개, 개당 256개/사이클 ($8 \times 4 \times 8$) | TF32·BF16·FP64, 2:4 구조적 희소성, 전역→shared 비동기 복사 |
| Hopper H100 (2022) | SM당 4개, SM당 처리량 A100의 2배(같은 클록 기준) | FP8, TMA, 피연산자 전달 전력 최대 30% 절감 |

- A100: SM당 유닛 수는 8 → 4로 반, 유닛 하나는 64 → 256 FMA로 4배 → SM당 512 → 1,024 FMA로 2배다. 유닛을 키우면 위 재사용 표처럼 읽기당 연산이 1.33 → 2.0으로 는다.
- A100 전체 계산: 텐서코어 432개 × 256 FMA × 2 FLOP × 1.41 GHz = 312 TFLOPS(FP16 dense).
- 더 이후 세대(Blackwell 등)의 정밀도 변화는 [[07-01_GPU_Architecture]]의 세대 표에 있다.

### 2:4 구조적 희소성
- 가중치 4개 묶음마다 0이 아닌 값을 최대 2개만 남긴다. 남긴 값 2개와 각각의 위치(2비트 인덱스)를 저장한다.
- 하드웨어는 인덱스로 입력 활성값 4개 중 짝이 되는 2개를 MUX로 골라([[01-02_Combinational_Logic]]의 4:1 MUX) 곱한다. 곱셈 횟수가 반이라 같은 유닛으로 처리량 2배다.
- 저장 계산 예(FP16 가중치 4개 묶음):
	- 원래: 4 × 16 = 64비트
	- 희소: 값 2 × 16 + 인덱스 2 × 2 = 36비트 → 56%

## 텐서코어를 먹이는 문제
- 텐서코어가 빨라질수록 병목은 데이터 공급이다.
- 계산 예 — A100 SM 하나가 FP16 FMA 1,024개/사이클을 낸다.
	- $16 \times 8 \times 16$ 조각으로 보면 FMA 2,048개에 읽기 512개 → 사이클당 256개 원소다. 원소를 모두 FP16(2바이트)으로 잡으면 **512바이트/사이클**을 레지스터에서 공급해야 한다(FP32 누산값까지 따지면 더 크다).
	- 같은 데이터를 전역 메모리에서 매번 가져오면 108 SM × 512 B × 1.41 GHz ≈ 78 TB/s가 필요하다. HBM은 그 수십분의 1이다.
	- 그래서 타일을 shared memory에 올려 여러 번 재사용하고([[07-01_GPU_Architecture]]의 타일링), 다음 타일을 미리 가져온다.
- 세대별 대응:
	- A100 비동기 복사: 전역 메모리 → shared memory를 레지스터 파일을 거치지 않고 옮긴다. 레지스터 대역폭과 전력을 아끼고, 복사 중에 계산을 겹친다.
	- H100 TMA: 다차원 타일 복사를 전용 유닛이 맡아, 소수 스레드만으로 메모리 대역폭을 다 쓴다.

## 다른 설계와 연결
- [[07-05_CUDA_Core_Design]] — 같은 레지스터 파일·스케줄러를 쓰는 FP32 레인. 텐서코어가 MMA를 하는 동안 CUDA 코어는 활성 함수·스케일링 같은 원소별 연산을 한다.
- [[08-02_AI_Accelerators]] — NPU의 systolic array는 같은 재사용 원리를 더 큰 배열(예: $128 \times 128$)로 키우고, 데이터를 이웃 PE로 흘려 레지스터 파일 읽기 자체를 없앤다.
- [[10-03_Low_Precision_Formats]] — 곱셈기 크기 표의 FP8·FP4 형식과 스케일링.
- [[07-02_GPU_Compiler]] — `wmma`/`mma` 명령, Vulkan cooperative matrix, Triton이 텐서코어 명령을 만드는 경로.

## 출처
- NVIDIA, *Tesla V100 GPU Architecture* 백서(WP-08608-001 v1.1) — 텐서코어 $4 \times 4$ $D = A \times B + C$, FP16 입력·FP32 누산, 개당 FMA 64개/사이클, SM당 8개·block당 2개, 640개·125 TFLOPS
- NVIDIA, *NVIDIA A100 Tensor Core GPU Architecture* 백서 — 개당 256 FMA/사이클($8 \times 4 \times 8$), SM당 4개, 432개·312 TFLOPS, 2:4 희소성, 비동기 복사
- NVIDIA, *H100 Tensor Core GPU Architecture* 백서 — SM당 처리량 2배(같은 클록), FP8, TMA, 피연산자 전달 전력 절감
- Raihan, Goli, Aamodt, "Modeling Deep Learning Accelerator Enabled GPUs", IEEE, 2019 — threadgroup·octet, `HMMA` 분석, FEDP 16개·4단 파이프라인 구조
- NVIDIA, *CUDA C++ Programming Guide* — Warp Matrix Functions(`wmma`)
- NVIDIA, *PTX ISA* — `wmma`, `mma` 명령

## TODO(검증 필요)
- `dp4`를 FP16 곱셈 + FP32 덧셈으로 바꾸고, 덧셈 순서(트리 대 순차)에 따라 결과 비트가 달라지는지 확인한다.
- `mma4` 사이에 파이프라인 레지스터를 넣어 4단으로 나눈 뒤, 합성 도구로 단마다 지연을 잰다.
- 실제 GPU에서 `mma.sync` 처리량을 워프 수별로 재 block당 텐서코어 2개 가설을 확인한다.
