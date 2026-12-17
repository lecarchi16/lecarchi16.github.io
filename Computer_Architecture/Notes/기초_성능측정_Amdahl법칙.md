---
id: 기초_성능측정_Amdahl법칙
title: 성능 측정 — CPI · Amdahl's law
type: concept
domain: [fundamentals]
status: draft
related: ["기초_병렬성_ILP_TLP_DLP", "기초_파이프라이닝", "15_전력한계_DVFS_열제어"]
source: ["COD RISC-V 2e Ch.1", "CA:AQA Ch.1", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf", "Study/CS/Computer_Architecture/_Books/Computer Architecture - A Quantitative Approach/Computer Architecture_ A Quantitative Approach 6th Edition.pdf"]
---

# 성능 측정 — CPI · Amdahl's law

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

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
<line x1="80" y1="34" x2="80" y2="204" stroke="var(--line-2)" stroke-dasharray="2 3"/>
</svg>
<figcaption class="figcap">그림 — 개선 불가 구간(1-p, 회색)은 고정폭이고 개선 구간(p, 색칠)만 s가 커질수록 좁아진다. 전체 가속의 상한은 결국 1-p가 정한다</figcaption>
</figure>

## 벤치마크와 전력 한계

- 실제 작업 혼합의 총시간은 각 작업 실행시간과 수행 횟수로 계산한다. 실행시간의 산술평균에는 동일 가중치라는 가정이 있다.
- 기준 시스템에 정규화한 성능비는 기하평균으로 요약할 수 있다. 서로 다른 벤치마크의 원시 실행시간을 합친 수치와 의미가 다르다.
- SPEC 같은 묶음도 입력·컴파일 옵션·실행 모드가 결과를 바꾼다. 평균과 함께 개별 결과·변동·기기 구성을 남긴다.

동적 전력은 대략 $\alpha CV^2f$에 비례한다. 전압·주파수를 계속 높일 수 없어 ILP 외에 TLP·DLP와 에너지 효율을 추구하게 되었다. 멀티코어도 Amdahl·메모리 대역폭·전력 예산의 제한을 받는다. [[기초_병렬성_ILP_TLP_DLP]], [[15_전력한계_DVFS_열제어]]로 이어진다.

## TODO(검증 필요)

- 실제 프로그램 하나에서 IC·CPI·경과시간을 함께 측정하고, CPU 시간과 I/O 대기의 차이를 확인한다.
- SPEC 결과를 인용할 때 해당 버전의 실행·평균 산정 규칙을 원문과 대조한다.
