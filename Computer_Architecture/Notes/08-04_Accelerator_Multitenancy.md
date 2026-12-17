---
id: 08-04_Accelerator_Multitenancy
title: AI 가속기 멀티테넌시
type: concept
domain: [ai-accel]
status: draft
related: ["08-02_AI_Accelerators", "07-03_GPU_Multitenancy"]
source: ["03_NPU.md 계보5", "Study/CS/Computer_Architecture/_Papers/maps/03_NPU.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2020_Ghodrati_Planaria.pdf"]
---

# AI 가속기 멀티테넌시

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 모델별 병목과 공유 자원

AI 서비스에서는 요청 크기·모델·layer 형태가 달라 큰 가속기 하나를 항상 채우기 어렵다. 여러 모델을 함께 실행해 활용률을 높일 수 있지만 PE array·SRAM·NoC·DRAM 대역폭·모델 weight 공간을 함께 배정해야 한다. 동일 모델의 batching과 서로 다른 모델의 동시 실행도 다른 문제다. [NPU 계보 5](/arch/papers/03_NPU).

## 시간 분할과 공간 분할

시간 분할은 array를 번갈아 사용한다. layer 경계나 더 작은 단위에서 전환할수록 응답성을 높일 수 있지만 상태 저장·weight 교체·미완료 연산 처리 비용이 생긴다. 공간 분할은 독립 subarray에서 여러 작업을 실행하며, 분할 크기에 맞는 데이터 공급·누산·동기화를 지원해야 한다.

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="PE array를 고정 분할하는 경우와 작업 크기에 맞춰 동적으로 재구성하는 architecture fission의 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">고정 분할 — 작은 작업엔 빈 영역 남음</text>
<rect x="20" y="28" width="300" height="100" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="30" y="38" width="130" height="80" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="95" y="82" text-anchor="middle" font-size="9.5" fill="var(--fg)">작업 A (꽉 채움)</text>
<rect x="170" y="38" width="140" height="80" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<rect x="170" y="38" width="60" height="80" fill="var(--mem)" fill-opacity="0.5" stroke="var(--mem)"/>
<text x="200" y="82" text-anchor="middle" font-size="9" fill="var(--fg)">작업 B</text>
<text x="270" y="82" text-anchor="middle" font-size="8.5" fill="var(--sub)">빈 영역</text>
<text x="400" y="18" font-size="11" font-weight="700" fill="var(--fg)">architecture fission — 작업 크기대로 재구성</text>
<rect x="400" y="28" width="280" height="100" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="410" y="38" width="130" height="80" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="475" y="82" text-anchor="middle" font-size="9.5" fill="var(--fg)">작업 A</text>
<rect x="550" y="38" width="60" height="38" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="580" y="60" text-anchor="middle" font-size="8.5" fill="var(--fg)">작업 B</text>
<rect x="550" y="80" width="60" height="38" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="580" y="102" text-anchor="middle" font-size="8.5" fill="var(--fg)">작업 C</text>
</svg>
<figcaption class="figcap">그림 — 고정 분할은 작은 작업에 빈 영역이 남지만(왼쪽), architecture fission은 array 경계 자체를 작업 크기에 맞춰 재구성한다(오른쪽) — 재구성 비용과 데이터 공급 복잡도가 그 대가다</figcaption>
</figure>

[Planaria](/arch/papers/doc/Reading_List_By_Domain#paper-036fceec75c626c8)는 작업에 따라 가속기 array를 동적으로 분할·결합하는 architecture fission을 제안한다. array의 기하 구조와 데이터 공급을 바꾸는 설계이며, 모든 NPU에 이미 있는 기능은 아니다. 분할 후 subarray를 각각 잘 채울 수 있어야 효과가 있다.

## 처리량·지연·공정성

요청 응답시간은 대기시간+실행시간+전환/전송 비용이다. 평균 처리량이 좋아져도 짧은 요청이 긴 layer 뒤에서 기다리면 SLO 위반이 늘 수 있다. 입장 제어·우선순위·예상 layer 시간·대역폭 제한을 조합한다. 예측이 틀릴 때의 fallback도 필요하다.

계산 예: 작업 A가 PE 75%와 메모리 대역폭 90%를 사용한다면, 나머지 PE 25%에 작업 B를 넣는 것만으로 전체가 선형 증가하지 않는다. 이미 메모리 여유가 적기 때문이다. 반대로 작은 layer를 서로 다른 subarray에 놓으면 array 내부의 빈 영역을 줄일 수 있다.

## GPU 공유와의 차이

[[07-03_GPU_Multitenancy]]의 GPU는 warp/block·register·shared memory 단위의 제약을 갖는다. NPU는 systolic/dataflow array와 명시적 tile 이동의 제약이 큰 경우가 많다. 둘 다 자원 간섭·SLO·보안 격리를 다루지만 GPU의 SM 분할 정책을 NPU의 array 분할과 같은 것으로 볼 수 없다. [[08-02_AI_Accelerators]]의 데이터플로가 출발점이다.

평가는 단독 대비 slowdown·SLO 위반율·throughput·메모리 사용량·에너지·재구성 비용을 함께 남긴다. 모델 도착 분포와 burst가 결과를 바꾸므로 고정된 layer 한 쌍의 결과만 서비스 전체에 일반화하지 않는다.

## TODO(검증 필요)

- Planaria 원문의 partition 제약·재구성 시간·데이터 공급 구조를 상세 도식과 대조한다.
- 혼합 모델 trace에서 독점·시간 분할·공간 분할을 같은 SLO 조건으로 비교한다.
