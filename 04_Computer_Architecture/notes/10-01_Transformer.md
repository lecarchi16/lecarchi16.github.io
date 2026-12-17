---
id: 10-01_Transformer
title: AI 트랜스포머 — 어텐션과 인코더·디코더
type: concept
domain: [ai-accel]
status: draft
---

# AI 트랜스포머 — 어텐션과 인코더·디코더
> 시퀀스 안 모든 토큰 쌍의 관계를 행렬곱(어텐션)으로 한 번에 계산하는 신경망 구조(2017). 오늘날 거의 모든 LLM의 골격이며, 어텐션의 제곱 연산과 KV 캐시의 선형 증가가 AI 하드웨어 병목의 원인 변수다.

## 무엇인가
RNN은 토큰을 한 개씩 순서대로 처리해야 해서 GPU의 병렬성을 못 살렸다. 트랜스포머("Attention Is All You Need", 2017)의 답: 순차 의존을 없애고 **시퀀스 전체를 큰 행렬곱으로 한 번에** 처리한다. 하드웨어 친화성이 채택 이유의 절반이다.

- **어텐션 — 토큰이 무엇을 참조하나.**
  - **세 갈래 사영** — **Q**(질의 — 내가 찾는 것), **K**(키 — 각 토큰의 색인), **V**(값 — 실제 내용).
  - **계산** — 토큰의 Q를 모든 토큰의 K와 내적해 유사도($QK^T/\sqrt{d}$) → softmax로 가중치화 → V를 가중합.
  - **의미** — 각 토큰이 **시퀀스의 어떤 토큰을 얼마나 참조할지를 내용 기반으로 스스로 결정**. 이 사영을 여러 벌 병렬로 두는 것이 멀티헤드.
- **인코더 vs 디코더.**
  - **인코더** — 마스크 없이 **전 위치를 양방향 참조**, 문장 전체를 보고 이해하는 용도(BERT류: 분류·검색 임베딩).
  - **디코더** — **인과 마스크(하삼각)**로 각 토큰이 자기 이전(과거)만 참조하게 막는다 — "다음 토큰 예측"으로 학습·생성하려면 미래를 컨닝하면 안 되기 때문.
  - **현대 표준** — GPT 이후 현대 LLM은 사실상 전부 디코더 전용.
- **KV 캐시가 왜 생기나.**
  - **필요** — 생성은 토큰을 하나씩 덧붙이는 자기회귀 과정인데, 매 스텝의 어텐션은 **과거 전 토큰의 K·V**를 필요로 한다.
  - **해법** — 매번 재계산하면 중복이므로 한 번 계산한 K·V를 저장해 재사용 = KV 캐시.
  - **비용** — 크기는 (레이어 수 × 토큰 수 × K·V 두 벌)에 비례해 **시퀀스 길이에 선형 증가**, HBM 용량·대역폭을 동시에 잠식.

