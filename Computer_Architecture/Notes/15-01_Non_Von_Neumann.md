---
id: 15-01_Non_Von_Neumann
title: 신흥 컴퓨팅 — 비폰노이만 구조
type: concept
domain: [emerging]
status: draft
related: ["05-07_PIM_NDP", "09-08_Photonic_Interconnect"]
source: ["12_Emerging.md 계보1", "Study/CS/Computer_Architecture/_Papers/maps/12_Emerging.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2019_Ankit_PUMA.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Mukherjee_Shining_Light_Silicon.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Perticaroli_AIGOR.pdf"]
---

# 신흥 컴퓨팅 — 비폰노이만 구조

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 하나의 대안 구조가 아니라 여러 설계 축

이 노트의 공통 문제는 메모리에서 값을 꺼내 연산하고 다시 쓰는 이동 비용과 순차 제어의 한계다. analog/digital은 값의 표현, electronic/photonic은 물리 매체, neuromorphic은 계산 모델과 조직에 가까운 축이다. 서로 배타적인 세 제품 분류가 아니며 아날로그 뉴로모픽·광학 선형 연산처럼 겹칠 수 있다. [Emerging 계보 1](/arch/papers/12_Emerging).

<figure>
<svg viewBox="0 0 560 345" role="img" aria-label="값 표현(아날로그/디지털)·물리매체(전자/광)·계산모델(뉴로모픽)이 서로 겹칠 수 있는 독립적인 세 축임을 보여주는 벤 다이어그램풍 그림">
<circle cx="220" cy="140" r="110" fill="var(--accent-soft)" fill-opacity="0.5" stroke="var(--accent)"/>
<text x="220" y="60" text-anchor="middle" font-size="10.5" fill="var(--fg)">값 표현</text>
<text x="220" y="76" text-anchor="middle" font-size="9" fill="var(--sub)">아날로그 ↔ 디지털</text>
<circle cx="340" cy="140" r="110" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/>
<text x="340" y="60" text-anchor="middle" font-size="10.5" fill="var(--fg)">물리 매체</text>
<text x="340" y="76" text-anchor="middle" font-size="9" fill="var(--sub)">전자 ↔ 광(photonic)</text>
<circle cx="280" cy="220" r="110" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="280" y="270" text-anchor="middle" font-size="10.5" fill="var(--fg)">뉴로모픽</text>
<text x="280" y="286" text-anchor="middle" font-size="9" fill="var(--sub)">계산 모델·조직</text>
<text x="280" y="95" text-anchor="middle" font-size="9" fill="var(--fg)">PUMA — 아날로그</text>
<text x="280" y="110" text-anchor="middle" font-size="9" fill="var(--fg)">crossbar+디지털 제어</text>
</svg>
<figcaption class="figcap">그림 — 세 축은 서로 배타적인 제품 분류가 아니라 독립된 설계 선택이다. 아날로그 뉴로모픽, 광학 선형연산처럼 겹치는 지점에 실제 연구가 자리한다</figcaption>
</figure>

## 아날로그·메모리 내 연산

저항성 crossbar에서는 입력 전압과 conductance로 전류를 만들고 더해 matrix-vector 곱을 물리적으로 구현할 수 있다. 이상적인 multiply-accumulate 외에 DAC/ADC·적분·교정·디지털 후처리가 필요하다. 소자 변동·noise·drift·유효 정밀도·weight programming 비용이 정확도와 에너지를 바꾼다.

[PUMA](/arch/papers/doc/Reading_List_By_Domain#paper-82d6c8a4a8741092)는 analog MVM에 programmable digital unit·ISA·compiler를 결합한 사례다. array 내부 에너지만으로 전체 시스템을 평가하면 주변 회로·자료 이동 비용을 놓친다. [[05-07_PIM_NDP]]은 연산 위치를 memory 근처/안으로 옮기는 넓은 범주이며 digital PIM도 있다. PIM과 비폰노이만을 무조건 양분하지 않는다.

## 광컴퓨팅

간섭·광학 소자·검출기를 이용해 선형 변환 등을 수행한다. 높은 병렬성·전송 특성을 활용할 수 있지만 laser·변조·검출·광전 변환·정밀도 보상·온도 안정화가 비용이다. 비선형 함수·메모리·제어는 디지털 장치와 결합하는 경우가 많다. 광학 통신을 썼다는 사실과 광학 계산을 했다는 사실도 다르다. [Silicon Photonic DNN 분석](/arch/papers/doc/Reading_List_By_Domain#paper-09d994f6527e8436), [[09-08_Photonic_Interconnect]].

## 뉴로모픽

spike/event에 따라 neuron·synapse 상태를 갱신하고 통신하는 모델을 사용한다. 희소한 사건에서는 불필요한 활동을 줄일 수 있지만 event fanout·state memory·시간 표현·동기화·training/변환 비용이 남는다. 같은 정확도·반응시간에서 비교해야 한다. [AIGOR](/arch/papers/doc/Reading_List_By_Domain#paper-ef47ed4e9642378f)는 event-driven SNN의 상태와 진행을 보는 사례다.

## 비교할 경계

연산 primitive의 peak 대신 입력 변환→실제 계산→출력·교정까지의 에너지·지연·정확도를 본다. 학습/추론·정밀도·문제 크기·외부 memory·제작/시뮬레이션 조건을 맞춘다. 세 방식 모두 범용 CPU를 통째로 대체해야만 가치가 있는 것은 아니며, host와 결합한 가속기 경계가 중요하다.

## TODO(검증 필요)

- PUMA·광학·SNN 사례를 같은 정확도·자료 이동 포함 범위로 비교할 수 있는 원문 조건을 정리한다.
- 제작 칩 실측·회로 시뮬레이션·아키텍처 모델 결과를 구분해 수치를 보강한다.
