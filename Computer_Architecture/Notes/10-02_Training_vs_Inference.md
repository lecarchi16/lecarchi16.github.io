---
id: 10-02_Training_vs_Inference
title: AI 학습과 추론 — 같은 모델, 정반대 병목
type: concept
domain: [ai-accel]
status: draft
---

# AI 학습과 추론 — 같은 모델, 정반대 병목
> 학습은 전 토큰을 한 번에 계산하는 compute-bound 작업, 추론(생성)은 한 토큰씩 가중치와 KV 캐시를 다시 읽는 memory-bound 작업. 같은 트랜스포머가 실행 단계에 따라 정반대 하드웨어 병목을 만든다.

## 무엇인가
- **학습 = teacher forcing.**
  - **입력** — 정답 시퀀스 전체를 한 번에 입력(인과 마스크는 유지), **모든 위치의 "다음 토큰 예측"을 forward 1회로 병렬 계산**.
  - **갱신** — 손실을 구해 backward로 gradient를 흘리고 옵티마이저가 가중치 갱신 → 시퀀스 길이만큼의 예측이 큰 행렬곱 몇 번으로 끝난다.
- **추론 = 자기회귀 생성, 두 국면.**
  - **① prefill** — 프롬프트 전 토큰을 병렬로 한 번 통과시키며 KV 캐시를 채운다. 계산 형태는 학습의 forward와 같다.
  - **② decode** — 직전 출력이 다음 입력이 되므로 **한 토큰씩 순차로**만 진행. 토큰 하나마다 모델 스택 전체(가중치 전부)·누적 KV 캐시를 다시 읽는다.
- **gradient 유무가 메모리 구성을 가른다.**
  - **학습** — backward를 위해 중간 활성값 보관(또는 checkpointing으로 재계산) + gradient + 옵티마이저 상태 → 혼합정밀 Adam 기준 파라미터당 약 16바이트(ZeRO 논문의 계산).
  - **추론** — 가중치 + KV 캐시만 있으면 된다.
- **배치 특성도 다르다.** 학습은 고정 길이 대배치를 계획대로 돌리지만, 서빙은 도착 시각·길이가 제각각인 요청들을 스텝 단위로 갈아끼운다(continuous batching, Orca 2022) — 스케줄링이 시스템 문제가 되는 지점.

