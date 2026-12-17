---
id: 05-08_Prefetching_Compression
title: 메모리 프리페치 · 압축
type: concept
domain: [memory]
status: draft
related: ["05-01_Cache_Memory_Hierarchy"]
source: ["04_Memory.md 계보4", "Study/CS/Computer_Architecture/_Papers/maps/04_Memory.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2007_Srinath_Feedback_Directed_Prefetching.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Ainsworth_Triangel.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2012_Pekhimenko_Base-delta-immediate_compression.pdf"]
---

# 메모리 프리페치 · 압축

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 프리페치는 지연을 앞당겨 겹치는 기법

demand miss가 발생하기 전에 필요한 line을 가져오면 메모리 지연을 다른 실행과 겹칠 수 있다. cache hit 시간이 짧아지는 것과는 다르다. 너무 이르면 evict되고, 늦으면 miss 대기를 충분히 줄이지 못한다. [[05-01_Cache_Memory_Hierarchy]], [Memory 계보 4](/arch/papers/04_Memory).

- stream/next-line: 연속 접근 뒤의 line을 예상한다.
- stride: 같은 load PC 등의 주소 차이가 일정한지 보고 다음 주소를 예측한다.
- temporal/correlation: 과거 주소 열의 관계를 저장해 반복 패턴을 예상한다.
- 학습 기반: 특징에서 주소·방향·정책을 예측하지만 학습·추론·저장 비용을 포함해야 한다.

<figure>
<svg viewBox="0 0 760 150" role="img" aria-label="prefetch 없이 demand miss를 그대로 기다리는 경우와 미리 요청해 지연을 다른 실행과 겹치는 경우의 타임라인 비교">
<text x="16" y="18" font-size="11" fill="var(--sub)">prefetch 없음</text>
<rect x="16" y="26" width="200" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="116" y="46" text-anchor="middle" font-size="9.5" fill="var(--fg)">실행</text>
<rect x="216" y="26" width="160" height="30" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/>
<text x="296" y="46" text-anchor="middle" font-size="9.5" fill="var(--fg)">demand miss 대기(그대로 노출)</text>
<text x="16" y="90" font-size="11" fill="var(--sub)">prefetch로 미리 겹침</text>
<rect x="16" y="98" width="200" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="48" y="118" text-anchor="middle" font-size="9.5" fill="var(--fg)">실행</text>
<rect x="80" y="98" width="100" height="30" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)" stroke-dasharray="3 3"/>
<text x="130" y="118" text-anchor="middle" font-size="8" fill="var(--fg)">prefetch 진행</text>
<rect x="216" y="98" width="40" height="30" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/>
<text x="236" y="118" text-anchor="middle" font-size="7.5" fill="var(--fg)">남은 대기</text>
<text x="400" y="118" font-size="9" fill="var(--sub)">실행과 겹친 만큼만 대기가 줄어든다(너무 빠르면 evict, 너무 늦으면 효과 적음)</text>
</svg>
<figcaption class="figcap">그림 — prefetch가 실행 중에 미리 끝나면 그만큼 demand miss 대기(회색)가 줄어든다. 완전히 안 겹치면 효과가 없고, 너무 일찍 하면 evict로 날아간다</figcaption>
</figure>

예를 들어 64바이트 간격의 반복 접근은 stride 예측에 맞지만 pointer chasing은 다음 주소가 현재 load의 결과에 달려 단순 stride로 풀기 어렵다. degree는 얼마나 많이, distance는 얼마나 앞서 요청할지의 서로 다른 정책이다.

## 정확도·coverage·timeliness

accuracy는 발행한 prefetch 중 실제 사용한 비율, coverage는 원래 miss 중 제거한 비율로 볼 수 있다. 구현별 분모·중복 요청 처리 정의를 명시한다. [Feedback Directed Prefetching](/arch/papers/doc/Reading_List_By_Domain#paper-9959688cc686e674)은 정확도·늦은 도착·pollution 같은 피드백으로 적극성을 제어하는 사례다. [Triangel](/arch/papers/doc/Reading_List_By_Domain#paper-3b1576455ac57de6)은 temporal 계보로 연결된다.

유용한 prefetch도 DRAM bandwidth·MSHR·cache 공간을 차지한다. 다른 코어의 demand를 늦추는 간섭까지 보아야 한다. 정확도가 높아도 이미 bandwidth가 포화돼 있으면 전체 이득이 작을 수 있다.

## 압축은 표현과 저장 위치를 바꾼다

cache line 압축은 같은 물리 공간에 더 많은 논리 line을 담거나 전송량을 줄인다. [Base-Delta-Immediate](/arch/papers/doc/Reading_List_By_Domain#paper-bd78641ce3f65433)는 값들의 차이가 작을 때 base와 짧은 delta로 표현한다. 손실 없는 압축이며 양자화와 다르다. 압축되지 않는 line의 fallback, tag·metadata·segment 배치와 압축/해제 지연이 필요하다.

page/메모리 압축은 가변 크기 객체의 위치를 찾아가는 주소 변환·재배치·동시 갱신을 추가로 다룬다. cache 압축을 켰다고 외부 메모리 bus의 전송 byte가 자동 감소하는 것도 아니다. 어느 구간까지 압축 상태를 유지하는지 확인한다.

## 함께 적용할 때

압축으로 실효 용량이 늘면 prefetch의 cache pollution 양상이 바뀌고, prefetch 증가가 압축/해제 처리율을 압박할 수 있다. 두 기법의 이득을 독립적인 배율로 곱하지 않는다.

## TODO(검증 필요)

- 동일 workload에서 accuracy·coverage·timeliness·pollution·대역폭을 함께 측정한다.
- BDI의 encoding 선택·metadata 비용과 압축되지 않는 입력의 지연을 원문·모델로 대조한다.
