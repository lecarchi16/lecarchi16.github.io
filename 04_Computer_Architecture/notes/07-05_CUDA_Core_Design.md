---
id: 07-05_CUDA_Core_Design
title: GPU 코어 설계 I — CUDA 코어 · SFU · LD/ST · 레지스터 파일
type: concept
domain: [processor]
status: draft
related: ["07-01_GPU_Architecture", "07-06_Tensor_Core_Design", "01-04_Digital_Building_Blocks", "02-05_Computer_Arithmetic"]
source: ["Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/GPU/NVIDIA_Volta_V100_whitepaper.pdf", "Study/CS/Computer_Architecture/_Datasheets/nvidia-h100-tensor-core-hopper-whitepaper.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2018_Jia_Dissecting_NVIDIA_Volta.pdf"]
---

# GPU 코어 설계 I — CUDA 코어 · SFU · LD/ST · 레지스터 파일
[[07-01_GPU_Architecture]]의 SM을 한 단계 더 열어, 그 안의 실행 유닛을 [[01-04_Digital_Building_Blocks]]의 ALU·곱셈기와 [[02-05_Computer_Arithmetic]]의 부동소수점에서 이어 설계한다. 다음 편 [[07-06_Tensor_Core_Design]]은 같은 자리에 붙는 텐서코어다.

## SM 안의 실행 유닛 지도
- NVIDIA가 말하는 "CUDA 코어"는 **FP32 연산 레인 하나**다. CPU 코어처럼 명령을 가져오고 해석하는 단위가 아니다. 명령 인출·해석·스케줄은 그 위의 processing block(서브코어)이 한다.
- V100(GV100) SM은 processing block 4개로 나뉜다. block 하나에 들어 있는 것:

| 유닛 | 개수(block당) | 하는 일 |
|---|---|---|
| FP32 코어 | 16 | 단정밀도 덧셈·곱셈·FMA |
| INT32 코어 | 16 | 정수 덧셈·논리·시프트·곱셈 |
| FP64 코어 | 8 | 배정밀도 연산 |
| 텐서코어 | 2 | 행렬 곱-누산(MMA) |
| 워프 스케줄러·dispatch | 1·1 | 매 사이클 준비된 워프 하나의 명령 발행 |
| 레지스터 파일 | 64 KB | 그 block에 상주하는 워프 전원의 레지스터 |
| L0 명령 캐시 | 1 | block 전용 명령 캐시 |

- SM 전체로는 FP32 64개, 레지스터 256 KB(32비트 레지스터 65,536개), 최대 상주 워프 64개다. H100 SM은 FP32 코어가 128개로 두 배다.
- 전 세대(Pascal GP100)는 SM을 block 2개로 나눴고, block마다 FP32 32개·128 KB 레지스터 파일이었다. Volta는 block을 4개로 쪼개고 INT32를 FP32와 분리해, 정수 주소 계산과 실수 연산을 같은 사이클에 다른 워프에서 낼 수 있게 했다.