<figure>
<svg viewBox="0 0 800 262" role="img" aria-label="어텐션 마스크 대비 — 인코더 전 위치 참조 vs 디코더 하삼각 마스크">
<text x="198" y="24" text-anchor="middle" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">인코더 — 전 위치 참조 (양방향)</text>
<text x="538" y="24" text-anchor="middle" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">디코더 — 인과 마스크 (하삼각)</text>
<text x="141" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K1</text>
<text x="169" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K2</text>
<text x="197" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K3</text>
<text x="225" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K4</text>
<text x="253" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K5</text>
<text x="116" y="73" text-anchor="end" font-size="10" fill="var(--sub)">Q1</text>
<text x="116" y="101" text-anchor="end" font-size="10" fill="var(--sub)">Q2</text>
<text x="116" y="129" text-anchor="end" font-size="10" fill="var(--sub)">Q3</text>
<text x="116" y="157" text-anchor="end" font-size="10" fill="var(--sub)">Q4</text>
<text x="116" y="185" text-anchor="end" font-size="10" fill="var(--sub)">Q5</text>
<rect x="128" y="56" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="156" y="56" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="184" y="56" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="212" y="56" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="240" y="56" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="128" y="84" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="156" y="84" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="184" y="84" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="212" y="84" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="240" y="84" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="128" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="156" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="184" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="212" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="240" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="128" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="156" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="184" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="212" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="240" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="128" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="156" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="184" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="212" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="240" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="481" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K1</text>
<text x="509" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K2</text>
<text x="537" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K3</text>
<text x="565" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K4</text>
<text x="593" y="48" text-anchor="middle" font-size="10" fill="var(--sub)">K5</text>
<text x="456" y="73" text-anchor="end" font-size="10" fill="var(--sub)">Q1</text>
<text x="456" y="101" text-anchor="end" font-size="10" fill="var(--sub)">Q2</text>
<text x="456" y="129" text-anchor="end" font-size="10" fill="var(--sub)">Q3</text>
<text x="456" y="157" text-anchor="end" font-size="10" fill="var(--sub)">Q4</text>
<text x="456" y="185" text-anchor="end" font-size="10" fill="var(--sub)">Q5</text>
<rect x="468" y="56" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="496" y="56" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="524" y="56" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="552" y="56" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="580" y="56" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="468" y="84" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="496" y="84" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="524" y="84" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="552" y="84" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="580" y="84" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="468" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="496" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="524" y="112" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="552" y="112" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="580" y="112" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="468" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="496" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="524" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="552" y="140" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="580" y="140" width="26" height="26" rx="3" fill="none" stroke="var(--line-2)" stroke-dasharray="2 2"/>
<rect x="468" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="496" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="524" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="552" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="580" y="168" width="26" height="26" rx="3" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="628" y="100" font-size="10" fill="var(--sub)">실선 = 참조 가능</text>
<text x="628" y="116" font-size="10" fill="var(--sub)">점선 = 미래 차단</text>
<text x="628" y="132" font-size="10" fill="var(--sub)">각 Q행은 과거까지만</text>
<text x="400" y="212" text-anchor="middle" font-size="10" fill="var(--sub)">행 = 질의하는 토큰(Q) · 열 = 참조되는 토큰(K) — 5토큰 예시</text>
<rect x="16" y="220" width="768" height="34" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="241" text-anchor="middle" font-size="11" fill="var(--fg)">생성 = 마지막 행(Q5)을 매 스텝 반복하는 일 — 과거 전 토큰의 K·V가 매번 필요 → 재계산 대신 저장 = KV 캐시</text>
</svg>
<figcaption class="figcap">그림 — 인코더는 5×5 전 칸을 계산(양방향), 디코더는 하삼각만 계산(인과 마스크). 점선 칸 = 미래 토큰 차단</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **연산은 제곱, 메모리는 선형 — 병목의 이중 구조.** 어텐션 연산량은 시퀀스 길이 n의 **제곱**(모든 토큰 쌍), KV 캐시는 n에 **선형**으로 는다. 짧은 시퀀스에선 FFN의 가중치 GEMM이, 긴 컨텍스트에선 어텐션과 KV 캐시가 지배 — 컨텍스트 길이 경쟁이 곧 메모리 계층 문제인 이유.
- **n×n 중간 행렬이 SRAM에 안 들어간다.** 소박한 구현은 어텐션 점수 행렬(n×n)을 HBM에 쓰고 다시 읽는다. FlashAttention(2022)은 이걸 타일 단위로 SRAM 안에서 처리하고 필요하면 재계산해 **HBM 왕복 자체를 제거**한 IO-인지 커널 — "연산을 더 해서 메모리 접근을 줄이는" 하드웨어 인지 재설계의 교과서 사례다.
- **KV 캐시 = 서빙의 실질 지배 변수.** 배치·컨텍스트를 늘릴수록 KV 캐시가 HBM 용량을 잠식해 배치 크기 상한을 정하고, decode 스텝마다 전부 다시 읽혀 대역폭도 소비. 공격 지점이 셋으로 갈렸다:
  - **관리** — vLLM PagedAttention: OS 페이징처럼 블록 단위 할당.
  - **다이어트** — MQA·GQA: K·V 헤드 공유, DeepSeek MLA: 저랭크 압축.
  - **커널** — FlashAttention 계열.
- **알고리즘–하드웨어 공진화의 표본.** 트랜스포머는 GPU 병렬성 덕에 이겼고, 이제는 트랜스포머의 병목(어텐션 IO·KV 캐시)이 커널·서빙 시스템·칩 설계(추론 전용 NPU·PIM)를 다시 규정한다. 메모리/PIM·가속기 트랙에서 이 구조를 알아야 하는 이유가 이 되먹임 고리다.

