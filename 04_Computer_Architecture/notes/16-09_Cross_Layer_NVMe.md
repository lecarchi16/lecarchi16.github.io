---
id: 16-09_Cross_Layer_NVMe
title: 계층 간 최적화 — NVMe 큐 · SSD 내부 스케줄링 · 공정성
type: concept
domain: [storage]
status: draft
related: ["16-01_SSD_Organization", "16-03_FTL_Address_Translation_GC", "16-04_GC_Optimizations", "16-06_Mapping_Advanced", "16-08_NAND_Reliability_ECC", "16-12_Storage_IO_Stack", "09-02_PCIe", "07-04_GPU_Storage", "03-01_Performance_Amdahls_Law", "03-03_Simulation_Methodology"]
source: ["https://nvmexpress.org/wp-content/uploads/NVM-Express-1_4b-2020.09.21-Ratified.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/FLIN-fair-and-high-performance-NVMe-SSD-scheduling_isca18.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/MQSim-SSD-simulation-framework_fast18.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md"]
---

# 계층 간 최적화 — NVMe 큐 · SSD 내부 스케줄링 · 공정성
NVMe는 응용 쪽 요청 큐를 SSD 컨트롤러에 직접 보여 줘 OS 소프트웨어 스택의 병목을 걷어냈다. 그 대가로 OS가 하던 공정성 제어가 사라졌고, 이제 SSD 안의 스케줄러와 host-SSD 사이의 협업 기능이 그 역할을 나눠 맡는다.

## 왜 인터페이스가 병목이 됐나

- **옛 구조.** SSD는 처음에 HDD용으로 만든 SATA를 그대로 썼다. SATA는 NCQ로 여러 요청을 동시에 처리하게 해 주지만, 요청 관리와 전송은 OS 소프트웨어 스택이 맡았다.
- **flash가 빨라지자** OS 스택이 오히려 병목이 됐다. NVMe는 PCIe 위에서([[09-02_PCIe]]) 확장 가능한 고대역폭·저지연 통신을 목표로 설계됐다.
- **multi-queue SSD(MQ-SSD).** host 쪽 여러 I/O 큐(소프트웨어)를 컨트롤러가 직접 본다.
	- OS 스택이 요청을 관리할 필요가 줄고, SSD가 내부 자원(어느 chip이 바쁜지)을 알고 직접 스케줄링한다.
	- 반대로, OS 스택이 하던 공정성 제어(응용별 요청 수 제한)도 같이 사라졌다. 이것이 뒤의 FLIN 절의 출발점이다.
- SSD 내부 구성(channel·chip·die·plane 병렬성)은 [[16-01_SSD_Organization]], host 쪽 I/O 스택은 [[16-12_Storage_IO_Stack]].

## NVMe 큐 구조 — SQ · CQ · doorbell

NVMe Base Specification(Revision 1.4b)의 큐 모델을 정리한다.

- **queue pair.** 명령을 넣는 Submission Queue(SQ)와 완료 상태를 받는 Completion Queue(CQ)가 짝을 이룬다.
	- Admin SQ·CQ는 항상 1:1이다. I/O SQ는 여러 개가 CQ 하나를 함께 쓸 수 있다(n:1).
	- 명세 예시 그림처럼 코어마다 queue pair를 두면 코어끼리 큐를 두고 경쟁하지 않는다.
- **둘 다 host 메모리의 원형 buffer**이고 slot 크기가 고정이다.
	- SQ 항목 = 명령 하나 = 64 B. 4 KiB read에 필요한 정보(데이터 위치를 가리키는 PRP 등)가 이 64 B 안에 다 들어간다.
	- CQ 항목은 최소 16 B다. SQ head 위치(SQHD), SQ 식별자, 명령 식별자, 상태, Phase Tag 비트를 담는다.
- **규모 한계.**
	- I/O 큐는 최대 65,535개다(큐 식별자 1~65535).
	- I/O 큐 하나의 최대 크기는 64 Ki slot이고, 실제 상한은 컨트롤러가 CAP.MQES로 알린다. Admin 큐는 최대 4 Ki slot, 최소 크기는 2 slot이다.
	- head와 tail 정의 때문에 한 slot은 늘 비워 둔다. head = tail이면 빈 큐, head = tail + 1이면 꽉 찬 큐다.
- **doorbell.** host는 controller의 MMIO 레지스터에 새 포인터 값을 써서 알린다.
	- SQ y Tail Doorbell 주소 = $\mathrm{1000h} + (2y) \times (4 \ll \mathrm{CAP.DSTRD})$.
	- CQ y Head Doorbell 주소 = $\mathrm{1000h} + (2y + 1) \times (4 \ll \mathrm{CAP.DSTRD})$.
	- tail doorbell 한 번으로 명령 여러 개를 한꺼번에 제출할 수 있다. 제출 경로에 MMIO 쓰기는 최대 1번이고, 제출·완료 경로에 MMIO read는 필요 없다.