<figure>
<svg viewBox="0 0 800 330" role="img" aria-label="V100 processing block 하나의 구조: 워프 스케줄러와 dispatch가 레지스터 파일에서 피연산자를 읽어 FP32·INT32·FP64·텐서코어·SFU·LD/ST 유닛으로 보내고 결과를 다시 레지스터 파일에 쓴다">
<defs><marker id="cc1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="768" height="298" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="28" y="36" font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)">PROCESSING BLOCK (V100 SM의 1/4)</text>
<g font-size="11" fill="var(--fg)" text-anchor="middle">
<rect x="36" y="54" width="150" height="40" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="111" y="78">L0 명령 캐시</text>
<rect x="36" y="114" width="150" height="40" rx="5" fill="var(--card)" stroke="var(--accent)"/><text x="111" y="132">워프 스케줄러</text><text x="111" y="146" font-size="9" fill="var(--sub)">준비된 워프 1개 선택</text>
<rect x="36" y="174" width="150" height="40" rx="5" fill="var(--card)" stroke="var(--accent)"/><text x="111" y="198">dispatch</text>
<rect x="226" y="54" width="170" height="160" rx="5" fill="var(--mem)" fill-opacity="0.18" stroke="var(--mem)"/>
<text x="311" y="80">레지스터 파일 64 KB</text>
<text x="311" y="100" font-size="9" fill="var(--sub)">32비트 레지스터 16,384개</text>
<rect x="244" y="116" width="62" height="40" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="275" y="140" font-size="10">bank 0</text>
<rect x="316" y="116" width="62" height="40" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="347" y="140" font-size="10">bank 1</text>
<text x="311" y="180" font-size="9" fill="var(--sub)">bank = 레지스터 번호 mod 2</text>
<text x="311" y="196" font-size="9" fill="var(--sub)">폭 64비트, reuse cache</text>
<rect x="446" y="54" width="150" height="32" rx="4" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="521" y="74">FP32 × 16</text>
<rect x="446" y="94" width="150" height="32" rx="4" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="521" y="114">INT32 × 16</text>
<rect x="446" y="134" width="150" height="32" rx="4" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="521" y="154">FP64 × 8</text>
<rect x="446" y="174" width="150" height="32" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="521" y="194">텐서코어 × 2</text>
<rect x="616" y="54" width="150" height="32" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="691" y="74">SFU</text>
<rect x="616" y="94" width="150" height="32" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="691" y="114">LD/ST</text>
<text x="691" y="148" font-size="9" fill="var(--sub)">LD/ST → SM 공유</text>
<text x="691" y="162" font-size="9" fill="var(--sub)">L1 · shared memory</text>
</g>
<g fill="none" stroke="var(--sub)">
<path d="M111 94 V114" marker-end="url(#cc1)"/>
<path d="M111 154 V174" marker-end="url(#cc1)"/>
<path d="M186 194 H226" marker-end="url(#cc1)"/>
<path d="M396 134 H426 M426 70 V190 M426 70 H446 M426 110 H446 M426 150 H446 M426 190 H446" marker-end="url(#cc1)"/>
<path d="M426 70 V40 H606 V70 H616" marker-end="url(#cc1)"/>
<path d="M606 70 V110 H616" marker-end="url(#cc1)"/>
<path d="M521 206 V250 H311 V214" marker-end="url(#cc1)"/>
</g>
<text x="416" y="266" font-size="10" fill="var(--sub)" text-anchor="middle">결과 write-back</text>
<text x="400" y="298" font-size="10" fill="var(--sub)" text-anchor="middle">한 워프(32스레드) 명령 = 16레인에 두 번 나눠 실행 → 2사이클</text>
</svg>
<figcaption class="figcap">그림 — V100 processing block 하나. 스케줄러가 고른 워프의 명령이 레지스터 파일에서 피연산자를 읽어 해당 유닛으로 간다.</figcaption>
</figure>

## 워프 명령 하나가 실행되는 순서
1. **선택**: 워프 스케줄러가 상주 워프 중 다음 명령의 피연산자가 준비된 워프 하나를 고른다. 판단 근거는 scoreboard(쓰기 대기 중인 레지스터 표시)다.
2. **발행**: dispatch가 명령을 해당 유닛 종류로 보낸다. FP32 명령이면 FP32 레인 16개로 간다.
3. **피연산자 읽기**: 스레드 32개 × 피연산자 3개(FMA라면 a, b, c)를 레지스터 파일에서 읽는다. 32비트 × 32스레드 = 128바이트가 피연산자 하나다.
4. **실행**: 16레인이 32스레드를 두 번에 나눠 처리한다. 그래서 FP32 명령 하나가 유닛을 2사이클 점유한다.
5. **write-back**: 결과를 목적 레지스터에 쓰고 scoreboard를 푼다. 이 레지스터를 기다리던 다음 명령이 그때부터 발행 후보가 된다.
6. **꺼진 스레드**: 분기 발산으로 마스크가 0인 스레드는 레인을 거치지만 결과를 쓰지 않는다. 아래 Verilog의 `mask`가 이 동작이다.

### 지연 숨기기 계산
- Volta에서 대부분의 정수·FP32 명령의 의존 지연은 4사이클이다. Pascal은 6사이클이었다.
- 워프 1개가 의존 명령만 연달아 낸다면:
	- 0사이클에 발행 → 유닛 2사이클 점유 → 4사이클 뒤에야 다음 명령 발행
	- 레인 사용률 = 2 / 4 = 50%
- 같은 스케줄러에 독립 워프 2개가 있으면 번갈아 발행해 4사이클 중 4사이클을 채운다. 레인 사용률 100%.
- L1 hit 지연 평균 28사이클(Volta 측정값)을 숨기려면 워프 하나가 로드 결과를 기다리는 동안 다른 워프들이 28 / 2 = 14개 명령을 채워야 한다. 워프 수로 채우든, 한 워프 안의 독립 명령(ILP)으로 채우든 합이 14다.

