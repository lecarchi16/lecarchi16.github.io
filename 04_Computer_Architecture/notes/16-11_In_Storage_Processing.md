---
id: 16-11_In_Storage_Processing
title: 저장장치 안 연산 — ISP·computational storage·in-flash processing
type: concept
domain: [storage]
status: draft
related: ["05-07_PIM_NDP", "07-04_GPU_Storage", "16-01_SSD_Organization", "05-10_NAND_Flash", "16-08_NAND_Reliability_ECC", "16-10_Storage_Security", "11-03_FPGA", "09-02_PCIe"]
source: ["Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m5_processing_in_flash_memory.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/2209.05566.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/2503.08968.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_F2025/readings/GenStore_asplos22-arxiv.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L21_해설.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2019_Matam_GraphSSD.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2022_Lee_SmartSAGE.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2012_Boboila_Active_Flash.pdf"]
---

# 저장장치 안 연산 — ISP·computational storage·in-flash processing

데이터를 host로 꺼내 계산하면 PCIe가, controller에서 계산하면 SSD 내부 channel이 병목이 된다. 저장장치 안 연산은 계산을 데이터 쪽으로 옮겨 이동량을 줄이는 방향이고, 어디에 두느냐(controller·FPGA·전용 가속기·NAND 칩 자체)에 따라 줄일 수 있는 이동과 대가가 다르다.

## 왜 꺼내면 손해인가 — 세 개의 대역폭 천장

전제(Flash-Cosmos 논문의 예시 SSD): channel 8개, channel당 2-plane die 4개(plane 64개), page 16 KiB, page 읽기 $t_R=60\,\mu s$, channel 1.2 GB/s, 외부 PCIe Gen4 x4 8 GB/s.

- NAND 배열 전체가 한 번에 읽어 내는 양은 plane 64개 × 16 KiB = 1 MiB다. 이를 $t_R$마다 내보내므로

$$B_{array}=\frac{64\times16\,KiB}{60\,\mu s}=\frac{1{,}048{,}576\,B}{60\times10^{-6}\,s}\approx17.5\,GB/s$$

- channel 합계는 $8\times1.2=9.6\,GB/s$, 외부 링크는 8 GB/s다. 데이터는 셀에서 멀어질수록 좁은 관을 지난다.
- die 하나가 32 KiB(2 plane × 16 KiB)를 controller로 보내는 데 $t_{DMA}=27\,\mu s$, host로 보내는 데 $t_{EXT}=4\,\mu s$다. die 4개가 channel 하나를 나눠 쓰므로 channel에서 줄을 선다([[16-01_SSD_Organization]]).
- 데이터를 host로 다 꺼내는 한 GPU든 PIM이든 이 8 GB/s를 넘을 수 없다. [[07-04_GPU_Storage]]의 직접 DMA 경로는 host 복사를 줄이지만 PCIe 천장은 그대로다.

<figure>
<svg viewBox="0 0 800 260" role="img" aria-label="host, SSD controller, NAND die 세 위치와 PCIe·channel 두 링크에서 OSP·ISP·IFP가 각각 얼마를 옮기는지 비교">
<defs><marker id="isp1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="20" y="20" width="150" height="90" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="270" y="20" width="170" height="90" rx="6" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="560" y="20" width="220" height="90" rx="6" fill="var(--mem)" fill-opacity="0.2" stroke="var(--mem)"/>
<g font-size="11" font-weight="700" fill="var(--fg)" text-anchor="middle">
  <text x="95" y="42">Host</text>
  <text x="355" y="42">SSD controller</text>
  <text x="670" y="42">NAND die 32개 · plane 64개</text>
</g>
<g font-size="9.5" fill="var(--sub)" text-anchor="middle">
  <text x="95" y="62">CPU · DRAM</text>
  <text x="355" y="62">embedded core · FPGA</text>
  <text x="355" y="78">전용 가속기</text>
  <text x="670" y="100">배열 읽기 약 17.5 GB/s</text>