- **Phase Tag.** controller는 CQ를 한 바퀴 돌 때마다 새로 쓰는 항목의 Phase Tag 값을 뒤집는다. host는 레지스터를 읽지 않고 메모리의 Phase Tag만 보고 새 완료를 찾는다.
	- CQ tail 포인터는 controller 내부에만 있고 host에 보이지 않는다.
	- CQ에 빈 slot이 없으면 controller는 그 CQ에 완료를 쓰지 않고, 연결된 SQ 처리를 멈출 수 있다. 다른 큐는 계속 처리한다.

<figure>
<svg viewBox="0 0 800 330" role="img" aria-label="NVMe 명령 처리 순서. 호스트 메모리의 SQ에 명령을 쓰고 tail doorbell을 쓰면 SSD의 HIL이 명령을 DMA로 가져와 FTL·TSU·chip으로 보내고, 완료 항목을 CQ에 쓰고 interrupt를 보내면 호스트가 head doorbell을 쓴다">
<defs><marker id="nvq1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="16" width="300" height="300" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="476" y="16" width="308" height="300" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="336" y="160" width="120" height="96" rx="6" fill="var(--card)" stroke="var(--accent)"/>
<g font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)"><text x="28" y="36">호스트 메모리 (DRAM)</text><text x="488" y="36">SSD 컨트롤러</text></g>
<g font-size="9" fill="var(--fg)">
  <text x="28" y="58">코어 0 — I/O SQ 1 (명령 64 B)</text>
  <text x="28" y="118">코어 0 — I/O CQ 1 (완료 16 B)</text>
  <text x="28" y="190">코어 1 — SQ 2 · CQ 2</text>
</g>
<g stroke="var(--accent)" fill="var(--accent-soft)">
  <rect x="40" y="64" width="30" height="24"/><rect x="70" y="64" width="30" height="24"/><rect x="100" y="64" width="30" height="24"/>
</g>
<g stroke="var(--line-2)" fill="var(--card)">
  <rect x="130" y="64" width="30" height="24"/><rect x="160" y="64" width="30" height="24"/><rect x="190" y="64" width="30" height="24"/>
  <rect x="100" y="124" width="30" height="24"/><rect x="130" y="124" width="30" height="24"/><rect x="160" y="124" width="30" height="24"/><rect x="190" y="124" width="30" height="24"/>
  <rect x="40" y="196" width="30" height="18"/><rect x="70" y="196" width="30" height="18"/><rect x="100" y="196" width="30" height="18"/><rect x="130" y="196" width="30" height="18"/><rect x="160" y="196" width="30" height="18"/><rect x="190" y="196" width="30" height="18"/>
  <rect x="40" y="220" width="30" height="18"/><rect x="70" y="220" width="30" height="18"/><rect x="100" y="220" width="30" height="18"/><rect x="130" y="220" width="30" height="18"/><rect x="160" y="220" width="30" height="18"/><rect x="190" y="220" width="30" height="18"/>
</g>
<g stroke="var(--mem)" fill="var(--mem)" fill-opacity="0.3"><rect x="40" y="124" width="30" height="24"/><rect x="70" y="124" width="30" height="24"/></g>
<g font-size="9" fill="var(--sub)" text-anchor="middle"><text x="55" y="100">head</text><text x="145" y="100">tail</text></g>
<text x="28" y="164" font-size="9" fill="var(--sub)">Phase Tag가 뒤집힌 칸 = 새 완료</text>
<g font-size="9" fill="var(--fg)">
  <text x="28" y="262">① 빈 칸에 명령 기록</text>
  <text x="28" y="278">② SQ tail doorbell 쓰기 (MMIO 1회)</text>
  <text x="28" y="294">⑦ 완료 처리 뒤 CQ head doorbell 쓰기</text>
  <text x="28" y="310">코어마다 queue pair → 코어 간 경쟁 없음</text>
