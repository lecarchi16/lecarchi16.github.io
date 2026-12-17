---
id: 08-03_Accelerator_Sparsity
title: 가속기 희소성(Sparsity)
type: concept
domain: [ai-accel]
status: draft
related: ["08-02_AI_Accelerators", "10-03_Low_Precision_Formats", "08-07_DSA_Sparse_Matrix_Graph"]
source: ["03_NPU.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/03_NPU.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2017_Parashar_SCNN.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2019_Parashar_Timeloop.pdf"]
---

# 가속기 희소성(Sparsity)

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 0의 개수와 이용 가능한 규칙성

희소성은 값이 0이거나 생략 가능한 구조를 이용하는 것이다. 비구조적 pruning은 임의 위치의 weight를 없애고, 구조적 pruning은 channel·block 등 묶음을 제거한다. N:M은 작은 그룹 안에서 nonzero 수를 제한하는 중간 방식이다. weight 희소성과 입력에 따라 바뀌는 activation 희소성도 구분한다. [NPU 계보 3](/arch/papers/03_NPU).

구조적 희소성은 기존 dense kernel의 차원을 줄이기 쉬운 대신 모델의 표현력을 크게 바꿀 수 있다. 비구조적 희소성은 많은 0을 만들더라도 위치 처리와 불규칙 접근의 비용이 커질 수 있다. 특정 비율의 0이 있다고 모든 하드웨어에서 같은 가속이 나오지는 않는다.

## 압축 표현과 손익

<figure>
<svg viewBox="0 0 700 180" role="img" aria-label="2x4 희소 행렬을 dense로 다 저장하는 경우와 CSR로 0을 생략해 nonzero만 저장하는 경우 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">2×4 행렬 (0이 5개, nonzero 3개)</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="28" width="40" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="40" y="49">3</text>
  <rect x="60" y="28" width="40" height="34" fill="var(--inset)" stroke="var(--line-2)"/><text x="80" y="49">0</text>
  <rect x="100" y="28" width="40" height="34" fill="var(--inset)" stroke="var(--line-2)"/><text x="120" y="49">0</text>
  <rect x="140" y="28" width="40" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="160" y="49">7</text>
  <rect x="20" y="62" width="40" height="34" fill="var(--inset)" stroke="var(--line-2)"/><text x="40" y="83">0</text>
  <rect x="60" y="62" width="40" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="80" y="83">2</text>
  <rect x="100" y="62" width="40" height="34" fill="var(--inset)" stroke="var(--line-2)"/><text x="120" y="83">0</text>
  <rect x="140" y="62" width="40" height="34" fill="var(--inset)" stroke="var(--line-2)"/><text x="160" y="83">0</text>
</g>
<text x="20" y="120" font-size="9" fill="var(--sub)">dense 저장: 8칸 전부 저장(0 포함)</text>
<text x="300" y="18" font-size="11" font-weight="700" fill="var(--fg)">CSR — nonzero만 + 위치 정보</text>
<rect x="300" y="28" width="380" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="490" y="48" text-anchor="middle" font-size="9" fill="var(--fg)">values: [3, 7, 2]</text>
<rect x="300" y="62" width="380" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="490" y="82" text-anchor="middle" font-size="9" fill="var(--fg)">col_index: [0, 3, 1]</text>
<rect x="300" y="96" width="380" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="490" y="116" text-anchor="middle" font-size="9" fill="var(--fg)">row_ptr: [0, 2, 3, ...]</text>
<text x="490" y="140" text-anchor="middle" font-size="8.5" fill="var(--sub)">값 3개는 줄었지만 index·pointer 비용이 따로 붙는다</text>
</svg>
<figcaption class="figcap">그림 — dense는 0도 전부 저장하지만(왼쪽), CSR은 nonzero 값만 저장하고 그 위치를 index·pointer로 따로 기록한다(오른쪽) — 희소도가 낮으면 이 index 비용이 저장 이득을 상쇄할 수 있다</figcaption>
</figure>

CSR은 row pointer·column index·nonzero value, COO는 좌표와 값을 저장한다. block sparse는 index 비용을 여러 값에 분산하지만 block 내부의 0도 계산할 수 있다. 압축률에는 값뿐 아니라 index·pointer·정렬 padding을 포함한다.

계산 예: 16비트 값과 16비트 index를 nonzero마다 저장한다면, row pointer 등을 제외해도 압축 크기는 대략 $32d$비트/원소다. density $d=0.5$이면 dense 16비트와 같아 저장 이득이 없다. 희소 연산의 이상적인 $1/d$ 가속에는 decoding·선택·누산·불균형·전송 비용이 빠져 있다.

## 전용 데이터플로

[SCNN](/arch/papers/doc/Reading_List_By_Domain#paper-6f9ea2de0a6ab848)은 weight와 activation을 압축 상태로 공급하고 유효 곱을 모으는 전용 데이터플로를 제안한다. nonzero 곱의 결과를 올바른 출력 위치로 보내고 누산해야 하므로 단순 zero-skip switch만 추가하는 설계가 아니다.

설계 시에는 PE별 nonzero 수의 편차, accumulator 충돌, metadata bandwidth, 압축/해제 위치, dense fallback을 함께 본다. 매우 작은 layer나 낮은 희소도에서는 dense 경로가 더 나을 수 있다. [Timeloop](/arch/papers/doc/Reading_List_By_Domain#paper-b961c737f25cfe64) 같은 평가 관점에서는 하드웨어와 mapping 가정을 나눠 기록한다.

## 양자화와 그래프 가속의 차이

[[10-03_Low_Precision_Formats]]은 값 하나의 비트 수를 줄인다. 희소성은 저장·수행할 원소 수를 줄이며 두 방법을 결합할 수 있다. 다만 값이 작아질수록 index의 상대 비용이 커진다. [[08-07_DSA_Sparse_Matrix_Graph]]는 희소 패턴이 원래 문제의 구조인 그래프·희소 행렬로 범위를 넓힌다.

평가는 정확도·모델 크기·실제 지연·에너지와 함께 수행한 유효/실제 연산 수를 보고한다. dense-equivalent TOPS만으로 실제 처리율을 주장하지 않는다.

## TODO(검증 필요)

- 같은 정확도 조건에서 dense·block sparse·비구조적 sparse의 metadata 포함 크기와 실제 지연을 비교한다.
- 상용 sparse tensor 명령의 N:M·정밀도·축 제한은 목표 제품 문서로 확인한다.
