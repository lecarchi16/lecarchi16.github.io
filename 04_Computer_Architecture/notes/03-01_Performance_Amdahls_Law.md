---
id: 03-01_Performance_Amdahls_Law
title: 성능 측정 — CPI · Amdahl's law
type: concept
domain: [fundamentals]
status: draft
related: ["04-04_Parallelism_ILP_TLP_DLP", "04-02_Pipelining", "13-02_Power_DVFS_Thermal"]
source: ["COD RISC-V 2e Ch.1", "CA:AQA Ch.1", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf", "Study/CS/Computer_Architecture/_Books/Computer Architecture - A Quantitative Approach/Computer Architecture_ A Quantitative Approach 6th Edition.pdf"]
---

# 성능 측정 — CPI · Amdahl's law

## 실행시간·처리량·CPU 시간

응답시간은 작업 하나가 끝날 때까지의 시간이고, 처리량은 단위 시간에 끝낸 작업 수다. 여러 코어로 독립 요청을 처리하면 처리량은 늘어도 요청 하나의 응답시간은 그대로일 수 있다. CPU 시간은 CPU에서 실행한 시간이며, I/O 대기까지 포함하는 경과시간과 구분한다. *COD 2e §1.6* (PDF p.51)

$$T_{CPU}=IC\times CPI\times T_{clk}=\frac{IC\times CPI}{f}$$

IC는 동적으로 실행한 명령 수다. 명령 종류별 비율이 $p_i$이면 평균 CPI는 $\sum_i p_i CPI_i$다. 같은 명령 집합·측정 구간에서 $IPC=1/CPI$이며, 여러 명령을 동시에 완료하는 CPU는 IPC가 1보다 클 수 있다. ISA가 다르면 IC도 달라지므로 클럭이나 IPC 하나로 성능을 비교하지 않는다.

계산 예: $IC=10^9$, CPI=1.5, 클럭=3 GHz이면 CPU 시간은 0.5초다. 명령 수를 20% 줄여도 CPI가 2로 오르면 약 0.533초가 걸린다. 한 항목의 개선이 전체 개선을 보장하지 않는다.

## Amdahl 법칙

기존 실행시간에서 개선 대상의 비율을 $p$, 그 부분의 가속 배율을 $s$라 하면

$$S=\frac{1}{(1-p)+p/s}$$

$p=0.9$, $s=10$이면 전체 가속은 약 5.26배이며, 무한히 가속해도 상한은 10배다. 여기서 $p$는 **개선 전 시간 비율**이다. 병렬화에서는 통신·동기화·부하 불균형 시간을 추가해야 한다. 문제 크기를 함께 키우는 경우는 고정 크기를 전제한 이 식과 별도로 해석한다. *CA:AQA 6e §1.9* (PDF p.80)

<figure>
<svg viewBox="0 0 760 210" role="img" aria-label="Amdahl's law: 개선 불가 구간은 고정이고 개선 구간만 줄어들어 속도가 바닥에 수렴하는 모습">
<defs><marker id="am1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="20" y="24" font-size="12" fill="var(--sub)">개선 전 ( p=0.9, 전체 시간=1 )</text>
<rect x="20" y="34" width="60" height="34" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="50" y="55" text-anchor="middle" font-size="10.5" fill="var(--fg)">1-p</text>
<rect x="80" y="34" width="540" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="350" y="55" text-anchor="middle" font-size="11" fill="var(--fg)">p = 0.9 (개선 대상)</text>
<text x="20" y="100" font-size="12" fill="var(--sub)">s=10으로 개선 후 (전체 ≈ 0.19, 가속 ≈ 5.26배)</text>
<rect x="20" y="110" width="60" height="34" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="50" y="131" text-anchor="middle" font-size="10.5" fill="var(--fg)">1-p</text>
<rect x="80" y="110" width="54" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="107" y="131" text-anchor="middle" font-size="8.5" fill="var(--fg)">p/s</text>
<text x="20" y="176" font-size="12" fill="var(--sub)">s→∞ (바닥, 상한 속도 = 1/(1-p) = 10배)</text>
<rect x="20" y="186" width="60" height="18" fill="var(--inset)" stroke="var(--line-2)"/>
<path d="M80 195 H140" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="3 3" marker-end="url(#am1)"/>
<text x="150" y="199" font-size="9.5" fill="var(--sub)">p 구간이 0으로 수렴, 1-p만 남는다</text>
<path d="M80 34 V68 M80 110 V144 M80 186 V204" stroke="var(--line-2)" stroke-dasharray="2 3"/>
</svg>
<figcaption class="figcap">그림 — 개선 불가 구간(1-p, 회색)은 고정폭이고 개선 구간(p, 색칠)만 s가 커질수록 좁아진다. 전체 가속의 상한은 결국 1-p가 정한다</figcaption>
</figure>

## 벤치마크와 전력 한계

- 실제 작업 혼합의 총시간은 각 작업 실행시간과 수행 횟수로 계산한다. 실행시간의 산술평균에는 동일 가중치라는 가정이 있다.
- 기준 시스템에 정규화한 성능비는 기하평균으로 요약할 수 있다. 서로 다른 벤치마크의 원시 실행시간을 합친 수치와 의미가 다르다.
- SPEC 같은 묶음도 입력·컴파일 옵션·실행 모드가 결과를 바꾼다. 평균과 함께 개별 결과·변동·기기 구성을 남긴다.

동적 전력은 대략 $\alpha CV^2f$에 비례한다. 전압·주파수를 계속 높일 수 없어 ILP 외에 TLP·DLP와 에너지 효율을 추구하게 되었다. 멀티코어도 Amdahl·메모리 대역폭·전력 예산의 제한을 받는다. [[04-04_Parallelism_ILP_TLP_DLP]], [[13-02_Power_DVFS_Thermal]]로 이어진다.

## 성능 지표 식 모음
각 식 아래 예시는 손으로 따라 할 수 있는 숫자로 골랐다.

### 시간·속도
- **CPU 시간**: $T_{CPU} = IC \times CPI \times T_{clk} = \dfrac{IC \times CPI}{f}$
- **평균 CPI**: $CPI = \sum_i p_i \, CPI_i$ ($p_i$ = 명령 종류 $i$의 비율), $IPC = 1/CPI$
- **성능과 배수**: $\text{Performance} = 1/T$. "A가 B보다 $n$배 빠르다" ⇔ $n = T_B / T_A$
- **MIPS**: $\text{MIPS} = \dfrac{IC}{T \times 10^6} = \dfrac{f}{CPI \times 10^6}$
	- 예: 3 GHz, CPI 1.5 → 2000 MIPS.
	- 함정: ISA가 다르면 명령 하나가 하는 일이 달라서 MIPS로 비교할 수 없다. 같은 기계에서도 프로그램마다 값이 바뀐다.
- **최대 연산 성능**: $\text{peak FLOPS} = \text{코어 수} \times f \times \text{사이클당 FLOP}$
	- 예: 8코어 × 3 GHz × 32 FLOP/cycle(FP32, 8레인 FMA 유닛 2개 × 곱셈·덧셈 2) = 768 GFLOPS.

### 평균 내기
| 요약할 값 | 맞는 평균 | 이유 |
|---|---|---|
| 실행 시간 | 산술평균(작업 비중이 다르면 가중 산술평균) | 시간은 더하면 총시간이 된다 |
| 기준 기계 대비 성능비 (SPEC) | 기하평균 $\left(\prod_i r_i\right)^{1/n}$ | 어느 기계를 기준으로 잡아도 순위가 같다 |
| 속도·처리율 (같은 양의 일) | 조화평균 $\dfrac{n}{\sum_i 1/x_i}$ | 같은 일을 각 속도로 했을 때의 평균 속도 |

- 예: 성능비 2와 8의 기하평균 = 4. 같은 크기 파일을 60 MB/s와 40 MB/s로 한 번씩 보내면 평균 속도 = 2 / (1/60 + 1/40) = 48 MB/s(산술평균 50이 아니다).

### 병렬화
- **Amdahl (고정 크기)**: $S = \dfrac{1}{(1-p) + p/s}$, 여러 부분이면 $S = \dfrac{1}{(1-\sum_i p_i) + \sum_i p_i/s_i}$
- **Gustafson (문제를 코어 수만큼 키움)**: $S = (1-p) + p N$
	- 예: $p = 0.9$, $N = 16$이면 Amdahl은 6.4배, Gustafson은 14.5배. 같은 $p$라도 "같은 일을 빨리"와 "같은 시간에 더 큰 일"의 답이 다르다.
- **병렬 효율**: $E = S / N$. 예: 16코어에서 6.4배면 $E = 0.4$.
- **Karp–Flatt (측정한 S로 순차 비율 역추정)**: $e = \dfrac{1/S - 1/N}{1 - 1/N}$. 코어를 늘릴수록 $e$가 커지면 순차 구간이 아니라 통신·동기화 비용이 늘고 있다는 뜻이다.

### 파이프라인
- **$k$단계로 명령 $n$개**: 사이클 수 $= k + (n - 1)$, 속도 향상 $= \dfrac{n k}{k + n - 1}$ → $n$이 크면 $k$에 가까워진다.
	- 예: $k = 5$, $n = 100$이면 104사이클, 4.81배.
- **stall이 있을 때**: $CPI = 1 + \text{명령당 stall 사이클}$
- **분기 페널티**: $CPI = 1 + f_{branch} \times r_{mispredict} \times \text{penalty}$
	- 예: 분기 20%, 오예측 10%, 페널티 2 → $CPI = 1.04$. 해저드 종류별 예시는 [[04-02_Pipelining]].

### 메모리
- **AMAT**: $AMAT = t_{hit} + m \times t_{miss}$, 다단계면 $AMAT = t_{L1} + m_{L1}(t_{L2} + m_{L2} \, t_{mem})$
	- 예: hit 1사이클, 미스율 5%, 미스 페널티 20사이클 → 2사이클.
- **메모리 stall을 CPI에**: $CPI = CPI_{base} + \dfrac{\text{메모리 접근}}{\text{명령}} \times m \times t_{miss}$
	- 예: 기본 CPI 1, 명령 캐시 미스 2%, load/store가 명령의 36%에 데이터 캐시 미스 4%, 페널티 100사이클 → $1 + 0.02 \times 100 + 0.36 \times 0.04 \times 100 = 4.44$.
- **TLB 유효 접근 시간**: $EAT = h(t_{TLB} + t_{mem}) + (1-h)\big(t_{TLB} + (L+1)\,t_{mem}\big)$ ($L$ = 페이지 테이블 단계 수)
	- 예: TLB 시간 무시, hit 99%, 메모리 100 ns, 2단계 → $0.99 \times 100 + 0.01 \times 300 = 102$ ns.
- **페이지 폴트까지 넣은 유효 접근 시간**: $EAT = (1-p)\,t_{mem} + p \, t_{fault}$
	- 예: 메모리 100 ns, 폴트 처리 8 ms, 폴트 확률 1/1000 → 약 8.1 µs. 메모리보다 80배 느려진다.
- **대역폭**: 최대 대역폭 = 전송률 × 버스 폭. 예: DDR4-3200 × 64비트 = 3200 MT/s × 8 B = 25.6 GB/s.
- **Little's law**: 동시에 걸려 있어야 할 데이터 = 지연 × 대역폭. 예: 100 ns × 100 GB/s = 10 KB = 64B 라인 약 156개를 동시에 요청 중이어야 대역폭을 다 쓴다.
- **Roofline**: $P = \min(P_{peak},\, I \times B)$, 경계점 $I^* = P_{peak} / B$ — [[03-02_Roofline_Model]].

### 전력·에너지
- **동적 전력**: $P_{dyn} = \alpha \, C \, V^2 f$. 정적 전력: $P_{static} = V \times I_{leak}$
	- 예: 전압과 주파수를 같이 15% 낮추면 동적 전력은 $0.85^3 \approx 0.61$배.
- **에너지**: $E = P \times T$, 한 번 스위칭하는 에너지 $\propto C V^2$
- **EDP (에너지·지연 곱)**: $EDP = E \times T$. 느리지만 적게 쓰는 설계와 빠르지만 많이 쓰는 설계를 한 숫자로 비교한다.
- **전력 효율**: 성능/W (예: GFLOPS/W).

### 신뢰성·비용
- **가용도**: $A = \dfrac{MTTF}{MTTF + MTTR}$. 예: MTTF 100만 시간, MTTR 24시간 → 0.99998.
- **FIT**: 10⁹시간당 고장 수. MTTF 100만 시간 = 1000 FIT. 부품이 여럿이면 FIT를 더한다.
- **웨이퍼당 다이 수**: $\dfrac{\pi (d/2)^2}{A_{die}} - \dfrac{\pi d}{\sqrt{2 A_{die}}}$
	- 예: 지름 30 cm, 다이 1.5 cm² → 471 − 54 ≈ 416개.
- **다이 수율**: $Y_{die} = Y_{wafer} \times \dfrac{1}{(1 + D \cdot A_{die})^N}$ ($D$ = 결함 밀도, $N$ = 공정 복잡도)
	- 예: $D = 0.03/\text{cm}^2$, $A = 1.5\,\text{cm}^2$, $N = 13.5$, $Y_{wafer} = 1$ → 약 0.55.
- **다이 비용**: $\dfrac{\text{웨이퍼 비용}}{\text{웨이퍼당 다이 수} \times Y_{die}}$

## TODO(검증 필요)

- 실제 프로그램 하나에서 IC·CPI·경과시간을 함께 측정하고, CPU 시간과 I/O 대기의 차이를 확인한다.
- SPEC 결과를 인용할 때 해당 버전의 실행·평균 산정 규칙을 원문과 대조한다.
