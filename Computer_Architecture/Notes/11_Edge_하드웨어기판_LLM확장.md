---
id: 11_Edge_하드웨어기판_LLM확장
title: 엣지 — 하드웨어 기판·LLM 시대 확장
type: concept
domain: [edge]
status: draft
related: ["03_AI_가속기", "11_Edge_온디바이스추론"]
source: ["11_Edge.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/11_Edge.md", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Yang_How_Far_On-Device.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Shin_INT8_Portable_Cross-Platform.pdf"]
---

# 엣지 — 하드웨어 기판·LLM 시대 확장

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 실행 기반으로서의 엣지 하드웨어

여기서 기판은 PCB 재료보다는 모델이 실행되는 CPU·GPU·DSP·NPU·메모리·runtime 기반을 뜻한다. 모바일 SoC는 같은 package/DRAM을 공유해도 연산 지원·layout·driver·전력 상태가 다르다. TOPS는 특정 정밀도·연산 조건의 peak이므로 응용 속도를 직접 뜻하지 않는다. [Edge 계보 2](/arch/papers/11_Edge).

## LLM이 만드는 메모리 압력

dense 모델의 weight 저장량을 단순화하면 $M_w\approx N_pb/8$ byte다. 계산용으로 70억 parameter를 4비트로 저장하면 원시 weight만 약 3.5 GB이며 scale·metadata·alignment·작업 공간은 추가다. 압축 파일 크기와 실행 중 메모리 사용량도 다르다.

KV cache의 단순 추정은

$$M_{KV}\approx2LBH_{KV}d\,T\,s$$

이다. $L$은 layer 수, $B$는 batch, $H_{KV}$는 KV head 수, $d$는 head dimension, $T$는 저장 token 수, $s$는 원소당 byte다. 실제 paging·padding·cache quantization은 추가 조건이다. GQA/MQA의 KV head 수를 query head 수와 같다고 두지 않는다.

<figure>
<svg viewBox="0 0 700 150" role="img" aria-label="토큰이 늘어날수록 KV cache 메모리가 선형으로 커져 결국 weight 메모리를 넘어설 수 있음을 보여주는 그림">
<text x="20" y="18" font-size="10.5" fill="var(--sub)">context 길이 T가 늘수록 →</text>
<path d="M30 100 H640" stroke="var(--sub)" stroke-width="1.1"/>
<path d="M30 100 V30" stroke="var(--sub)" stroke-width="1.1"/>
<rect x="30" y="80" width="600" height="20" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="330" y="94" text-anchor="middle" font-size="9" fill="var(--fg)">weight 메모리 (고정, 예: 4비트 70억 ≈3.5GB)</text>
<path d="M30 70 L120 65 L220 55 L340 44 L480 35 L630 25" stroke="var(--mem)" stroke-width="2.2" fill="none"/>
<text x="500" y="40" font-size="9" fill="var(--mem)">KV cache (T·batch에 선형 증가)</text>
<line x1="340" y1="44" x2="340" y2="100" stroke="var(--line-2)" stroke-dasharray="3 3"/>
<text x="340" y="115" text-anchor="middle" font-size="8.5" fill="var(--sub)">긴 context에서 KV가 weight를 넘어설 수 있음</text>
</svg>
<figcaption class="figcap">그림 — weight 메모리는 모델이 고정되면 그대로지만, KV cache는 context 길이·batch에 비례해 계속 커진다 — 엣지 기기에서 긴 context를 쓰려면 이 성장이 진짜 제약이 된다</figcaption>
</figure>

## prefill·decode와 연산 지원

prefill은 많은 token을 함께 처리해 matrix 연산을 활용하기 쉽고, 작은 batch의 decode는 매 step weight·KV를 읽는 비용이 커지기 쉽다. 하지만 batch·context·cache 정책에 따라 병목은 달라진다. attention·normalization·position encoding·동적 shape·sampling 지원이 부족하면 graph가 여러 device로 분할될 수 있다.

GGUF는 모델·tensor·metadata를 담는 파일 형식이고 특정 양자화 알고리즘이나 NPU 명령어 집합 하나가 아니다. 4비트 weight를 읽는다고 하드웨어가 곧 4비트 연산만 수행하는 것도 아니다. unpack·dequantization·혼합 누산 비용이 남는다.

## 실제 NPU의 실행 경계

[엣지 NPU VLM 측정 연구](/arch/papers/doc/Reading_List_By_Domain#paper-ca89a70a5cf6f84a)는 operator 지원·graph 분할·자료 이동·열 상태를 종단간으로 보는 사례다. [INT8 이식성 연구](/arch/papers/doc/Reading_List_By_Domain#paper-be253bb8c39df4cc)는 같은 정밀도 이름만으로 같은 정확도·실행 경로를 가정하지 않게 한다.

[[11_Edge_온디바이스추론]]의 경량화에 더해 TTFT·token/s·context별 메모리·품질·지속 온도·에너지를 같이 본다. [[03_AI_가속기]]의 연산 유닛 크기보다 메모리 공급·비지원 연산이 우선 병목일 수 있다.

## TODO(검증 필요)

- 특정 SoC/NPU에서 지원 operator·dynamic shape·실제 CPU fallback과 전송 byte를 확인한다.
- 모델·양자화·context를 고정해 weight+KV+workspace의 실측 메모리와 식의 차이를 비교한다.
