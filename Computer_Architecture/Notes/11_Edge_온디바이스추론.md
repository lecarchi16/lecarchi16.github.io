---
id: 11_Edge_온디바이스추론
title: 엣지 — 온디바이스 추론
type: concept
domain: [edge]
status: draft
related: ["03_AI_가속기", "11_Edge_하드웨어기판_LLM확장", "11_Edge_센서시스템_에너지"]
source: ["11_Edge.md 계보1", "Study/CS/Computer_Architecture/_Papers/maps/11_Edge.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2020_Lin_MCUNet.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Zheng_vMCU_Coordinated_Memory.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Bonazzi_TinyML_Hits_Memory.pdf"]
---

# 엣지 — 온디바이스 추론

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 서버와 다른 제한

모바일·IoT에서는 SRAM/DRAM·flash·전력·열·응답시간·연결성을 함께 만족해야 한다. 모델 weight가 저장 공간에 들어가도 activation·작업 buffer·stack이 실행 메모리에 들어가지 않을 수 있다. 항상 network를 쓰지 않는 이점도 있지만, 전처리·센서·전송까지 포함해 판단한다. [Edge 계보 1](/arch/papers/11_Edge), [[03_AI_가속기]].

## 경량화 스택

- 양자화: 값의 비트 수를 줄인다. calibration·연산 지원·누산·scale 처리를 확인한다.
- pruning: 구조를 줄이거나 0을 만든다. 실행기가 해당 희소성을 활용해야 지연도 줄어든다.
- distillation/NAS: 작은 모델의 품질이나 목표 하드웨어에 맞는 구조를 찾는다.
- 실행기 최적화: operator fusion·in-place 실행·buffer 재사용·tile로 peak live memory를 줄인다.

FLOP 수가 적은 구조가 실제 device에서 빠른 것은 아니다. depthwise 연산·작은 matrix·비지원 operator는 메모리나 fallback 비용에 묶일 수 있다.

## MCU의 model–runtime 공동설계

[MCUNet](/arch/papers/doc/Reading_List_By_Domain#paper-a05b94c75f4150b5)은 TinyNAS와 TinyEngine을 함께 설계해 MCU의 메모리·지연 제약을 반영한다. 모델만 줄이는 접근과 실행 중 memory schedule을 바꾸는 접근을 구분한다. [vMCU](/arch/papers/doc/Reading_List_By_Domain#paper-15fb3ac681624249)는 메모리 관리와 kernel 최적화의 연결을 더 본다.

<figure>
<svg viewBox="0 0 700 150" role="img" aria-label="layer별 activation을 모두 따로 저장하는 경우와 수명이 끝난 buffer를 재사용하는 경우의 peak SRAM 사용량 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">전부 따로 저장 — peak = 모든 activation의 합</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="28" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="50" y="47">L1</text>
  <rect x="84" y="28" width="60" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="114" y="57">L2</text>
  <rect x="148" y="28" width="60" height="70" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="178" y="67">L3</text>
</g>
<text x="105" y="118" text-anchor="middle" font-size="8.5" fill="var(--sub)">SRAM에 3개 다 동시에 남아있음</text>
<text x="420" y="18" font-size="11" font-weight="700" fill="var(--fg)">수명 겹치지 않는 buffer 재사용</text>
<rect x="420" y="28" width="60" height="70" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="450" y="60" text-anchor="middle" font-size="8.5" fill="var(--fg)">같은 공간을</text>
<text x="450" y="74" text-anchor="middle" font-size="8.5" fill="var(--fg)">L1→L2→L3가</text>
<text x="450" y="88" text-anchor="middle" font-size="8.5" fill="var(--fg)">차례로 사용</text>
<text x="450" y="118" text-anchor="middle" font-size="8.5" fill="var(--sub)">peak = 가장 큰 layer 하나 수준</text>
</svg>
<figcaption class="figcap">그림 — 모델 구조가 같아도 메모리 스케줄에 따라 peak SRAM이 다르다. MCUNet 계열은 모델 탐색과 이 스케줄을 함께 최적화한다</figcaption>
</figure>

예를 들어 layer별 activation을 모두 따로 보관하는 것과 수명이 겹치지 않는 buffer를 재사용하는 것은 같은 모델이라도 peak SRAM이 다르다. model file 크기를 peak RAM 사용량으로 대신 보고하지 않는다.

## 기기에서 측정할 것

정확도·입력 전처리·batch·thread 수·실제 execution provider·peak memory·cold/warm latency·지속 부하의 thermal 상태·joule/inference를 기록한다. operator 하나가 CPU로 fallback하면 NPU 가속 구간 사이에 복사와 동기화가 들어갈 수 있다. [TinyML memory-wall 측정](/arch/papers/doc/Reading_List_By_Domain#paper-f9dcee6b7bbec057)은 연산강도·traffic·기기 제약을 연결하는 자료다.

[[11_Edge_하드웨어기판_LLM확장]]은 모바일 NPU와 LLM/VLM 실행의 압력을, [[11_Edge_센서시스템_에너지]]는 센서부터 전송까지의 전체 에너지를 다룬다.

## TODO(검증 필요)

- 대상 device·runtime 버전을 고정하고 정량화 전후 품질·실제 provider·peak RAM·지연·에너지를 비교한다.
- compile 시간·초기화·idle 차감·열 안정화 조건을 실험 기록에 명시한다.