</g>
<text x="396" y="178" font-size="10" font-weight="700" text-anchor="middle" fill="var(--fg)">doorbell (BAR0)</text>
<g fill="var(--accent-soft)" stroke="var(--accent)"><rect x="348" y="188" width="96" height="24" rx="4"/><rect x="348" y="220" width="96" height="24" rx="4"/></g>
<g font-size="10" text-anchor="middle" fill="var(--fg)"><text x="396" y="204">SQy tail</text><text x="396" y="236">CQy head</text></g>
<g fill="none" stroke="var(--sub)">
  <path d="M226 205 H346" marker-end="url(#nvq1)"/>
  <path d="M226 229 H346" marker-end="url(#nvq1)"/>
  <path d="M444 200 H466 V96 H486" marker-end="url(#nvq1)"/>
  <path d="M222 76 H486" marker-end="url(#nvq1)"/>
  <path d="M486 132 H224" marker-end="url(#nvq1)"/>
  <path d="M630 138 V154" marker-end="url(#nvq1)"/>
  <path d="M630 196 V210" marker-end="url(#nvq1)"/>
  <path d="M522 252 V268 M594 252 V268 M666 252 V268 M738 252 V268" marker-end="url(#nvq1)"/>
</g>
<g font-size="9" text-anchor="middle" fill="var(--fg)">
  <text x="286" y="200">②</text><text x="286" y="224">⑦</text>
  <text x="396" y="70">③ 명령 가져오기 (DMA)</text>
  <text x="396" y="126">⑤ 완료 기록 · ⑥ interrupt</text>
</g>
<rect x="488" y="48" width="284" height="90" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="488" y="156" width="284" height="40" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="488" y="212" width="284" height="40" rx="5" fill="var(--cmp)" fill-opacity="0.2" stroke="var(--cmp)"/>
<g fill="var(--card)" stroke="var(--line-2)">
  <rect x="488" y="270" width="68" height="30" rx="4"/><rect x="560" y="270" width="68" height="30" rx="4"/><rect x="632" y="270" width="68" height="30" rx="4"/><rect x="704" y="270" width="68" height="30" rx="4"/>
</g>
<g text-anchor="middle" fill="var(--fg)">
  <text x="630" y="72" font-size="11" font-weight="700">HIL (host interface)</text>
  <text x="630" y="92" font-size="9">SQ 중재(RR·WRR) 뒤 명령 fetch</text>
  <text x="630" y="108" font-size="9">요청을 page 단위 transaction으로</text>
  <text x="630" y="124" font-size="9">CQ에 완료 기록 · interrupt</text>
  <text x="630" y="181" font-size="10">④ FTL — 주소 변환 · 쓰기 cache</text>
  <text x="630" y="237" font-size="10">TSU — chip별 RDQ · WRQ + GC 큐</text>
  <g font-size="9"><text x="522" y="289">chip 0</text><text x="594" y="289">chip 1</text><text x="666" y="289">chip 2</text><text x="738" y="289">chip 3</text></g>
</g>
</svg>
<figcaption class="figcap">그림 — NVMe 명령 한 개의 일생. ①② host가 SQ에 쓰고 doorbell을 울림 → ③④ HIL이 가져와 실행 → ⑤⑥ CQ 기록과 interrupt → ⑦ host가 CQ head doorbell로 slot을 돌려준다.</figcaption>
</figure>

### 계산 예 — doorbell 주소와 큐 메모리
- **doorbell 주소.** 예: CAP.DSTRD = 0이면 간격은 $4 \ll 0 = 4$ B다.
	- Admin(y = 0): SQ0 tail = 1000h, CQ0 head = 1004h.
	- y = 3: SQ3 tail = $\mathrm{1000h} + 6 \times 4 = \mathrm{1018h}$, CQ3 head = $\mathrm{1000h} + 7 \times 4 = \mathrm{101Ch}$.
	- CAP.DSTRD = 1이면 간격 8 B라 SQ3 tail = $\mathrm{1000h} + 6 \times 8 = \mathrm{1030h}$다.
- **큐 메모리.** 예: 64코어, 코어마다 SQ·CQ 각 1,024 slot.
	- 코어당 $1{,}024 \times 64\ \mathrm{B} + 1{,}024 \times 16\ \mathrm{B} = 64\ \mathrm{KiB} + 16\ \mathrm{KiB} = 80\ \mathrm{KiB}$.
	- 전체 $64 \times 80\ \mathrm{KiB} = 5\ \mathrm{MiB}$. host DRAM 기준으로 아주 작은 비용이다.
	- 1,024 slot 큐에 동시에 걸 수 있는 명령은 1,023개다(한 slot은 비워 둠).
	- 명세 상한까지 키우면 큐 하나 SQ = $64\ \mathrm{Ki} \times 64\ \mathrm{B} = 4\ \mathrm{MiB}$다.

## 큐 중재 — 어느 SQ부터 꺼낼까

- **arbitration**은 controller가 다음 명령을 어느 SQ에서 꺼낼지 정하는 규칙이다. Arbitration Burst는 한 SQ에서 한 번에 꺼낼 수 있는 최대 명령 수다.
	- 꺼내는 순서가 완료 순서를 뜻하지는 않는다. 명령은 어떤 순서로든 실행될 수 있다.