### 레지스터 수와 상주 워프 수
- block 레지스터 16,384개를 상주 워프들이 나눠 쓴다. 스레드당 레지스터 $R$개를 쓰면 워프 하나가 $32R$개를 차지한다.

| 스레드당 레지스터 | 워프당 | block당 상주 워프 | SM당 상주 워프 |
|---|---|---|---|
| 32 | 1,024 | 16 | 64(최대치) |
| 64 | 2,048 | 8 | 32 |
| 128 | 4,096 | 4 | 16 |
| 255 | 8,160 | 2 | 8 |

- 레지스터를 많이 쓰는 커널은 상주 워프가 줄어 위 지연 숨기기 여유가 준다. 컴파일러가 레지스터 수와 occupancy를 맞바꾸는 이유다([[07-02_GPU_Compiler]]).
- Volta 레지스터 파일은 64비트 폭 bank 2개이고, 레지스터 번호를 2로 나눈 나머지가 bank다. 한 명령의 피연산자 둘이 같은 bank에 있으면 한 사이클에 다 못 읽어 지연이 생긴다(bank conflict). SASS 명령의 reuse 플래그는 방금 읽은 값을 작은 operand reuse cache에 남겨 다시 읽지 않게 한다.

## FP32 코어 — FMA 데이터패스
CUDA 코어의 주 명령은 FMA(fused multiply-add) $d = a \times b + c$다. 곱과 합을 따로 반올림하지 않고 마지막에 **한 번만** 반올림한다.

### 단계
1. **분해**: 부호·지수·가수로 나누고 가수에 숨은 1을 붙인다(24비트).
2. **가수 곱셈**: 24 × 24비트 곱 → 48비트. [[01-04_Digital_Building_Blocks]]의 부분곱 생성 + Wallace/Dadda 트리가 그대로 들어간다. 부분곱 24개, AND 게이트 $24^2$ = 576개 규모다.
3. **지수 계산·정렬**: 곱의 지수 $e_a + e_b - 127$과 $e_c$를 비교해 작은 쪽 가수를 지수 차만큼 오른쪽으로 민다. FMA는 곱을 반올림하지 않으므로 48비트 곱 전체와 정렬된 $c$를 더한다.
4. **덧셈**: 곱의 carry-save 형태 두 줄과 정렬된 $c$를 3입력 carry-save 가산기로 두 줄로 줄인 뒤 빠른 가산기 하나로 더한다.
5. **정규화**: 결과 맨 앞 1의 위치를 찾아(leading zero 예측) 왼쪽 또는 오른쪽으로 민다. 뺄셈에서 앞자리가 크게 지워질 수 있다.
6. **반올림**: guard·sticky 비트로 round-to-nearest-even을 적용한다. 반올림 올림으로 가수가 넘치면 한 번 더 민다.

### 계산 예 — 1.5 × 2.5 + (−0.75)
| 단계 | 값 |
|---|---|
| 분해 | $a = 1.1_2 \times 2^0$, $b = 1.01_2 \times 2^1$, $c = -1.1_2 \times 2^{-1}$ |
| 가수 곱 | $1.1_2 \times 1.01_2 = 1.111_2$ (1.5 × 1.25 = 1.875) |
| 곱의 지수 | $0 + 1 = 1$ → 곱 $= 1.111_2 \times 2^1 = 3.75$ |
| 정렬 | 지수 차 $1 - (-1) = 2$ → $c = -0.011_2 \times 2^1$ |
| 덧셈 | $1.111_2 - 0.011_2 = 1.100_2$ → $1.100_2 \times 2^1 = 3.0$ |
| 정규화·반올림 | 맨 앞이 이미 1, 버린 비트 없음 → 3.0 |

### 한 번 반올림이 바꾸는 결과
- $a = 1 + 2^{-23}$, $b = 1 - 2^{-23}$, $c = -1$ (셋 다 FP32로 정확히 표현된다)
- 정확한 곱: $1 - 2^{-46}$
- **곱셈 후 덧셈(반올림 2번)**: 1보다 작은 FP32의 간격은 $2^{-24}$라 $1 - 2^{-46}$은 1.0으로 반올림된다. $1.0 + (-1) = 0$.
- **FMA(반올림 1번)**: $1 - 2^{-46} - 1 = -2^{-46}$. 이 값은 FP32 정규수로 정확히 표현된다.
- 내적·행렬곱에서 FMA가 정확도와 속도를 같이 올리는 이유다. 명령 수도 곱 + 합 2개가 1개로 준다.

