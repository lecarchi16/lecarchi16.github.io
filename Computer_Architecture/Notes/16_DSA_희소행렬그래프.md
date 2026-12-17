---
id: 16_DSA_희소행렬그래프
title: DSA — 희소 행렬·그래프 전용기
type: concept
domain: [processor]
status: draft
related: ["01_DSA_도메인특화아키텍처", "03_가속기_희소성"]
source: ["16_DSA.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/16_DSA.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2018_Pal_OuterSPACE.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Xu_X-SET.pdf"]
---

# DSA — 희소 행렬·그래프 전용기

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## dense MAC array만으로 풀기 어려운 이유

dense GEMM은 규칙적인 tile·재사용을 활용한다. 희소 행렬과 그래프는 index에 따라 접근하고 행·vertex마다 작업량이 다르다. 유효 연산이 적어도 index 처리·load 지연·작업 불균형 때문에 느릴 수 있다. [[01_DSA_도메인특화아키텍처]], [DSA 계보 2](/arch/papers/16_DSA).

SpMV는 sparse matrix×vector, SpMM은 sparse×dense matrix, SpGEMM은 sparse×sparse matrix다. 마지막은 출력의 위치·크기까지 입력 패턴에 의존할 수 있다. 셋을 동일한 sparse kernel로 평가하지 않는다.

## 포맷·병렬화·누산 위치

CSR은 행별 순회에 편하지만 긴 행과 짧은 행의 편차가 생긴다. COO는 nonzero 단위 분배가 쉽지만 같은 출력 위치의 충돌 처리가 필요하다. block 포맷은 규칙성을 얻는 대신 block 내부 0을 처리할 수 있다.

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="row 길이가 들쭉날쭉한 희소행렬을 row 기반으로 PE에 분배하면 생기는 불균형과 nonzero 기반 분배의 균등함 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">row 기반 분배 — row 길이 편차 그대로</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="28" width="30" height="20" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="35" y="42">PE0</text>
  <rect x="20" y="52" width="150" height="20" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/><text x="95" y="66">row0: nz 1개</text>
  <rect x="20" y="78" width="30" height="20" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="35" y="92">PE1</text>
  <rect x="20" y="102" width="300" height="20" fill="var(--mem)" fill-opacity="0.3" stroke="var(--mem)"/><text x="170" y="116">row1: nz 8개 — PE0보다 8배 오래 걸림</text>
</g>
<text x="400" y="18" font-size="11" font-weight="700" fill="var(--fg)">nonzero 기반 분배 — 작업량을 균등하게</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="400" y="28" width="30" height="20" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="415" y="42">PE0</text>
  <rect x="400" y="52" width="130" height="20" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="465" y="66">row0 전체+row1 일부</text>
  <rect x="400" y="78" width="30" height="20" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="415" y="92">PE1</text>
  <rect x="400" y="102" width="130" height="20" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="465" y="116">row1 나머지</text>
</g>
<text x="465" y="140" text-anchor="middle" font-size="8" fill="var(--sub)">균등한 대신 한 row가 두 PE에 걸치면 segmented reduction이 필요</text>
</svg>
<figcaption class="figcap">그림 — row 기반 분배는 단순하지만 긴 row를 만난 PE가 전체를 지연시킨다(왼쪽). nonzero 기반 분배는 작업량을 맞추지만 row가 PE 경계를 넘으면 합산을 따로 처리해야 한다(오른쪽)</figcaption>
</figure>

- row 기반 분배: 출력 소유권이 단순하지만 row 길이 편차가 문제다.
- nonzero 기반 분배: 작업량을 맞추기 쉽지만 segmented reduction·atomic·merge 비용이 생긴다.
- outer product: 입력 nonzero 재사용을 늘릴 수 있지만 중간 product의 이동·정렬·누산이 커질 수 있다.

[OuterSPACE](/arch/papers/doc/Reading_List_By_Domain#paper-c7e6ec70b5cf6bab)는 곱셈과 누산을 분리한 outer-product 방식의 대표 사례다. “nonzero만 곱한다” 이후의 자료 흐름까지 추적해야 한다.

## 그래프·GNN의 추가 특성

GNN의 이웃 집계는 edge를 따라 feature를 gather하고 목적 vertex에 reduce하는 과정이다. feature 차원·degree 분포·hub·graph 재배열·sampling이 메모리와 부하 균형을 바꾼다. feature 변환의 dense GEMM과 aggregation의 sparse 접근은 병목이 다를 수 있다. 두 단계의 순서를 바꾸려면 연산의 의미·비선형 함수·정규화 조건이 보존되는지 확인한다.

그래프 pattern matching은 adjacency list 교집합·분기·탐색 상태를 다룬다. [X-SET](/arch/papers/doc/Reading_List_By_Domain#paper-7616e2158cc8dbc0)은 순서와 병렬 intersection 유닛을 보는 연결점이다. 고정 buffer보다 큰 입력의 fallback과 CPU 전처리 비용도 가속 경계에 포함한다.

## 설계·평가의 핵심

memory access와 execution을 분리하고 많은 outstanding 요청·local buffer·압축 index·재배열·동적 작업 분배로 지연을 숨길 수 있다. 그러나 전처리·변환·복원 비용과 정확한 결과 검증이 필요하다. [[03_가속기_희소성]]의 pruning과 달리 이 노트에서는 희소 구조 자체가 입력 문제의 일부일 수 있다.

## TODO(검증 필요)

- 같은 크기라도 degree·nonzero 분포가 다른 입력에서 전처리 포함 시간·중간 product 크기·PE별 편차를 비교한다.
- OuterSPACE·X-SET의 accumulator·buffer·host 책임을 원문 도식과 대조한다.