- **round robin(필수).** Admin SQ를 포함한 모든 SQ를 같은 우선순위로 돌아가며 꺼낸다.
- **weighted round robin with urgent priority class(선택).** 엄격한 우선순위 3단계 위에 가중치 단계가 얹힌다.
	- Admin 클래스 > Urgent 클래스 > WRR 클래스(High·Medium·Low) 순으로 엄격하게 앞선다.
	- WRR 안의 High·Medium·Low 가중치는 host가 Set Features로 정한다. 같은 단계의 SQ끼리는 round robin이다.
	- Urgent와 나머지 사이엔 공정성 규칙이 없어, Urgent에 SQ를 많이 두면 WRR SQ가 굶을 수 있다.
- **vendor specific** 방식도 허용된다.
- **계산 예 — WRR 몫.** 예: High·Medium·Low 가중치 8·4·2, 단계마다 SQ 하나가 늘 명령을 쌓아 두고 Urgent는 비어 있다.
	- 한 바퀴 14 credit 중 High $8/14 = 57\%$, Medium $29\%$, Low $14\%$의 명령이 먼저 시작된다.
	- 같은 상황에서 Urgent SQ 하나가 계속 명령을 쌓으면 WRR 세 단계의 몫은 0이 된다.
- 이 중재는 **SQ를 꺼내는 순서**만 정한다. 꺼낸 뒤 flash chip 앞에서 생기는 경쟁은 아래 SSD 내부 스케줄러가 따로 푼다.

## SSD 안에서 요청이 지나는 길

FLIN·MQSim 논문이 정리한 MQ-SSD의 요청 처리 7단계다.

1. host가 요청을 만들어 flow(응용 또는 VM)마다 둔 host 메모리 큐에 넣는다.
2. HIL(host-interface logic)이 host 큐들을 round robin으로 돌며 요청을 가져와 SSD 안의 device-level 큐에 넣는다.
3. HIL이 요청을 page 크기(예: 4 kB) transaction 여러 개로 쪼갠다.
4. FTL이 transaction마다 논리→물리 주소를 변환한다([[16-03_FTL_Address_Translation_GC]]). 쓰기는 쓰기 cache에 두고 먼저 완료를 알릴 수도 있다.
5. TSU(transaction scheduling unit)가 transaction을 chip별 소프트웨어 큐(읽기 RDQ, 쓰기 WRQ)에 넣는다.
6. TSU가 chip별 큐에서 하나를 골라 FCC(flash channel controller)에 보낸다.
7. FCC가 해당 chip에 명령을 보낸다. 모든 transaction이 끝나면 HIL이 완료를 CQ에 쓴다.

- **GC도 같은 자원을 쓴다.** GC가 만든 read·write는 따로 둔 GC-RDQ·GC-WRQ에 들어간다.
	- 보통 TSU는 FCFS로 고르고, host I/O를 GC보다 앞세운다. 병렬성을 더 쓰려고 큐 안 순서를 일부 바꾸는 TSU도 있다.
	- GC가 꼬리 지연을 만드는 구조는 [[16-04_GC_Optimizations]].
- **read와 write의 비대칭.** SSD write는 read보다 보통 10~40배 느리다. 같은 die에서 write 뒤에 선 read는 그만큼 오래 기다린다.
	- 예: FLIN 평가 구성(read 75 µs, program 1,300 µs)에서 program 하나 뒤에 선 read는 대기만 최대 1,300 µs라 혼자 읽을 때의 10배를 넘는다. write suspension이 이 대기를 끊는다([[16-02_Advanced_NAND_Commands]]).

## 큐 깊이와 처리량 · 지연 — Little's law

동시에 걸린 요청 수(큐 깊이) $N$, 처리량 $X$, 요청 하나의 응답 시간 $W$ 사이에는 $N = X \cdot W$가 성립한다. 일반형과 메모리 대역폭 예는 [[03-01_Performance_Amdahls_Law]], GPU 쪽 예는 [[07-04_GPU_Storage]]에 있다.

### 계산 예 1 — 4 KiB random read의 포화 큐 깊이
- 전제: FLIN 평가 구성처럼 8 channel × 4 die = 32 die, read(sensing) 75 µs, ONFI NV-DDR2 8 bit · 333 MT/s(채널당 333 MB/s).
	- 예: 컨트롤러 ECC 20 µs, host·PCIe·드라이버 10 µs로 가정한다. plane 병렬성은 무시하고, sensing과 전송은 겹친다고 본다.
- 4 KiB 전송 $= 4{,}096 / 333 \times 10^6 = 12.3$ µs.
- 큐가 비었을 때 응답 시간 $W_0 = 75 + 12.3 + 20 + 10 = 117.3$ µs.
- 자원별 상한:
	- die: $32 / 75\ \mu s = 426{,}667$ IOPS.
	- channel: $8 / 12.3\ \mu s = 650{,}391$ IOPS. 그러니 die가 병목이다.