### Verilog — FP32 곱셈 단계
FMA 전체 대신 2·5·6단계(가수 곱·정규화·반올림)가 보이는 FP32 곱셈기다. 0·subnormal 입력은 0으로, 지수 범위를 넘으면 무한대로 보낸다.

```verilog
module fp32_mul (
	input  wire [31:0] a, b,
	output reg  [31:0] p
);
	wire        s  = a[31] ^ b[31];
	wire [7:0]  ea = a[30:23], eb = b[30:23];
	wire [23:0] ma = {1'b1, a[22:0]};            // 숨은 1을 붙인다
	wire [23:0] mb = {1'b1, b[22:0]};
	wire [47:0] prod = ma * mb;                  // 24×24 → 48비트, 1.xx×1.xx는 [1,4)
	reg  [9:0]  e;                               // 여유 비트로 overflow·underflow 판정
	reg  [23:0] m;
	reg         g, st;                           // guard 비트, sticky(그 아래 전부 OR)
	reg  [24:0] mr;
	always @* begin
		if (ea == 0 || eb == 0) p = {s, 31'b0};  // 0·subnormal 입력은 0으로
		else begin
			if (prod[47]) begin                  // [2,4): 오른쪽으로 1비트 정규화
				m = prod[47:24]; g = prod[23]; st = |prod[22:0];
				e = ea + eb - 127 + 1;
			end else begin                       // [1,2)
				m = prod[46:23]; g = prod[22]; st = |prod[21:0];
				e = ea + eb - 127;
			end
			mr = m + (g & (st | m[0]));          // round to nearest, ties to even
			if (mr[24]) begin mr = mr >> 1; e = e + 1; end
			if ($signed(e) >= 255)     p = {s, 8'hFF, 23'b0};   // overflow → ±inf
			else if ($signed(e) <= 0)  p = {s, 31'b0};          // underflow → 0
			else                       p = {s, e[7:0], mr[22:0]};
		end
	end
endmodule
```
- 결과가 정규수인 무작위 입력 199,967쌍에서 IEEE 754 FP32 곱(round-to-nearest-even)과 비트 단위로 모두 일치했다.
- FMA로 늘리려면 `prod`를 반올림하지 않은 채 정렬된 $c$와 더하는 4단계와, 뺄셈 뒤 큰 왼쪽 시프트가 생기는 5단계를 넣는다.

## INT32 코어
- [[01-04_Digital_Building_Blocks]]의 ALU(덧셈·뺄셈·논리·비교) + 배럴 시프터 + 32비트 곱셈기다.
- 주 명령은 `IMAD`(정수 $a \times b + c$)다. 배열 인덱스 → 주소 계산(`base + i * stride`)이 대부분 이 꼴이라 FP 연산과 따로 돌 유닛이 필요하다.
- Maxwell·Pascal은 `IMAD`·`IMUL`을 여러 명령으로 흉내 내 지연이 길었다. Volta는 이를 직접 실행하고, 대부분 정수 명령 지연이 FP32와 같은 4사이클이다.

### Verilog — SIMT 레인 배열과 마스크
워프 명령 하나를 레인 16개가 동시에 실행하고, `mask`가 0인 레인은 결과를 쓰지 않는다. 분기 발산 때 양쪽 경로를 차례로 실행하며 마스크만 바꾸는 동작이 이것이다.

```verilog
module simt_imad #(parameter LANES = 16) (
	input  wire                   clk,
	input  wire                   en,            // 이번 사이클 명령 발행
	input  wire [LANES-1:0]       mask,          // 활성 스레드 마스크
	input  wire [32*LANES-1:0]    a, b, c,       // 레인마다 32비트 피연산자
	output reg  [32*LANES-1:0]    d              // d = a*b + c, 꺼진 레인은 이전 값 유지
);
	integer i;
	always @(posedge clk)
		if (en)
			for (i = 0; i < LANES; i = i + 1)
				if (mask[i])
					d[32*i +: 32] <= a[32*i +: 32] * b[32*i +: 32] + c[32*i +: 32];
endmodule
```
- 무작위 피연산자·마스크로 2,000번 발행 × 16레인에서, 켜진 레인은 $a \times b + c$, 꺼진 레인은 이전 값 그대로임을 확인했다.
- `if (x < 0) y = -x; else y = x;`가 워프 안에서 갈리면: 마스크 `x<0`으로 한 번, 마스크 반전으로 한 번 실행한다. 두 경로 명령 수의 합만큼 시간이 든다.