## 핵심 구조
디코더 블록 = 어텐션 + FFN을 잔차 연결로 감싼 것 × N층. 구성 요소별 하드웨어 특성:

| 구성 요소 | 하는 일 | 연산 특성 | 메모리 특성 |
|---|---|---|---|
| 임베딩 | 토큰 ID → 벡터 | 조회 수준 | 어휘 크기에 비례하는 테이블 |
| 셀프어텐션 | 토큰 간 참조 가중합 | $QK^T\cdot\text{softmax}\cdot V$ — n 제곱 | n×n 중간 행렬(FlashAttention의 표적) + KV 캐시 읽기 |
| FFN | 위치별 2층 GEMM | 표준 구성에서 파라미터의 약 2/3 | decode 시 가중치 재로드의 최대 지분 |
| 잔차·정규화 | 신호 보존·학습 안정화 | 원소별 연산(가벼움) | 커널 융합 대상 |

| | 인코더 (BERT류) | 디코더 (GPT류) |
|---|---|---|
| 마스크 | 없음 — 전 위치 양방향 | 인과(하삼각) — 과거만 |
| 용도 | 이해·분류·검색 임베딩 | 생성 — 현대 LLM 표준 |
| 추론 형태 | 시퀀스 1회 통과 | 자기회귀 — 토큰마다 스택 전체 통과 |
| KV 캐시 | 불필요 | 필수 — 길이에 선형 증가 |

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="디코더 블록 구조 — 임베딩, 마스크드 셀프어텐션과 KV 캐시, FFN, 자기회귀 루프">
<defs><marker id="at2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="260" y="16" width="280" height="34" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="38" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">토큰 임베딩 + 위치 정보</text>
<line x1="400" y1="50" x2="400" y2="62" stroke="var(--sub)" marker-end="url(#at2)"/>
<rect x="240" y="64" width="320" height="150" rx="8" fill="none" stroke="var(--line-2)" stroke-dasharray="4 3"/>
<text x="256" y="82" font-size="10" fill="var(--sub)">디코더 블록 ×N (수십 층 반복)</text>
<rect x="270" y="90" width="260" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="108" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">마스크드 셀프어텐션</text>
<text x="400" y="124" text-anchor="middle" font-size="10" fill="var(--sub)">Q·K·V 사영 → 과거 참조 가중합</text>
<line x1="400" y1="134" x2="400" y2="146" stroke="var(--sub)" marker-end="url(#at2)"/>
<rect x="270" y="150" width="260" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="168" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">FFN (2층 GEMM)</text>
<text x="400" y="184" text-anchor="middle" font-size="10" fill="var(--sub)">블록 파라미터의 대부분 차지</text>
<text x="400" y="208" text-anchor="middle" font-size="10" fill="var(--sub)">잔차 연결·정규화는 생략</text>
<line x1="400" y1="214" x2="400" y2="224" stroke="var(--sub)" marker-end="url(#at2)"/>
<rect x="260" y="226" width="280" height="34" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="248" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">선형층 + softmax → 다음 토큰</text>
<rect x="600" y="90" width="184" height="60" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="692" y="110" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">KV 캐시</text>
<text x="692" y="126" text-anchor="middle" font-size="10" fill="var(--sub)">과거 전 토큰의 K·V</text>
<text x="692" y="140" text-anchor="middle" font-size="10" fill="var(--sub)">HBM 상주 · 스텝마다 커짐</text>
<line x1="530" y1="102" x2="596" y2="102" stroke="var(--sub)" marker-end="url(#at2)"/>
<text x="563" y="96" text-anchor="middle" font-size="10" fill="var(--sub)">K·V 추가</text>
<line x1="600" y1="122" x2="534" y2="122" stroke="var(--sub)" marker-end="url(#at2)"/>
<text x="563" y="138" text-anchor="middle" font-size="10" fill="var(--sub)">전체 읽기</text>
<path d="M258 243 H120 V33 H254" fill="none" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#at2)"/>
<text x="20" y="128" font-size="10" fill="var(--sub)">자기회귀 —</text>
<text x="20" y="144" font-size="10" fill="var(--sub)">출력이 다음 입력</text>
<rect x="16" y="272" width="768" height="26" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="289" text-anchor="middle" font-size="11" fill="var(--fg)">매 토큰마다 스택 전체 통과 — 가중치 전부 + 커진 KV 캐시를 HBM에서 다시 읽는다 (decode가 대역폭 바운드인 이유)</text>
</svg>
<figcaption class="figcap">그림 — 디코더 전용 LLM의 한 스텝: 어텐션이 KV 캐시에 새 K·V를 쓰고 과거 전체를 읽는 접점이 메모리 병목의 진원</figcaption>
</figure>