- 포화에 필요한 최소 큐 깊이 $N^* = X_{max} \cdot W_0 = 426{,}667 \times 117.3\ \mu s \approx 50$.
- $N < N^*$이면 $X = N / W_0$, $N > N^*$이면 $X = X_{max}$이고 늘어난 요청은 줄만 선다($W = N / X_{max}$).

| 큐 깊이 N | 처리량 (IOPS) | 처리량 (MB/s) | 평균 응답 시간 |
|---|---|---|---|
| 1 | 8,525 | 35 | 117 µs |
| 4 | 34,101 | 140 | 117 µs |
| 16 | 136,402 | 559 | 117 µs |
| 32 | 272,804 | 1,117 | 117 µs |
| 50 | 약 426,000 | 1,746 | 117 µs |
| 64 | 426,667 | 1,748 | 150 µs |
| 128 | 426,667 | 1,748 | 300 µs |
| 256 | 426,667 | 1,748 | 600 µs |

- 포화점을 넘으면 처리량은 그대로인데 지연만 큐 깊이에 비례해 는다. 지연 목표가 있는 서비스는 $N^*$ 근처에서 멈춰야 한다.

### 계산 예 2 — 주소가 무작위면 50으로는 모자란다
- 위 계산은 요청이 32 die에 완벽히 고르게 퍼진다고 가정했다. 실제 random read는 같은 die에 몰리기도 한다.
- 예: 걸린 요청 $N$개가 32 die에 독립·균등하게 떨어진다면, 요청이 하나 이상 있는 die 수의 기댓값은 $32\,(1 - (1 - 1/32)^N)$이다.

| 큐 깊이 N | 바쁜 die (기댓값) | die 활용률 |
|---|---|---|
| 8 | 7.2 | 22% |
| 16 | 12.7 | 40% |
| 32 | 20.4 | 64% |
| 64 | 27.8 | 87% |
| 128 | 31.5 | 98% |

- die 활용률 98%에는 큐 깊이가 128쯤 필요하다. Little's law의 $N^*$는 하한이고, 충돌 때문에 실제 필요한 깊이는 그보다 크다.
- 반대로, 한 flow가 소수 die에만 요청을 몰면 다른 flow의 병렬 요청이 그 die 뒤에서 막힌다. 이것이 FLIN이 말하는 access pattern 간섭이다.

## 다중 tenant 간섭과 공정성 — FLIN

### 문제 — NVMe가 공정성 제어를 없앴다
- 여러 응용·VM이 SSD 하나를 함께 쓸 때, 옛 구조에서는 OS 스택이 응용별로 내보내는 요청 수를 제한해 공정성을 지켰다.
- NVMe MQ-SSD는 그 스택을 건너뛰는데, 실제 상용 MQ-SSD 4종에는 공정성 장치가 없었다.
	- 대표 workload(중간 강도 read 위주 tpce + 고강도 read·write 혼합 tpcc)에서 tpce의 평균 slowdown은 SSD별로 2배, 4.4배, 106배, 5.3배였다.
	- 순간 최대는 2.8배, 69배, 661배, 11배였다. tpcc는 내내 큰 slowdown을 겪지 않았다.

### 지표 — slowdown과 fairness
- flow $i$의 slowdown $S_i = RT_i^{shared} / RT_i^{alone}$(함께 돌 때 평균 응답 시간 ÷ 혼자 돌 때).
- fairness $F = \min_i S_i / \max_i S_i$이고 $0 < F \le 1$이다. 1에 가까울수록 공정하다.
- 전체 효율은 weighted speedup $WS = \sum_i RT_i^{alone} / RT_i^{shared}$로 본다.
- **계산 예.** 예: 저강도 flow A(혼자 150 µs)와 고강도 flow B(혼자 400 µs).
	- 공정성 제어 없음: A 900 µs, B 480 µs → $S_A = 6$, $S_B = 1.2$, $F = 0.2$, $WS = 0.167 + 0.833 = 1.0$.
	- A의 transaction을 큐 앞으로 당긴 뒤: A 300 µs, B 640 µs → $S_A = 2$, $S_B = 1.6$, $F = 0.8$, $WS = 0.5 + 0.625 = 1.125$.
	- 저강도 flow는 큐 길이에 매우 민감하고 고강도 flow는 덜 민감하다. 그래서 순서만 바꿔도 공정성과 효율이 함께 좋아질 수 있다.