</g>
<rect x="580" y="54" width="180" height="24" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="670" y="70" font-size="9.5" text-anchor="middle" fill="var(--fg)">page buffer (latch)</text>
<path d="M270 65 H172" stroke="var(--sub)" stroke-width="2" fill="none" marker-end="url(#isp1)"/>
<path d="M560 65 H442" stroke="var(--sub)" stroke-width="2" fill="none" marker-end="url(#isp1)"/>
<g font-size="9.5" fill="var(--fg)" text-anchor="middle">
  <text x="220" y="56">PCIe Gen4 x4</text>
  <text x="220" y="84">8 GB/s</text>
  <text x="500" y="56">channel 8개</text>
  <text x="500" y="84">8 × 1.2 = 9.6 GB/s</text>
</g>
<text x="20" y="126" font-size="9.5" fill="var(--sub)">링크를 지나는 양 — operand N개, 각 크기 S, 결과 크기 S</text>
<rect x="14" y="134" width="772" height="32" rx="4" fill="var(--inset)"/>
<rect x="14" y="174" width="772" height="32" rx="4" fill="var(--inset)"/>
<rect x="14" y="214" width="772" height="32" rx="4" fill="var(--inset)"/>
<g font-size="11" font-weight="700" fill="var(--fg)">
  <text x="24" y="154">OSP</text>
  <text x="24" y="194">ISP</text>
  <text x="24" y="234">IFP</text>
</g>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="60" y="139" width="70" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="95" y="154">연산</text>
  <rect x="320" y="179" width="70" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="355" y="194">연산</text>
  <rect x="595" y="219" width="70" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="630" y="234">연산</text>
</g>
<g font-size="10" text-anchor="middle">
  <text x="220" y="154" fill="var(--accent)" font-weight="700">N·S</text>
  <text x="500" y="154" fill="var(--accent)" font-weight="700">N·S</text>
  <text x="670" y="154" fill="var(--sub)">sensing N번</text>
  <text x="220" y="194" fill="var(--fg)">S</text>
  <text x="500" y="194" fill="var(--accent)" font-weight="700">N·S</text>
  <text x="670" y="194" fill="var(--sub)">sensing N번</text>
  <text x="220" y="234" fill="var(--fg)">S</text>
  <text x="500" y="234" fill="var(--fg)">S</text>
  <text x="730" y="234" fill="var(--sub)">sensing 1번(MWS)</text>
</g>
</svg>
<figcaption class="figcap">그림 — 연산 위치에 따라 PCIe와 channel을 지나는 양이 달라진다. OSP는 두 링크 모두 operand 전체, ISP는 channel에서만 전체, IFP는 결과만 지난다(대역폭은 Flash-Cosmos 예시 SSD 구성)</figcaption>
</figure>

### 계산 예 — 1 MiB bit vector N개의 bitwise 연산

전제: 위 SSD, bit vector 하나 1 MiB가 plane 64개에 고루 흩어져 있다(한 번의 multi-plane 읽기로 vector 하나). 결과도 1 MiB다. 단순 모델은 파이프라인이 완전히 겹친다고 보고 가장 느린 단계만 센다.

| 방식 | 시간 모델 | N = 3 | N = 48 |
|---|---|---|---|
| OSP(host에서 계산) | $N S / 8\,GB/s$ | 393 µs | 6.29 ms |
| ISP(controller에서 계산) | $N S / 9.6\,GB/s$ | 328 µs | 5.24 ms |
| IFP, operand를 차례로 sensing | $N t_R + S/8\,GB/s$ | 311 µs | 3.01 ms |
| IFP, 한 번에 sensing(MWS) | $t_R + S/8\,GB/s$ | 191 µs | 191 µs |

- 계산: $3\times2^{20}/(8\times10^9)=393\,\mu s$, $3\times2^{20}/(9.6\times10^9)=328\,\mu s$, $3\times60+131=311\,\mu s$, $60+131=191\,\mu s$다.
- ISP의 이득은 내부/외부 대역폭 비로 묶인다. 이 구성에서 상한은 $9.6/8=1.2$배이고, Flash-Cosmos 논문의 시뮬레이션에서도 ISP는 OSP보다 평균 28% 빠른 데 그쳤다.
- IFP는 channel 병목을 없애지만 operand를 하나씩 sensing하면 $N t_R$이 새 병목이 된다. operand 수가 늘수록 한 번에 sensing하는 기법의 이득이 커지는 이유다.

## 연산을 두는 위치

