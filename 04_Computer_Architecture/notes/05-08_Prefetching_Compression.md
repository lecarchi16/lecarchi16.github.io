---
id: 05-08_Prefetching_Compression
title: 메모리 프리페치 · 압축
type: concept
domain: [memory]
status: draft
related: ["05-01_Cache_Memory_Hierarchy", "04-03_Branch_Prediction", "01-03_Sequential_Logic"]
source: ["04_Memory.md 계보4", "Study/CS/Computer_Architecture/_Papers/pdfs/1995_Chen_Effective_Hardware-Based_Data.pdf (III.B Reference Prediction Table)", "Study/CS/Computer_Architecture/_Papers/maps/04_Memory.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2007_Srinath_Feedback_Directed_Prefetching.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Ainsworth_Triangel.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2012_Pekhimenko_Base-delta-immediate_compression.pdf"]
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

### stride 예측기는 항목마다 FSM을 둔다

고전적인 stride 예측기(Chen·Baer의 reference prediction table)는 load 명령의 PC로 찾는 표다. 항목마다 직전 주소(prev), 간격(stride), 그리고 4상태 FSM의 상태를 저장한다. 같은 load가 다시 실행될 때 실제 주소가 `prev + stride`와 같으면 "맞음", 다르면 "틀림"이 이 FSM의 입력이다.

<figure style="overflow-x:auto">
<svg style="min-width:600px" viewBox="0 0 700 310" role="img" aria-label="stride 예측 표 항목의 4상태 FSM. initial, transient, steady, no-pred 네 상태가 예측이 맞았는지 틀렸는지에 따라 전이한다">
<defs><marker id="rptA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--fg)"/></marker><marker id="rptB" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--sub)"/></marker></defs>
<circle cx="110" cy="130" r="36" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/>
<text x="110" y="127" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">initial</text>
<text x="110" y="144" text-anchor="middle" font-size="10" fill="var(--sub)">처음</text>
<circle cx="330" cy="55" r="36" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/>
<text x="330" y="52" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">transient</text>
<text x="330" y="69" text-anchor="middle" font-size="10" fill="var(--sub)">간격 바뀜</text>
<circle cx="550" cy="130" r="36" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="2"/>
<text x="550" y="127" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">steady</text>
<text x="550" y="144" text-anchor="middle" font-size="10" fill="var(--sub)">안정</text>
<circle cx="330" cy="215" r="36" fill="var(--card)" stroke="var(--line-2)" stroke-width="2"/>
<text x="330" y="212" text-anchor="middle" font-size="13" font-weight="600" fill="var(--fg)">no-pred</text>
<text x="330" y="229" text-anchor="middle" font-size="10" fill="var(--sub)">예측 안 함</text>
<path d="M146,122 H512" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#rptA)"/>
<text x="230" y="116" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">맞음</text>
<path d="M514,140 H148" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#rptB)"/>
<text x="230" y="156" text-anchor="middle" font-size="12" fill="var(--sub)">틀림</text>
<path d="M134,103 Q190,55 292,52" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#rptB)"/>
<text x="196" y="66" text-anchor="middle" font-size="12" fill="var(--sub)">틀림</text>
<path d="M368,52 Q470,55 526,103" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#rptA)"/>
<text x="466" y="66" text-anchor="middle" font-size="12" font-weight="600" fill="var(--fg)">맞음</text>
<path d="M318,91 V177" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#rptB)"/>
<text x="310" y="172" text-anchor="end" font-size="12" fill="var(--sub)">틀림</text>
<path d="M342,179 V93" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#rptA)"/>
<text x="350" y="172" font-size="12" font-weight="600" fill="var(--fg)">맞음</text>
<path d="M584,118 C632,96 632,164 584,142" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#rptA)"/>
<text x="640" y="134" font-size="12" font-weight="600" fill="var(--fg)">맞음</text>
<path d="M318,249 C296,298 364,298 342,249" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#rptB)"/>
<text x="372" y="292" font-size="12" fill="var(--sub)">틀림</text>
<text x="16" y="302" font-size="11" fill="var(--sub)">강조 테두리 = prefetch를 내는 상태</text>
</svg>
<figcaption class="figcap">그림 — stride 예측 표 항목의 4상태 FSM. no-pred만 prefetch를 멈춘다. steady에서 한 번 틀려도 initial로 물러날 뿐 prefetch는 계속한다.</figcaption>
</figure>

| 현재 상태 | 맞음 → | 틀림 → | 틀렸을 때 stride |
|---|---|---|---|
| initial | steady | transient | 새 간격으로 바꿈 |
| transient | steady | no-pred | 새 간격으로 바꿈 |
| steady | steady | initial | **그대로 둠** |
| no-pred | transient | no-pred | 새 간격으로 바꿈 |

- 처음 보는 load는 `stride = 0`, 상태 initial로 표에 들어간다. 어느 경우든 `prev`는 이번 주소로 바꾼다.
- 갱신 뒤 상태가 no-pred가 아니면 `prev + stride`를 prefetch한다.
- steady에서 틀렸을 때 stride를 그대로 두는 것이 핵심이다. 한 번 튄 접근 때문에 잘 배운 간격을 버리지 않는다. 2비트 포화 카운터의 "강한 상태"와 같은 이력 효과다([[04-03_Branch_Prediction]]).

**예**: 같은 load가 주소 1000, 1008, 1016, 1024 순으로 접근할 때

| 접근 | 예측(`prev + stride`) | 판정 | 갱신 뒤 상태 · stride | prefetch |
|---|---|---|---|---|
| 1000 | (항목 없음) | – | initial · 0 | – |
| 1008 | 1000 | 틀림 | transient · 8 | 1016 |
| 1016 | 1016 | 맞음 | steady · 8 | 1024 |
| 1024 | 1024 | 맞음 | steady · 8 | 1032 |

- FSM 일반은 [[01-03_Sequential_Logic]].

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