### 네 가지 간섭 원천 (MQSim 실험)
| 간섭 | 원인 | 관찰된 최대 피해 |
|---|---|---|
| I/O 강도 | 강도 높은 flow가 chip 큐를 길게 만든다 | 저강도 flow 49배 slowdown |
| access pattern | 병렬성을 안 쓰는 flow가 일부 chip 큐만 막는다 | 병렬 flow 2.4배 slowdown |
| read/write 비율 | write가 read보다 10~40배 느리다 | read 위주 flow가 불리 |
| garbage collection | GC가 잦은 flow의 GC가 다른 flow를 막는다 | 3.5배 slowdown |

- 앞선 in-controller 공정성 기법은 OS식 정책을 옮긴 것이라 access pattern·GC 간섭을 못 막고, 처리량도 떨어뜨렸다.

### FLIN의 3단계 스케줄러

<figure>
<svg viewBox="0 0 800 180" role="img" aria-label="FLIN 3단계. I/O flow의 transaction이 1단계 공정성 고려 큐 삽입, 2단계 priority 중재, 3단계 대기 균형 선택을 거쳐 FCC로 간다">
<defs><marker id="fl1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="34" width="110" height="96" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<rect x="146" y="34" width="180" height="96" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="346" y="34" width="170" height="96" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="536" y="34" width="170" height="96" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/>
<rect x="726" y="34" width="58" height="96" rx="5" fill="var(--cmp)" fill-opacity="0.2" stroke="var(--cmp)"/>
<g fill="none" stroke="var(--sub)">
  <path d="M126 82 H144" marker-end="url(#fl1)"/><path d="M326 82 H344" marker-end="url(#fl1)"/>
  <path d="M516 82 H534" marker-end="url(#fl1)"/><path d="M706 82 H724" marker-end="url(#fl1)"/>
</g>
<g text-anchor="middle" fill="var(--fg)">
  <g font-size="11" font-weight="700">
    <text x="71" y="58">I/O flow</text><text x="236" y="58">1단계 — 삽입 위치</text>
    <text x="431" y="58">2단계 — priority 중재</text><text x="621" y="58">3단계 — 대기 균형</text><text x="755" y="76">FCC</text>
  </g>
  <g font-size="9">
    <text x="71" y="78">flow A · B · C</text><text x="71" y="94">host 큐별 요청</text><text x="71" y="110">transaction 분해</text>
    <text x="236" y="78">저강도 flow를 큐 앞쪽에</text><text x="236" y="94">slowdown 큰 transaction 앞으로</text><text x="236" y="110">(강도 · access pattern 간섭)</text>
    <text x="431" y="78">priority 큐마다 가중치 2^i</text><text x="431" y="94">WRR로 read · write 하나씩</text><text x="431" y="110">(host가 정한 우선순위)</text>
    <text x="621" y="78">proportional wait 비교</text><text x="621" y="94">write에 GC 이동을 묶음</text><text x="621" y="110">(read/write 비율 · GC 간섭)</text>
    <text x="755" y="96">→ chip</text>
  </g>
</g>
<rect x="16" y="142" width="768" height="26" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="159" font-size="10" text-anchor="middle" fill="var(--fg)">목표 — 같은 priority flow들의 slowdown(RT_shared / RT_alone)을 고르게, 처리량은 유지</text>
</svg>
<figcaption class="figcap">그림 — FLIN의 세 단계. 1단계가 강도·access pattern 간섭을, 2단계가 host 우선순위를, 3단계가 read/write 비율·GC 간섭을 맡는다.</figcaption>
</figure>

- **1단계 — 공정성 고려 큐 삽입.** chip마다 priority 단계별 RDQ·WRQ를 두고, 새 transaction의 삽입 위치를 O(t) 휴리스틱으로 정한다(최적 순서는 NP-hard).
	- 저강도 flow의 transaction은 항상 고강도 flow보다 앞에 넣고, 그 안에서 slowdown이 큰 것을 앞으로 당긴다.
	- 고강도 flow는 꼬리에 넣되, fairness가 문턱 $F_{thr}$ 아래이고 이 flow의 slowdown이 최대면 고강도 무리의 맨 앞으로 옮긴다.
	- 강도는 10 ms 간격마다 flow별 read·write 도착률을 문턱과 비교해 나눈다.
	- 혼자 돌았을 때의 대기 시간은 같은 flow가 같은 큐에 마지막으로 넣은 요청의 예상 완료 시각으로 추정한다. 함께 돌 때의 대기 시간은 큐 앞에 남은 transaction들의 실행·전송 시간 합으로 추정한다.
- **2단계 — priority 중재.** priority 단계가 $P$개면 단계 $i$에 가중치 $2^i$를 주는 WRR로, read 하나·write 하나를 다음 단계로 넘긴다.
	- 예: $P = 3$이면 가중치 1·2·4라 최상위 단계가 7번 중 4번 슬롯을 얻는다.
