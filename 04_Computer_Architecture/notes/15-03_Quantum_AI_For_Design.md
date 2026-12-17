---
id: 15-03_Quantum_AI_For_Design
title: 신흥 컴퓨팅 — 양자 · AI-for-설계 공진화
type: concept
domain: [emerging]
status: draft
related: ["15-01_Non_Von_Neumann", "14-06_EDA_Synthesis_PnR"]
source: ["12_Emerging.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/12_Emerging.md", "https://deepmind.google/blog/how-alphachip-transformed-computer-chip-design/", "https://arxiv.org/abs/2311.00176", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_Fu_Experimental_Microarchitecture_Superconducting.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2012_Fowler_Surface_codes.pdf"]
---

# 신흥 컴퓨팅 — 양자 · AI-for-설계 공진화

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 양자 연산과 고전 제어의 결합

qubit은 복소 amplitude로 상태를 표현하고 gate·측정으로 처리한다. 측정 결과는 확률적이며 “모든 후보를 동시에 계산했으니 모든 답을 한 번에 읽는다”는 모델이 아니다. 실제 응용에는 회로 준비·제어·반복 측정·고전 후처리가 필요하다. [Emerging 계보 2](/arch/papers/12_Emerging).

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="고전 제어기가 pulse를 내보내고 qubit을 측정해 decoder로 오류를 추정한 뒤 다시 feedback하는 순환 구조">
<defs><marker id="qb1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="30" y="60" width="140" height="50" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="100" y="80" text-anchor="middle" font-size="9.5" fill="var(--fg)">고전 제어기</text>
<text x="100" y="96" text-anchor="middle" font-size="8" fill="var(--sub)">프로그램·calibration</text>
<path d="M170 85 H230" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#qb1)"/>
<rect x="230" y="60" width="130" height="50" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="295" y="80" text-anchor="middle" font-size="9.5" fill="var(--fg)">pulse 발행</text>
<text x="295" y="96" text-anchor="middle" font-size="8" fill="var(--sub)">정해진 시각</text>
<path d="M360 85 H420" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#qb1)"/>
<rect x="420" y="60" width="110" height="50" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="475" y="80" text-anchor="middle" font-size="9.5" fill="var(--fg)">qubit</text>
<text x="475" y="96" text-anchor="middle" font-size="8" fill="var(--sub)">gate+측정</text>
<path d="M530 85 H600" stroke="var(--sub)" stroke-width="1.4" marker-end="url(#qb1)"/>
<rect x="600" y="60" width="80" height="50" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="640" y="85" text-anchor="middle" font-size="9" fill="var(--fg)">decoder</text>
<path d="M640 110 C 640 150 100 150 100 110" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="4 3" fill="none" marker-end="url(#qb1)"/>
<text x="370" y="148" text-anchor="middle" font-size="8.5" fill="var(--sub)">syndrome 추정 결과를 feedback — 이 루프의 지연·처리율이 전체 규모를 제한</text>
</svg>
<figcaption class="figcap">그림 — 고전 제어기가 queue로 "불확정한 명령 진행"과 "정해진 시각의 pulse"를 분리하고, 측정 결과가 decoder를 거쳐 다시 제어기로 돌아오는 순환이 오류정정의 실제 하드웨어 부담이다</figcaption>
</figure>

고전 processor는 프로그램 실행·pulse 발행·측정 수집·calibration·feedback을 담당한다. [초전도 양자 processor microarchitecture](/arch/papers/doc/Reading_List_By_Domain#paper-a901d76e3dc5eba5)는 불확정한 고전 명령 진행과 정해진 시각의 pulse 출력 사이를 queue로 나누는 사례다. 제어 지연과 처리율을 따로 보아야 한다.

## 오류정정의 고전 하드웨어 부담

양자 상태는 임의로 복제하거나 일반 bit처럼 읽어 검사할 수 없다. surface code는 보조 qubit의 반복 측정으로 syndrome을 얻고 고전 decoder가 오류 패턴을 추정한다. 물리 qubit 수 외에 측정 bandwidth·decoder throughput·feedback latency·배선·극저온 제어가 시스템 규모를 제한한다. [Surface Codes 원전](/arch/papers/doc/Reading_List_By_Domain#paper-9ae7d9eb64ea3c6e).

logical qubit와 physical qubit, 오류 완화와 오류정정, 특정 sampling benchmark의 이점과 범용 응용의 종단간 이점을 구분한다. decoder가 빠르다는 것만으로 fault-tolerant quantum computer 전체의 가능성이 입증되지는 않는다.

## AI-for-EDA의 서로 다른 역할

AI는 설계 공간 탐색·배치·코드/스크립트 생성·문서 검색·검증 보조 등에 사용할 수 있다. [AlphaChip](https://deepmind.google/blog/how-alphachip-transformed-computer-chip-design/)은 강화학습 기반 배치 최적화, [ChipNeMo](https://arxiv.org/abs/2311.00176)는 칩 설계 분야의 assistant·EDA script·bug 분석을 평가한 사례다. 두 결과를 RTL부터 sign-off·제작까지 모든 단계를 자동 완수한 보장으로 확대하지 않는다.

평가에는 baseline·탐색 budget·training/EDA 비용·PPA·기능/형식 검증·공정 조건을 포함한다. 생성된 설계가 합성된다는 것과 명세 충족·timing closure·제조 가능성은 다른 확인 단계다. [[14-06_EDA_Synthesis_PnR]]로 이어진다.

## 공진화의 의미

AI workload가 가속기 요구를 만들고, hardware 제약이 다시 모델·정밀도·알고리즘을 바꾼다. AI는 그 하드웨어를 탐색·설계하는 도구로도 쓰인다. 이 세 방향을 구분하면 “AI가 설계했다”는 표현에 숨은 실제 작업 범위를 볼 수 있다. [[15-01_Non_Von_Neumann]]의 신생 계산 방식도 compiler·검증·도구가 함께 성숙해야 한다.

## TODO(검증 필요)

- surface-code decoder의 실제 cycle budget·syndrome rate·오류율 가정을 원문으로 대조한다.
- 종단간 자율 chip 설계 주장은 RTL·검증·sign-off·실칩 증거를 확보한 뒤 별도 추가한다.