## SFU — 초월함수
- 역수·역제곱근·sin·cos·$2^x$·$\log_2 x$를 근사로 계산한다. SASS 명령 이름은 `MUFU`다.
- 일반적인 구현은 입력의 상위 비트로 작은 표를 찾고, 하위 비트로 2차 다항식 보간을 하는 방식이다. 곱셈기 2~3개와 표 ROM([[01-04_Digital_Building_Blocks]]의 ROM)이 든다.
- 개수가 FP32 레인보다 적다. 그래서 `sinf` 같은 정확한 라이브러리 함수는 FP32 명령 여러 개로 풀고, `__sinf` 같은 intrinsic만 SFU 한 번으로 간다.

## LD/ST — 주소 32개를 메모리 요청으로
- 워프의 로드 명령 하나는 스레드 32개의 주소 32개를 만든다. LD/ST 유닛이 이 주소들을 묶어(coalescing) 메모리 요청 수를 줄인다.
- 계산 예: 스레드 $i$가 `float x[i]`를 읽는 경우(4바이트 × 32 = 128바이트 연속)
	- 32바이트 sector 단위면 128 / 32 = **4 sector** 요청
	- 스레드 $i$가 `x[32*i]`를 읽으면(간격 128바이트) 주소마다 다른 sector → **32 sector**를 읽고 그중 4바이트씩만 쓴다. 대역폭 효율 4 / 32 = 12.5%
- shared memory는 bank 32개(4바이트 단위)로 나뉜다. 워프 안 두 스레드가 같은 bank의 다른 주소를 읽으면 그만큼 나눠 처리한다(bank conflict).

## 다음 편으로 — 왜 텐서코어가 따로 생겼나
- FP32 코어는 레인 하나가 사이클당 FMA 1개다. 피연산자 3개를 읽어 연산 1번이니 **연산 1회당 레지스터 읽기 3개**다.
- V100 SM은 FP32 FMA 64개/사이클이고, 같은 SM의 텐서코어 8개는 FP16 FMA 512개/사이클이다. 같은 칩 안에서 8배다.
- 이 차이는 곱셈기 크기(정밀도)와 피연산자 재사용에서 나온다. [[07-06_Tensor_Core_Design]]에서 계산한다.

## 출처
- NVIDIA, *Tesla V100 GPU Architecture* 백서(WP-08608-001 v1.1) — GV100 SM 분할(processing block 4개 구성), Pascal 대비 구조, SM 자원표(레지스터 256 KB·최대 워프 64·스레드당 레지스터 255), FP32 15.7 TFLOPS·부스트 1530 MHz
- NVIDIA, *H100 Tensor Core GPU Architecture* 백서 — SM당 FP32 코어 128개
- Jia, Maggioni, Staiger, Scarpazza, "Dissecting the NVIDIA Volta GPU Architecture via Microbenchmarking", Citadel 기술 보고서, 2018 — 명령 지연(정수·FP32 4사이클, Pascal 6사이클), 레지스터 bank 2개 × 64비트, reuse cache, L1 hit 28사이클, `IMAD` 직접 실행
- IEEE 754-2019 — FMA의 한 번 반올림, round-to-nearest-even
- NVIDIA, *CUDA C++ Programming Guide* — 전역 메모리 coalescing, shared memory bank, intrinsic 함수
- Harris & Harris, *Digital Design and Computer Architecture: RISC-V Edition* Ch.5 — 곱셈기·ALU·시프터

## TODO(검증 필요)
- `fp32_mul`을 FMA로 늘리고, 위 $1 + 2^{-23}$ 예에서 반올림 2번과 1번 결과가 갈리는지 시뮬레이션으로 확인한다.
- 의존 FFMA 사슬 커널을 워프 1·2·4개로 돌려 처리량이 50%→100%로 오르는지 측정한다.
- 스레드당 레지스터를 `-maxrregcount`로 바꿔 가며 occupancy와 실행 시간을 같이 기록한다.