- **3단계 — 대기 균형 선택.** transaction의 proportional wait = 대기 시간 ÷ (chip 실행 시간 + 전송 시간)로 정의한다.
	- read 쪽 값이 더 크면 read를 보낸다. 무조건 read 우선이면 write가 많은 flow가 불리해지는 것을 막는다.
	- write를 보낼 때 free page가 문턱 아래면 GC 이동(read·write 쌍)을 몇 개 함께 보낸다. GC 비용을 그 GC를 만든 쪽 write에 나눠 지우는 셈이다.
	- read가 오면 진행 중인 write를 suspend하고, 큐가 비면 GC를 돌리되 read가 오면 GC write를 선점한다.
- **구현 비용.** 전부 컨트롤러 firmware로 구현하고 새 하드웨어는 없다. 최악에도 SSD DRAM의 0.06% 미만을 쓴다.
	- 평가 파라미터: read 강도 문턱 32 MB/s, write 강도 문턱 256 kB/s, $F_{thr} = 0.6$, GC 문턱 free page 1K.

## host-SSD 협업 — 서로 아는 것을 알려 준다

SSD 혼자서는 응용의 의도를 모르고, host 혼자서는 SSD 안 상태(GC·retry·chip 혼잡)를 모른다. NVMe는 이 둘을 잇는 장치를 계속 추가해 왔다.

| 장치 | host가 주는 것 / 얻는 것 | SSD가 하는 일 |
|---|---|---|
| SQ priority + WRR | SQ마다 우선순위 클래스 지정 | 중재 단계에서 몫 배분 |
| Predictable Latency Mode | NVM Set별로 결정적 구간·비결정적 구간 지정 | 결정적 구간엔 배경 작업 미룸 |
| SQ Associations | 어느 I/O 큐가 어느 NVM Set용인지 알림 | NVM Set 격리 강화 |
| Read Recovery Level | NVM Set별 오류 복구 강도 선택 | 빨리 실패할지 끝까지 복구할지 결정 |
| Streams · FDP | 수명이 비슷한 데이터끼리 묶음 표시 | 같은 block에 모아 GC 감소 |
| ZNS · HMB | 순차 쓰기 영역·host DRAM 제공 | 매핑·GC 일부를 host와 분담 |

- **Predictable Latency Mode.** NVM Set마다 결정적 구간(Deterministic Window)과 비결정적 구간(Non-Deterministic Window)을 오간다.
	- 결정적 구간에서는 read·write 지연을 예측 가능하게 지키고, 배경 작업은 비결정적 구간에서 한다. 구간 전환은 host가 정하거나 controller가 스스로 한다.
	- 한 NVM Set의 I/O가 다른 NVM Set의 서비스 품질에 영향을 주지 않아야 한다. 격리를 높이려면 host가 NVM Set마다 다른 I/O SQ를 쓰라고 명세가 권한다.
	- 예: 복제본이 2개인 저장 시스템이라면, 한쪽이 비결정적 구간일 때 read를 다른 쪽으로 보내 꼬리 지연을 피할 수 있다.
- **Read Recovery Level.** 16단계 중 0이 최대 복구, 4가 기본, 15가 최소 복구(Fast Fail)다.
	- 다른 복제본이 있는 host는 Fast Fail을 골라 긴 read-retry·soft decoding([[16-08_NAND_Reliability_ECC]])을 기다리지 않고 다른 곳에서 읽는다.
- **배치 힌트와 host 관리.** Streams·FDP는 [[16-04_GC_Optimizations]]·[[05-13_SSD_File_Systems]], ZNS·HMB·open-channel은 [[16-06_Mapping_Advanced]]에서 다룬다.
- **FLIN과의 관계.** FLIN은 host가 정한 priority를 존중하되, 같은 priority 안의 공정성은 SSD가 스스로 맞춘다. host 쪽 협업 장치와 겹치지 않고 보완한다.

## 설계 선택지와 대가

| 선택지 | 얻는 것 | 대가 |
|---|---|---|
| 코어당 queue pair | 제출 경로 경쟁 없음 | 큐 메모리·interrupt 벡터 증가 |
| CQ 공유(n:1) | 완료 처리 스레드 하나로 집약 | 그 CQ가 차면 연결된 SQ 전부 정지 |
| 큰 큐 깊이 | die 충돌을 흡수해 포화 처리량 도달 | 포화 뒤엔 지연만 증가 |
| doorbell 일괄 쓰기 | MMIO 횟수 감소 | 첫 명령의 제출 지연 증가 |
| interrupt 묶음(aggregation) | CPU 부담 감소 | 완료 통보 지연 |
| Urgent 클래스 | 중요 요청 지연 최소 | 다른 SQ 굶주림 위험 |
| read 무조건 우선 | read 지연 최소 | write 많은 flow 불공정 |
| SSD 안 공정성 스케줄러(FLIN) | flow 간 slowdown 균형 | firmware 복잡도·DRAM 소량 |
| Predictable Latency Mode | 결정적 구간의 지연 보장 | 배경 작업 시간 제약, host 조율 필요 |