## 현재 전선 (2026)
- **KV 캐시 다이어트의 주류화.** GQA는 신형 오픈 모델의 사실상 표준(Llama 2 70B부터 채택), DeepSeek MLA(2024)는 저랭크 압축으로 캐시를 자릿수 단위로 줄여 서빙 경제성을 바꿨다 — "어텐션 변형 = 메모리 최적화"가 모델 설계의 상수가 된 국면.
- **커널 전선의 세대 교체.** FlashAttention-3(Hopper 비동기·FP8, 2024)에 이어 FA-4가 차세대 GPU 표적으로 진행(`../../../_Papers/maps/03_NPU.md` 계보 2 커널 축).
- **장문맥 = 용량 전쟁.** 백만 토큰급 컨텍스트 상용화(Gemini 1.5 등)로 KV 캐시가 대역폭을 넘어 용량 바운드로 — prefill/decode 분리 서빙(Splitwise·DistServe)과 KV 중심 클러스터 운영(Mooncake)이 그 대응.
- **제곱 연산의 우회로 경쟁.** SSM(Mamba·Mamba-2), 어텐션+SSM 하이브리드(Jamba류), 학습 단계부터 희소화한 어텐션(DeepSeek NSA, 2025) — 전부 "n 제곱과 KV 캐시를 피하려는" 시도지만, 아직 풀 어텐션이 품질 기준점.
- **칩으로 내려온 어텐션.** 어텐션 전용 가속 유닛 연구(A3·SpAtten 계보)와 KV 캐시를 표적으로 한 PIM·근메모리 연산 제안이 이어진다 — 상위 문서 `../AI_가속기.md`·`../HBM.md`의 접점.

## 계보·논문 연결
- 관계 지도: `../../../_Papers/maps/03_NPU.md` **계보 2 "LLM 추론 서빙"** — 커널 축(FlashAttention → FA-2 → FA-3 → FA-4)과 시스템 축(vLLM → Sarathi → Splitwise·DistServe → Mooncake) 전체가 이 문서의 어텐션·KV 캐시 구조에서 파생된다. **계보 4 모델 진화 축**(Transformer 2017 → GPT-3 → LLaMA → DeepSeek-V2 MLA·V3)은 구조 자체의 변천.
- 도메인 큐 `../../../_Papers/domains/03_NPU.md`: Vaswani(Transformer)·Dao(FlashAttention 1–4)·Kwon(vLLM)·Ham(A3) 원논문 수집됨.
- 짝 문서: 같은 폴더 `AI_학습과_추론.md`(이 구조가 학습·추론에서 어떻게 다르게 돌아가나), 상위 폴더 `../AI_가속기.md`·`../HBM.md`.
- 인터랙티브 버전: cs-trends `/ai` 페이지(:8103)가 이 문서의 시각 버전이다.

## 1차 자료
### 로컬 수집본
경로는 이 문서(`Notes/Wiki/AI/`) 기준 상대경로.
- `../../../_Papers/pdfs/2017_Vaswani_Attention_All_You.pdf` — 원논문 "Attention Is All You Need". Q·K·V·멀티헤드·인코더-디코더 구조의 원전.
- `../../../_Papers/pdfs/2022_Dao_FlashAttention.pdf` — IO-인지 타일링 어텐션 커널. "n×n 행렬의 HBM 왕복 제거" 절의 근거.
- `../../../_Papers/pdfs/2024_Shah_FlashAttention-3.pdf` — Hopper 비동기·FP8 세대.
- `../../../_Papers/pdfs/2023_Kwon_Efficient_Memory_Management.pdf` — PagedAttention. KV 캐시 관리 축의 원전.

### 웹 1차 자료
- Attention Is All You Need: https://arxiv.org/abs/1706.03762
- BERT(인코더 계열 대표): https://arxiv.org/abs/1810.04805
- GPT-3(디코더 전용 스케일링): https://arxiv.org/abs/2005.14165
- DeepSeek-V2(MLA — KV 저랭크 압축): https://arxiv.org/abs/2405.04434