| 위치 | 예 | 장점 | 한계 |
|---|---|---|---|
| controller의 embedded core | Active Flash | 추가 하드웨어 없이 firmware로 올린다 | 코어가 느리고 FTL 일과 자원을 나눈다 |
| SSD 안 FPGA | SmartSSD 등 CSD | 응용별 회로를 다시 구성할 수 있다 | 면적·전력·개발 비용, channel 병목은 남는다 |
| channel별 전용 가속기 | GenStore의 in-storage filter | 특정 연산을 channel 속도로 처리한다 | 응용이 바뀌면 쓸 수 없다 |
| NAND 칩 안(IFP) | ParaBit, Flash-Cosmos, CIPHERMATCH | channel 이동까지 없앤다 | 연산 종류가 좁고 ECC를 못 쓴다 |

- controller는 원래 작은 컴퓨터다. Active Flash 저자들은 32비트 CPU와 64~128 MB DRAM을 갖춘 SSD를 전제했고, 저가 controller는 80 MHz ARM 하나, 고급 제품은 780 MHz Tensilica 코어 4개를 예로 들었다.
- computational storage device(CSD)는 이런 연산 기능을 제품으로 내놓은 것이다. SmartSAGE 저자들은 Samsung-Xilinx SmartSSD, NGD Newport, Eideticom NoLoad를 예로 든다([[11-03_FPGA]]).
- 가속기 위치의 판단 기준은 하나다. 계산 결과가 입력보다 충분히 작고(reduction), 그 위치의 계산 처리량이 바로 바깥 링크 대역폭보다 커야 이득이 난다.

### 계산 예 — 필터를 SSD 안에 두면 얼마나 빨라지나

예: 1 TB 데이터에서 5%만 통과시키는 필터(selectivity $s=0.05$), 위 SSD 구성.

- OSP는 1 TB를 모두 꺼낸다. $10^{12}/(8\times10^9)=125\,s$다.
- ISP는 내부로 1 TB를 읽고 50 GB만 내보낸다. 내부 $10^{12}/(9.6\times10^9)\approx104\,s$, 외부 $5\times10^{10}/(8\times10^9)\approx6.3\,s$이므로 약 104 s, 1.2배다.
- 예: controller 코어의 필터 처리량이 1 GB/s라면 ISP는 1,000 s로 오히려 8배 느리다. 가속기가 최소한 외부 링크(8 GB/s) 이상을 처리해야 의미가 있다.
- 결국 ISP의 이득은 "줄이는 비율"과 "내부 대역폭 여유"의 곱으로 정해진다. 내부 대역폭이 외부와 비슷하면 IFP처럼 channel 앞에서 줄여야 한다.

## in-flash 연산의 원리

- NAND 읽기는 bitline 전류로 판정한다. 읽지 않는 셀은 pass 전압으로 켜 저항처럼 두고, 대상 셀은 1(erased)이면 전류를 흘리고 0(programmed)이면 막는다([[05-10_NAND_Flash]]).
- 같은 block의 셀은 string 안에서 직렬이다. 여러 wordline을 동시에 대상으로 삼으면 모두 1일 때만 전류가 흐르므로 bitline 값이 AND가 된다.
- 서로 다른 block은 같은 bitline에 병렬로 붙어 있다. 여러 block에서 wordline 하나씩 동시에 켜면 하나라도 1이면 전류가 흐르므로 OR가 된다.
- Flash-Cosmos는 이를 multi-wordline sensing(MWS)이라 부른다. intra-block MWS는 최대 48개 wordline의 AND, inter-block MWS는 최대 4개 block의 OR를 sensing 한 번으로 만든다.
- 나머지 연산은 이미 있는 회로로 만든다. copyback용 inverse read로 NOT·NAND·NOR를, latch 사이 XOR로 XOR·XNOR를 얻는다([[16-02_Advanced_NAND_Commands]]).
- DRAM에서 같은 발상이 Ambit의 bulk bitwise 연산이다([[05-07_PIM_NDP]]). 차이는 flash가 string 직렬 구조 덕에 operand 수십 개를 한 번에 묶는다는 점이다.

### 신뢰성 — ECC를 쓸 수 없는 연산