## 대표 연구

### FLIN: Enabling Fairness and Enhancing Performance in Modern NVMe Solid State Drives (Tavakkol 외)
- **문제**: NVMe MQ-SSD는 OS 스택을 건너뛰면서 OS가 하던 공정성 제어도 잃었다. 실제 MQ-SSD 4종에서 함께 도는 응용의 평균 slowdown이 2~106배였다.
- **기존 한계**: SSD 스케줄러 대부분은 공정성을 고려하지 않았고, OS식 정책을 컨트롤러로 옮긴 기법은 access pattern·GC 간섭을 못 막고 처리량을 떨어뜨렸다.
- **아이디어**: 간섭 원천 네 가지(강도·access pattern·read/write 비율·GC)를 찾고, 각각을 겨냥한 3단계 스케줄러(공정성 고려 삽입 → priority 중재 → 대기 균형 선택)를 firmware에 넣는다.
- **결과**: 40개 MQ-SSD workload에서 state-of-the-art 스케줄링 정책 + OS식 공정성 제어 기준 대비 공정성을 평균 70%, 성능을 평균 47% 높였다. 저장 비용은 DRAM의 0.06% 미만이다.

### MQSim: A Framework for Enabling Realistic Studies of Modern Multi-Queue SSD Devices (Tavakkol 외)
- **문제**: NVMe 같은 새 프로토콜이 이미 제품에 들어왔는데, SSD 시뮬레이터는 그 동작을 담지 못해 실제 성능과 크게 어긋났다.
- **기존 한계**: 기존 시뮬레이터는 응용 단위 다중 큐와 OS 개입 제거, GC가 본격적으로 도는 steady-state, 요청의 end-to-end 지연 세 가지를 제대로 모델링하지 않았다.
- **아이디어**: HIL의 SQ·CQ, device-level 큐, TSU의 chip별·GC 큐까지 MQ-SSD 내부를 그대로 모델링하고, steady-state를 빠르게 만들어 놓고 측정한다.
- **결과**: 실제 상용 SSD 측정 성능과 6~18% 차이 안으로 맞췄다. FLIN의 간섭 분석과 평가가 이 시뮬레이터 위에서 이뤄졌다([[03-03_Simulation_Methodology]]).

## 출처
- 표준: NVM Express, *NVM Express Base Specification*, Revision 1.4b(2020-09-21) — 1.4 Theory of Operation, 3.1.25~3.1.26 doorbell 레지스터, 4.1 큐 정의, 4.13 command arbitration, 8.9 Host Memory Buffer, 8.16 Read Recovery Level, 8.18 Predictable Latency Mode, 8.23 SQ Associations. [nvmexpress.org](https://nvmexpress.org/specifications/)
- 강의: ETH Zürich Computer Architecture, Fall 2026, L20 — Flash Memory and Solid-State Drives I(한국어 해설, host interface·read 지연 구성).
- 논문: Arash Tavakkol, Mohammad Sadrosadati, Saugata Ghose, Jeremie S. Kim, Yixin Luo, Yaohua Wang, Nika Mansouri Ghiasi, Lois Orosa, Juan Gómez-Luna, Onur Mutlu, "FLIN: Enabling Fairness and Enhancing Performance in Modern NVMe Solid State Drives".
- 논문: Arash Tavakkol, Juan Gómez-Luna, Mohammad Sadrosadati, Saugata Ghose, Onur Mutlu, "MQSim: A Framework for Enabling Realistic Studies of Modern Multi-Queue SSD Devices".

## TODO(검증 필요)
- fio로 실제 NVMe SSD에 4 KiB random read를 큐 깊이 1·4·16·64·256으로 걸어 IOPS·평균·99% 지연을 재고, 계산 예 1의 포화점과 지연 증가 기울기를 비교한다.
- read 위주 flow와 write·GC가 잦은 flow를 같은 SSD에 동시에 걸어 각자의 slowdown과 $F$를 계산하고, 장치를 나눈 경우(별도 namespace·NVM Set 지원 시)와 비교한다.
- MQSim에서 TSU 정책을 FCFS와 FLIN으로 바꿔 가며 계산 예 2처럼 die 충돌이 큰 패턴과 작은 패턴의 공정성 차이를 확인한다.