<figure>
<svg viewBox="0 0 800 284" role="img" aria-label="학습 1스텝 병렬 계산과 추론 5스텝 순차 생성의 대비">
<defs><marker id="al1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="16" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">학습 (teacher forcing) — 1 스텝</text>
<rect x="16" y="32" width="560" height="64" rx="8" fill="none" stroke="var(--line-2)" stroke-dasharray="4 3"/>
<rect x="32" y="42" width="92" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="78" y="59" text-anchor="middle" font-size="10" fill="var(--sub)">위치1 예측</text>
<rect x="138" y="42" width="92" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="184" y="59" text-anchor="middle" font-size="10" fill="var(--sub)">위치2 예측</text>
<rect x="244" y="42" width="92" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="290" y="59" text-anchor="middle" font-size="10" fill="var(--sub)">위치3 예측</text>
<rect x="350" y="42" width="92" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="396" y="59" text-anchor="middle" font-size="10" fill="var(--sub)">위치4 예측</text>
<rect x="456" y="42" width="92" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="502" y="59" text-anchor="middle" font-size="10" fill="var(--sub)">위치5 예측</text>
<text x="296" y="86" text-anchor="middle" font-size="10" fill="var(--sub)">정답 시퀀스 전체 입력 — 전 위치를 forward 1회로 동시 계산</text>
<text x="600" y="48" font-size="10" fill="var(--sub)">전 위치 병렬 = 큰 GEMM</text>
<text x="600" y="64" font-size="10" fill="var(--sub)">+ backward·가중치 갱신</text>
<text x="600" y="80" font-size="10" fill="var(--sub)">→ compute-bound</text>
<text x="16" y="122" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">추론 decode (자기회귀) — 토큰당 1 스텝</text>
<rect x="16" y="132" width="120" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="76" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스텝 1</text>
<text x="76" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">토큰1 생성</text>
<line x1="136" y1="154" x2="164" y2="154" stroke="var(--sub)" marker-end="url(#al1)"/>
<rect x="168" y="132" width="120" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="228" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스텝 2</text>
<text x="228" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">토큰2 생성</text>
<line x1="288" y1="154" x2="316" y2="154" stroke="var(--sub)" marker-end="url(#al1)"/>
<rect x="320" y="132" width="120" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="380" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스텝 3</text>
<text x="380" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">토큰3 생성</text>
<line x1="440" y1="154" x2="468" y2="154" stroke="var(--sub)" marker-end="url(#al1)"/>
<rect x="472" y="132" width="120" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="532" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스텝 4</text>
<text x="532" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">토큰4 생성</text>
<line x1="592" y1="154" x2="620" y2="154" stroke="var(--sub)" marker-end="url(#al1)"/>
<rect x="624" y="132" width="120" height="44" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="684" y="150" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스텝 5</text>
<text x="684" y="166" text-anchor="middle" font-size="10" fill="var(--sub)">토큰5 생성</text>
<line x1="76" y1="176" x2="76" y2="200" stroke="var(--sub)" stroke-dasharray="3 3"/>
<line x1="228" y1="176" x2="228" y2="200" stroke="var(--sub)" stroke-dasharray="3 3"/>
<line x1="380" y1="176" x2="380" y2="200" stroke="var(--sub)" stroke-dasharray="3 3"/>
<line x1="532" y1="176" x2="532" y2="200" stroke="var(--sub)" stroke-dasharray="3 3"/>
<line x1="684" y1="176" x2="684" y2="200" stroke="var(--sub)" stroke-dasharray="3 3"/>
<rect x="16" y="202" width="728" height="32" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="380" y="223" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">가중치 전체 + KV 캐시 (HBM) — 매 스텝 다시 읽는다</text>
<rect x="16" y="246" width="768" height="30" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="265" text-anchor="middle" font-size="11" fill="var(--fg)">같은 5토큰 — 학습은 행렬곱 1번에 처리, 생성은 가중치를 5번 재로드: 연산강도 격차의 근원</text>
</svg>
<figcaption class="figcap">그림 — 학습은 전 위치를 1스텝에 병렬 계산, decode는 5토큰에 5스텝 — 스텝마다 HBM의 가중치·KV 캐시 전체를 재로드</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **학습 = compute-bound.** 대배치 × 전 토큰 병렬이라 읽어온 가중치 1개를 수많은 토큰에 재사용 → 연산강도가 높고 GPU 행렬 유닛을 풀가동한다(BF16 혼합정밀이 표준, MFU가 성적표). 병목은 FLOPS와 수천 GPU 간 통신.
- **추론 decode = memory-bound.**
  - **낮은 연산강도** — 배치가 작으면 읽어온 가중치 1개당 연산이 곱셈-누적 1번 수준 → **토큰 생성 속도의 상한 = HBM 대역폭**. GPU 연산기 대부분이 놀면서 메모리만 바쁜 상태.
  - **두 병목 공존** — prefill만은 학습처럼 병렬이라 compute-bound → 한 서빙 안에 두 병목이 공존.
- **업계 무게중심이 추론으로 이동한 하드웨어적 이유.** 모델은 한 번 학습해 수억 명에게 서빙되므로 총비용의 축이 추론으로 넘어왔고, 그 추론이 대역폭 바운드 → 추론 우선 칩(TPU Ironwood·FuriosaAI RNGD)·decode 표적 PIM·prefill/decode 머신 분리가 전부 이 한 문장에서 나온다. 상위 문서 `../HBM.md`·`../AI_가속기.md`의 문제의식과 같은 축.
- **학습 시스템과 서빙 시스템이 다른 계보인 이유.**
  - **학습의 문제** — "가중치·gradient·옵티마이저 상태를 수천 GPU에 나누고 통신을 숨기기" → ZeRO(상태 샤딩)·Megatron-LM(텐서·파이프라인 병렬).
  - **서빙의 문제** — "지연·처리량·KV 캐시 메모리 관리" → vLLM·DistServe.
  - **귀결** — 최적화 대상 자체가 달라 소프트웨어 스택이 갈라졌다.