- NAND는 raw bit error rate가 높아 ECC와 data randomization이 필수다([[16-08_NAND_Reliability_ECC]]). 그런데 sensing 중에 계산하면 결과는 ECC 부호어도, randomize된 값도 아니므로 둘 다 적용할 수 없다.
- 이전 IFP 기법(ParaBit)은 그래서 오류를 견디는 응용에만 맞았다.
- Flash-Cosmos의 enhanced SLC-mode programming(ESP)은 ISPP 단계를 더 밟아 erased와 programmed 상태 사이 전압 여유를 넓힌다. 실측한 칩에서 계산 결과의 비트 오류가 0이었다.
- 대가는 용량과 쓰기 시간이다. 연산용 데이터는 셀당 1비트로 저장되므로 TLC 대비 용량이 1/3이고, 평가 설정의 $t_{ESP}$는 400 µs로 SLC program 200 µs의 두 배다.

### 계산 예 — 한 번의 sensing이 만드는 연산량

전제: page 16 KiB = 131,072 bitline, intra-block MWS 최대 48 wordline.

- sensing 한 번으로 $131{,}072$개 bitline 각각에서 48-입력 AND가 나온다. 2-입력 AND로 환산하면 $131{,}072\times47\approx6.2\times10^{6}$번이다.
- plane 64개가 동시에 하면 약 $4\times10^{8}$번이고, sensing 지연 증가는 10% 미만이다. 이 병렬성이 channel·PCIe 앞에서 데이터를 줄이는 힘이다.

## 응용 사례

- **Active Flash**: HPC 시뮬레이션이 쓴 데이터를 SSD controller가 그 자리에서 분석·축약한다. 계산 노드와 중앙 저장소 사이의 중복 I/O를 줄이고, 전력 효율이 좋은 controller로 일을 옮겨 최대 전력도 낮춘다.
- **GraphSSD**: L2P mapping을 vertex-to-page mapping으로 바꿔 그래프 구조를 아는 SSD를 만든다. NVMe 인터페이스를 조금 확장해 그래프 접근 API를 내리고, 기본 데이터 fetch를 최대 1.85배, BFS·PageRank 등을 평균 1.29~1.60배 빠르게 했다.
- **SmartSAGE**: 대규모 GNN 학습의 데이터 준비 단계 중 neighbor sampling을 ISP 장치로 내린다. 큰 그래프 덩어리 대신 뽑힌 subgraph만 보내 SSD→DRAM 이동을 평균 20배 줄였고, SSD 기반 기준선 대비 end-to-end 학습이 평균 3.5배(최대 5.0배) 빨랐다.
- **GenStore**: 유전체 read mapping 앞단에 SSD 안 필터를 둬, 비싼 계산이 필요 없는 read를 장치 안에서 걸러 낸다. 기준 대비 read mapping이 참조 유전체와 유사도가 높은 read set에서 2.07~6.05배(소프트웨어 기준), 낮은 read set에서 1.45~33.63배 빨랐다.
- **CIPHERMATCH**: 동형암호(HE) 기반 문자열 매칭을 덧셈만으로 바꾸고, 그 덧셈을 page buffer latch의 XOR·AND로 bit-serial하게 칩 안에서 수행한다. 소프트웨어 판 대비 성능 136.9배, 에너지 256.4배 개선을 보였다.
- 장치 안 연산은 보안에도 쓰인다. 접근 제어를 장치에서 하는 KEY-SSD나 versioning SSD는 [[16-10_Storage_Security]]에서 다룬다.

## 설계 선택지와 대가

- **일반성 vs 효율**: core는 무엇이든 돌리지만 느리고, 전용 가속기와 IFP는 빠르지만 연산 종류가 고정된다. 위치가 셀에 가까울수록 이동은 줄고 표현력도 준다.
- **데이터 배치 제약**: MWS는 AND할 operand가 같은 block의 다른 wordline에, OR할 operand가 서로 다른 block의 같은 bitline 위치에 있어야 한다. FTL이 아무 데나 쓰면 연산이 안 되므로 배치를 응용과 맞춰야 한다.
- **신뢰성**: ECC·randomization 없이 계산하려면 SLC·ESP처럼 여유를 넓혀야 하고, 이는 용량·쓰기 지연 비용이다.
- **의미 정보**: block 장치는 파일·그래프·레코드를 모른다. GraphSSD처럼 mapping을 바꾸거나 SmartSAGE처럼 host runtime과 driver를 함께 고쳐야 한다.
- **자원 경쟁**: controller 코어·DRAM·channel은 FTL·GC와 공유된다. 연산이 GC와 겹치면 일반 I/O 지연 꼬리가 길어질 수 있다.
- **일관성**: host page cache에 더 새 값이 있으면 장치 안 연산은 옛 값을 계산한다. offload 전에 dirty data를 내려 보내는 규약이 필요하다.

