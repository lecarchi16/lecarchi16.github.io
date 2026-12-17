---
id: 16_DSA_암호SAT비전전용기
title: DSA — 암호·SAT·비전 전용기
type: concept
domain: [processor]
status: draft
related: ["01_DSA_도메인특화아키텍처", "09_FHE_동형암호", "16_DSA_희소행렬그래프"]
source: ["16_DSA.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/16_DSA.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2020_Riazi_HEAX.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Tao_VeriSAT.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Shimizu_SweepLSD.pdf"]
---

# DSA — 암호·SAT·비전 전용기

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 전용화할 대상을 먼저 찾는다

<figure>
<svg viewBox="0 0 760 170" role="img" aria-label="암호(모듈러 연산 병렬화)·SAT(CDCL 반복 루프)·비전(line buffer 스트리밍)이 서로 다른 병목을 전용화하는 세 모델 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">암호 — 모듈러 연산 다층 병렬화</text>
<rect x="20" y="28" width="210" height="100" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="125" y="55" text-anchor="middle" font-size="9.5" fill="var(--fg)">RNS residue별</text>
<text x="125" y="72" text-anchor="middle" font-size="9.5" fill="var(--fg)">modular arithmetic</text>
<text x="125" y="92" text-anchor="middle" font-size="9.5" fill="var(--fg)">+ NTT butterfly</text>
<text x="125" y="109" text-anchor="middle" font-size="9.5" fill="var(--fg)">+ key switching</text>
<text x="270" y="18" font-size="11" font-weight="700" fill="var(--fg)">SAT — CDCL 반복 루프</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="270" y="28" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="315" y="45">decision</text>
  <rect x="370" y="28" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="415" y="45">propagation</text>
  <rect x="270" y="64" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="315" y="81">conflict 분석</text>
  <rect x="370" y="64" width="90" height="26" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="415" y="81">learned clause</text>
</g>
<path d="M360 41 H370 M460 41 C 470 55 470 60 460 64 M360 77 H370 M270 77 C 260 60 260 45 270 41" stroke="var(--sub)" stroke-width="1.1" fill="none"/>
<text x="365" y="112" text-anchor="middle" font-size="8.5" fill="var(--sub)">watched literal로 반복마다 clause 전수탐색 안 함</text>
<text x="540" y="18" font-size="11" font-weight="700" fill="var(--fg)">비전(ISP) — line buffer 스트리밍</text>
<rect x="540" y="28" width="200" height="30" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="640" y="48" text-anchor="middle" font-size="9" fill="var(--fg)">들어오는 raw row 스트림</text>
<rect x="540" y="66" width="200" height="30" fill="var(--cmp)" fill-opacity="0.15" stroke="var(--cmp)" stroke-dasharray="3 3"/>
<text x="640" y="86" text-anchor="middle" font-size="9" fill="var(--fg)">line buffer(최근 N행만 보관)</text>
<text x="640" y="112" text-anchor="middle" font-size="8.5" fill="var(--sub)">frame 전체를 안 저장해도 근방 연산 가능</text>
</svg>
<figcaption class="figcap">그림 — 세 도메인은 전혀 다른 구조를 전용화한다: 암호는 모듈러 연산의 다층 병렬성, SAT는 반복 탐색 루프의 상태 추적, 비전은 스트리밍 데이터의 근방 접근</figcaption>
</figure>

전용기는 반복되는 연산·자료구조·상태 갱신의 규칙을 하드웨어에 반영한다. 암호·SAT·비전은 모두 DSA지만, 모듈러 산술·불규칙 탐색·streaming pixel이라는 서로 다른 병목을 갖는다. [[01_DSA_도메인특화아키텍처]], [DSA 계보 3](/arch/papers/16_DSA).

## 암호 가속기

AES 같은 고정 연산의 block cipher 가속과 [[09_FHE_동형암호]]의 큰 polynomial 연산은 다르다. FHE에서는 RNS residue별 modular arithmetic·NTT butterfly·key switching의 병렬성을 활용한다. [HEAX](/arch/papers/doc/Reading_List_By_Domain#paper-6f5dce821a8153bc)는 이 여러 수준의 병렬화를 FPGA 구조로 연결한 사례다.

NTT 유닛 처리율만 높여도 key·ciphertext를 제때 공급하지 못하면 전체는 빨라지지 않는다. scheme·보안 매개변수·지원 연산·host 처리·외부 메모리 이동을 함께 비교한다. 암호화 연산이 빠른 것과 보안 검증이 끝난 것은 별개다.

## SAT solver

SAT는 CNF clause들을 만족시키는 Boolean assignment를 찾는다. 현대 CDCL solver는 decision→unit propagation→conflict analysis→learned clause→backjump를 반복한다. watched literal은 clause 전체를 매번 훑지 않도록 후보 literal의 상태를 추적한다.

[VeriSAT](/arch/papers/doc/Reading_List_By_Domain#paper-44c2dadee9ef77d3)는 solver를 합성 가능한 SystemVerilog로 구현하고 watch 자료구조·동시 propagation·clause learning을 하드웨어에 맞춘 사례다. 병렬 propagation은 assignment·watch list·clause 상태의 충돌과 read-after-write 순서를 처리해야 한다. multiplier를 늘리는 dense accelerator와 다른 설계 문제다. 특정 benchmark의 가속을 SAT 전체의 보장으로 해석하지 않는다.

## ISP와 streaming 비전

ISP는 sensor raw의 보정·demosaic·색 변환·denoise 등을 흐름에 맞춰 처리한다. 실제 순서와 알고리즘은 제품별로 다르다. 근방 연산은 line buffer로 frame 전체 저장을 줄일 수 있지만 필요한 행 수·경계·비트 폭·처리율을 설계해야 한다.

[SweepLSD](/arch/papers/doc/Reading_List_By_Domain#paper-64189f09c9ddb6ba)는 충분통계와 종료 사건을 이용해 저장량을 줄이는 line-segment detector 사례다. 일반 ISP의 표준 고정 단계로 취급하지 않는다. frame 단위 지연·pixel/clock·최종 검출 품질을 함께 평가한다.

## 공통 평가 기준

host 호출·입력 변환·메모리·fallback·출력 검증을 포함한 종단간 비용을 본다. [[16_DSA_희소행렬그래프]]처럼 불규칙한 상태에서는 자원 수보다 접근·동기화·buffer 수명이 먼저 병목이 될 수 있다.

## TODO(검증 필요)

- HEAX의 key-switch 자료 흐름, VeriSAT의 상태 충돌 처리, SweepLSD의 저장 불변식을 원문 예제로 추적한다.
- benchmark·FPGA clock·입력 크기·정확도 조건이 같은 경우에만 가속 수치를 추가한다.