## 핵심 구조
한 모델의 세 실행 국면 대비:

| | 학습 | 추론 prefill | 추론 decode |
|---|---|---|---|
| 계산 단위 | 배치 × 전 토큰 병렬 (teacher forcing) | 프롬프트 전 토큰 병렬 | 토큰 1개씩 순차 |
| 방향 | forward + backward | forward만 | forward만 |
| 메모리 내용물 | 가중치 + gradient + 옵티마이저 상태 + 활성값 | 가중치 + KV 캐시 쓰기 | 가중치 + KV 캐시(누적 읽기) |
| 병목 | 연산(FLOPS) · GPU 간 통신 | 연산(FLOPS) | HBM 대역폭 · 용량 |
| 정밀도 관행 | BF16 혼합정밀 (FP8 학습 확산 중) | FP8·INT8 | 4–8비트 양자화까지 |
| 대표 지표 | MFU · 스텝 시간 | TTFT (첫 토큰까지) | TPOT (토큰당 시간) |
| 시스템 계보 | ZeRO · Megatron-LM | chunked prefill (Sarathi류) | continuous batching · PagedAttention |

<figure>
<svg viewBox="0 0 800 284" role="img" aria-label="룰라인 개념도 — decode는 대역폭 경사면, 학습과 prefill은 연산 지붕">
<defs><marker id="al2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<line x1="70" y1="220" x2="758" y2="220" stroke="var(--sub)" marker-end="url(#al2)"/>
<line x1="70" y1="220" x2="70" y2="44" stroke="var(--sub)" marker-end="url(#al2)"/>
<text x="560" y="242" text-anchor="middle" font-size="10" fill="var(--sub)">연산강도 (연산량 / 읽어온 바이트) →</text>
<text transform="rotate(-90 34 150)" x="34" y="150" text-anchor="middle" font-size="10" fill="var(--sub)">달성 성능 →</text>
<line x1="70" y1="220" x2="330" y2="80" stroke="var(--sub)" stroke-width="1.5"/>
<line x1="330" y1="80" x2="720" y2="80" stroke="var(--sub)" stroke-width="1.5"/>
<text transform="rotate(-28 205 138)" x="205" y="138" text-anchor="middle" font-size="10" fill="var(--sub)">경사면 — 대역폭 상한</text>
<text x="525" y="68" text-anchor="middle" font-size="10" fill="var(--sub)">지붕 — 연산 성능 상한 (peak FLOPS)</text>
<rect x="76" y="36" width="190" height="44" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="171" y="54" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">decode (토큰 생성)</text>
<text x="171" y="70" text-anchor="middle" font-size="10" fill="var(--sub)">대역폭이 성능을 정한다</text>
<line x1="171" y1="84" x2="198" y2="146" stroke="var(--sub)" stroke-dasharray="3 3" marker-end="url(#al2)"/>
<rect x="470" y="112" width="220" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="580" y="132" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">학습 · prefill</text>
<text x="580" y="148" text-anchor="middle" font-size="10" fill="var(--sub)">compute-bound — 지붕 아래</text>
<line x1="580" y1="110" x2="580" y2="88" stroke="var(--sub)" stroke-dasharray="3 3" marker-end="url(#al2)"/>
<line x1="240" y1="190" x2="430" y2="190" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#al2)"/>
<text x="335" y="180" text-anchor="middle" font-size="10" fill="var(--sub)">배치·투기 디코딩 → 연산강도 증가</text>
<rect x="16" y="250" width="768" height="26" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="267" text-anchor="middle" font-size="11" fill="var(--fg)">decode는 경사면(대역폭 상한) · 학습과 prefill은 지붕(연산 상한) — 무게중심이 추론으로 오며 경사면이 주전선이 됐다</text>
</svg>
<figcaption class="figcap">그림 — 룰라인 개념 배치: 같은 칩에서도 워크로드의 연산강도에 따라 성능 상한이 대역폭(경사면) 또는 연산(지붕)으로 갈린다</figcaption>
</figure>

## 현재 전선 (2026)
- **추론 전용 하드웨어 세대의 개막.** TPU Ironwood(7세대, 추론 우선 설계)·FuriosaAI RNGD(저전력 추론 전용, 2026-01 양산) — "학습 칩으로 추론도"에서 추론 독립 설계로(근거는 `../AI_가속기.md` 현재 전선).
- **prefill/decode 분리의 표준화.** 두 국면의 병목이 달라 아예 다른 머신 풀에 배치(Splitwise·DistServe)하고, KV 캐시 전달을 중심으로 클러스터를 운영(Mooncake)하는 구도가 서빙의 기본형이 되는 중.
- **저정밀의 양면 전진.** 학습은 BF16에서 FP8로(DeepSeek-V3가 FP8 학습을 대규모 실증), 추론은 W4A8KV4급 양자화 서빙(QServe 계열)까지 — 같은 "바이트 줄이기"지만 학습은 gradient 안정성, 추론은 대역폭이 동기.
- **추론이 학습 안으로 되돌아옴.** 추론 시간 연산 스케일링(o1·DeepSeek-R1류 reasoning 모델)과 강화학습·합성 데이터 파이프라인은 학습 루프 안에서 대량 생성(=추론)을 돌린다 — 학습/추론 인프라 경계가 흐려지는 새 국면.
- **decode 대역폭 병목 = PIM의 표적.** "매 토큰 가중치·KV 재로드"가 정확히 메모리 안 연산이 노리는 워크로드 — PIM 상용 재도전의 논거(레이더 동향 참조).

## 계보·논문 연결
- 관계 지도: `../../../_Papers/maps/03_NPU.md` — **계보 4 학습 시스템 축**(PipeDream → ZeRO → Megatron-LM → Llama3 인프라 보고서)이 학습 쪽, **계보 2 "LLM 추론 서빙"**(FlashAttention 커널 축 + vLLM → Splitwise·DistServe → Mooncake 시스템 축)이 추론 쪽 — 이 문서의 "다른 병목 → 다른 계보" 논지의 실제 지도다.
- 연구 레이더 `../../../연구지형_2024-2026_Claude.md`: 검증 트렌드 **"LLM 추론 가속 = 최대 화두"**와 **"PIM = 전용 세션이 편성되는 주류"**가 이 문서의 좌표 — 업계 "학습→추론 이동"의 학계 단면.
- 짝 문서: 같은 폴더 `AI_트랜스포머.md`(KV 캐시·어텐션 구조의 정의), 상위 폴더 `../AI_가속기.md`(prefill/decode 이질성이 칩 설계로 내려온 경로)·`../HBM.md`(대역폭 공급 측).
- 도메인 큐 `../../../_Papers/domains/03_NPU.md`: ZeRO·Megatron-LM·Pope(추론 스케일링 분석)·vLLM·SGLang 원논문 수집됨.

## 1차 자료
### 로컬 수집본
경로는 이 문서(`Notes/Wiki/AI/`) 기준 상대경로.
- `../../../_Papers/pdfs/2019_Rajbhandari_ZeRO.pdf` — 옵티마이저 상태 샤딩. "파라미터당 약 16바이트" 계산과 학습 메모리 구성의 원전.
- `../../../_Papers/pdfs/2021_Narayanan_Efficient_Large-Scale_Language.pdf` — 텐서·파이프라인 병렬 결합 학습. 학습 계보의 골격.
- `../../../_Papers/pdfs/2022_Pope_Efficiently_Scaling_Transformer.pdf` — 트랜스포머 추론 효율 분석(구글). prefill/decode 병목 구분의 표준 참고문헌.
- `../../../_Papers/pdfs/2023_Kwon_Efficient_Memory_Management.pdf` — PagedAttention 서빙. 서빙 계보의 출발점.

### 웹 1차 자료
- ZeRO: https://arxiv.org/abs/1910.02054
- Megatron-LM: https://arxiv.org/abs/1909.08053
- Efficiently Scaling Transformer Inference (Pope et al.): https://arxiv.org/abs/2211.05102
- Roofline 모델 원논문 (Williams et al., CACM 2009): https://doi.org/10.1145/1498765.1498785
