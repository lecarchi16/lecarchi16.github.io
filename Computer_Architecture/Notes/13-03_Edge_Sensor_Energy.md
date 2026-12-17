---
id: 13-03_Edge_Sensor_Energy
title: 엣지 — 센서 시스템의 전체 에너지
type: concept
domain: [edge]
status: draft
related: ["14-08_Automotive_Semiconductors", "10-09_Edge_On_Device_Inference", "13-01_Power_Modeling"]
source: ["11_Edge.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/11_Edge.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Lee_Low_Power_Enough.pdf"]
---

# 엣지 — 센서 시스템의 전체 에너지

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 전력과 한 번의 관측 에너지

전력은 순간 에너지 소비율이고, 에너지는 시간에 대한 적분이다.

$$E_{obs}=\int_{\text{관측 주기}}P_{system}(t)dt$$

센서 전원·안정화·capture·ADC/ISP·메모리·추론·저장·무선 전송·idle을 포함할 범위를 정한다. 서로 겹치는 단계의 전체 보드 전력을 단계마다 다시 더하면 중복 계산된다. [Edge 계보 3](/arch/papers/11_Edge).

## 낮은 전력이 낮은 에너지는 아니다

<figure>
<svg viewBox="0 0 700 150" role="img" aria-label="낮은 전력으로 오래 실행하는 경우와 높은 전력으로 짧게 끝낸 뒤 깊게 자는 경우의 에너지(전력x시간 면적) 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">낮은 전력 · 오래 (5mW × 2s = 10mJ)</text>
<rect x="20" y="28" width="400" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="220" y="48" text-anchor="middle" font-size="9.5" fill="var(--fg)">활동 5mW, 2초</text>
<text x="20" y="90" font-size="11" font-weight="700" fill="var(--fg)">높은 전력 · 짧게 + 깊은 sleep (20mW×0.2s=4mJ)</text>
<rect x="20" y="100" width="40" height="30" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/>
<text x="40" y="120" text-anchor="middle" font-size="7.5" fill="var(--fg)">20mW</text>
<rect x="60" y="100" width="360" height="30" fill="var(--cmp)" fill-opacity="0.15" stroke="var(--cmp)" stroke-dasharray="3 3"/>
<text x="240" y="120" text-anchor="middle" font-size="8.5" fill="var(--fg)">깊은 sleep — 남은 1.8초</text>
<text x="680" y="120" text-anchor="end" font-size="8.5" fill="var(--sub)">면적(전력×시간) = 에너지. 짧은 활동 구간이 작아도 wake-up 비용은 별도</text>
</svg>
<figcaption class="figcap">그림 — 사각형 면적이 에너지다. 전력이 낮아도 오래 끌면 면적(에너지)이 더 클 수 있다 — "낮은 전력 = 낮은 에너지"가 아닌 이유</figcaption>
</figure>

계산 예로 5 mW에서 2초 실행하면 10 mJ, 20 mW에서 0.2초 실행하면 4 mJ다. 빠른 실행 뒤 깊게 sleep할 수 있으면 높은 활동 전력이 더 유리할 수 있다. 다만 wake-up·메모리 유지·peripheral·최저 sleep 전력까지 포함해야 한다.

[“Is Low Power Enough?”](/arch/papers/doc/Reading_List_By_Domain#paper-eff27081bf8e018e)는 고해상도 sensing에서 관측을 빨리 끝내고 보드 전체를 깊게 재우는 조건을 분석하는 사례다. 이 논문의 특정 board 결과를 모든 MCU 선택에 일반화하지 않는다.

## always-on 계층 구조

낮은 비용의 센서/trigger가 계속 감시하고, 사건이 있을 때 고성능 센서·CPU/NPU를 깨우는 구조를 쓸 수 있다. 센서 허브·DMA·작은 SRAM·저전력 clock domain이 큰 시스템의 wake-up을 줄인다.

평균 전력의 단순 duty-cycle 모델은 $P_{avg}=DP_{active}+(1-D)P_{sleep}+f_{wake}E_{wake}$다. wake 에너지를 active 구간에도 포함했다면 마지막 항을 다시 더하지 않는다. false positive는 불필요한 wake·전송을, false negative는 누락을 만든다. 에너지와 검출 품질을 함께 맞춘다.

## 전송을 줄이는 추론

local filtering·압축·feature 추출·event 보고는 무선 byte를 줄일 수 있다. 그러나 연산 에너지와 원본 보존·정확도 요구를 함께 본다. 평균 packet 크기 외에 연결 수립·재전송·무선 대기 비용이 크면 전송을 묶는 정책도 중요하다. [[10-09_Edge_On_Device_Inference]]의 joule/inference는 이 전체 에너지의 일부다.

측정은 보드 전체 supply의 전압·전류를 시간축으로 수집하고 capture/추론/전송 경계를 표시한다. idle을 차감한 증가 에너지와 배터리에서 실제로 쓴 총에너지를 따로 보고한다. [[13-01_Power_Modeling]]과 연결하며, [[14-08_Automotive_Semiconductors]]의 안전 요구가 있는 센서는 임의 sleep 정책으로 대체하지 않는다.

## TODO(검증 필요)

- 실제 board에서 wake-up·센서 안정화·활동·sleep·무선 재전송의 에너지를 분리 측정한다.
- 이벤트 빈도·false positive·sleep 바닥 전력을 바꿔 배터리 수명과 검출 품질의 민감도를 확인한다.