## 대표 연구

**Flash-Cosmos (MICRO 2022)**

- 문제: bulk bitwise 연산은 host·controller로 데이터를 옮기는 비용과, 이전 IFP의 operand별 직렬 sensing에 막힌다.
- 기존 한계: ParaBit는 operand마다 sensing을 반복하고, ECC·randomization을 쓰지 못해 오류에 강한 응용에만 맞았다.
- 아이디어: string 직렬(AND)·bitline 병렬(OR) 구조를 이용한 multi-wordline sensing으로 operand 여러 개를 sensing 한 번에 계산하고, ESP로 전압 여유를 넓혀 오류를 없앤다.
- 결과: 48층 3D TLC 칩 160개로 셀 배열 변경 없이 동작함을 확인했고, ParaBit·ISP·OSP 대비 성능 평균 3.5·25·32배, 에너지 효율 3.3·13.4·95배였다.

**GenStore (ASPLOS 2022)**

- 문제: read mapping은 대량의 read set을 저장장치에서 꺼내야 해, 계산을 줄여도 데이터 이동이 끝단 성능을 깎는다.
- 기존 한계: 필터·휴리스틱·가속기는 계산량만 줄이고 저장장치→host 이동은 그대로 둔다.
- 아이디어: read 길이·오류율과 참조 유전체와의 유사도에 맞춘 저비용 필터를 SSD 안에 두고, 장치 안 데이터·계산 흐름을 함께 설계한다.
- 결과: 세 종류의 SSD 구성에서 소프트웨어(하드웨어) 기준 대비, 유사도 높은 read set은 2.07~6.05배(1.52~3.32배), 낮은 read set은 1.45~33.63배(2.70~19.2배) 빨랐다.

## 출처

- ETH Zürich P&S Modern Storage Systems 2026 모듈 5 — Processing Inside NAND Flash Memory
- ETH Zürich Computer Architecture Fall 2026 L20·L21 — Flash Memory and Solid-State Drives I·II (한국어 해설 포함)
- Park, Azizi, Oliveira, Sadrosadati, Nadig, Novo, Gómez-Luna, Kim, Mutlu, "Flash-Cosmos: In-Flash Bulk Bitwise Operations Using Inherent Computation Capability of NAND Flash Memory", MICRO 2022
- Kabra, Nadig, Gupta, Bera, Frouzakis, Arulchelvan, Liang, Mao, Sadrosadati, Mutlu, "CIPHERMATCH: Accelerating Homomorphic Encryption-Based String Matching via Memory-Efficient Data Packing and In-Flash Processing", arXiv 2025
- Mansouri Ghiasi 외, "GenStore: A High-Performance and Energy-Efficient In-Storage Computing System for Genome Sequence Analysis", ASPLOS 2022
- Matam, Koo, Zha, Tseng, Annavaram, "GraphSSD: Graph Semantics Aware SSD", ISCA 2019
- Lee, Chung, Rhu, "SmartSAGE: Training Large-scale Graph Neural Networks using In-Storage Processing Architectures", ISCA 2022
- Boboila, Kim, Vazhkudai, Desnoyers, Shipman, "Active Flash: Out-of-core Data Analytics on Flash Storage", IEEE 2012

## TODO(검증 필요)

- MQSim으로 위 SSD 구성을 만들고 bit vector 개수 N을 3·16·48로 바꿔, 단순 모델의 OSP·ISP 시간과 시뮬레이션 결과를 비교한다.
- 필터 selectivity와 controller 처리량을 바꿔 가며 ISP가 OSP보다 빨라지는 경계선을 그리고, 내부 대역폭을 두 배로 했을 때 경계가 어떻게 움직이는지 본다.
- page 16 KiB 대신 4 KiB를 단위로 GraphSSD식 vertex-to-page mapping의 table 크기를 직접 계산해 보고, L2P table과 비교한다.
