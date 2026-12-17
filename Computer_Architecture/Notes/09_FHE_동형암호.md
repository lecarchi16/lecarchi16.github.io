---
id: 09_FHE_동형암호
title: FHE — 완전동형암호
type: concept
domain: [security]
status: draft
related: ["09_하드웨어_보안", "16_DSA_암호SAT비전전용기", "기초_Roofline_모델"]
source: ["07_Security.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/07_Security.md", "https://arxiv.org/abs/2109.05371", "https://arxiv.org/abs/2112.15479"]
---

# FHE — 완전동형암호

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 암호문에 대한 계산

동형암호는 복호화하지 않고 암호문에 연산해, 복호화 결과가 평문에 대한 대응 연산과 같게 한다. FHE는 필요한 깊이의 계산을 지원하는 방향이며, leveled HE는 정해진 깊이에 맞춰 매개변수를 고르는 방식이다. 계산량·암호문 크기·보안 수준·정밀도가 함께 얽힌다. [Security 계보 3](/arch/papers/07_Security).

BFV/BGV 계열은 주로 모듈러 정수 연산, CKKS는 근사 수치 연산을 다룬다. TFHE류의 bootstrapping·게이트/lookup 지향 방식도 있어 “FHE 가속기”를 하나의 연산 구성으로 묶으면 안 된다. 지원 scheme·매개변수·정확도 조건을 적어야 한다.

## TEE와 신뢰의 위치

[[09_하드웨어_보안]]의 TEE는 하드웨어로 보호된 영역에서 평문을 계산하며, 하드웨어·펌웨어·attestation 등의 신뢰 가정을 둔다. FHE 서버는 원칙적으로 비밀 복호화 키 없이 암호문을 계산한다. 보안은 암호학적 가정·매개변수·구현에 의존한다.

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="TEE는 하드웨어 보호 영역에서 평문을 계산하고, FHE는 서버가 평문을 전혀 보지 않고 암호문 자체에 연산하는 서로 다른 신뢰 모델">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">TEE — 평문을 보호된 하드웨어 안에서 계산</text>
<rect x="20" y="28" width="300" height="80" rx="8" fill="none" stroke="var(--line-2)" stroke-dasharray="4 4"/>
<text x="35" y="44" font-size="9" fill="var(--sub)">보호된 실행 영역(attestation으로 검증)</text>
<rect x="40" y="54" width="260" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="170" y="78" text-anchor="middle" font-size="9.5" fill="var(--fg)">평문 데이터 + 평문 연산</text>
<text x="400" y="18" font-size="11" font-weight="700" fill="var(--fg)">FHE — 서버가 암호문 자체에 연산</text>
<rect x="400" y="28" width="280" height="80" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="415" y="44" font-size="9" fill="var(--sub)">일반 서버(신뢰 가정 불필요)</text>
<rect x="420" y="54" width="240" height="40" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="540" y="78" text-anchor="middle" font-size="9.5" fill="var(--fg)">암호문 + 암호문 연산(복호화 키 없음)</text>
<text x="20" y="140" font-size="9" fill="var(--sub)">TEE의 신뢰 대상: 하드웨어·펌웨어·attestation 절차</text>
<text x="400" y="140" font-size="9" fill="var(--sub)">FHE의 신뢰 대상: 암호학적 가정·매개변수·구현</text>
</svg>
<figcaption class="figcap">그림 — TEE는 "하드웨어를 믿고 평문을 보호 영역에 넣는다", FHE는 "서버를 안 믿어도 되게 평문을 암호문으로 바꿔 보낸다" — 신뢰를 두는 위치 자체가 다르다</figcaption>
</figure>

FHE가 모든 side channel·metadata 노출을 없애는 것은 아니다. 회로/접근 형태·입출력 크기 등은 숨기지 않을 수 있고, 클라이언트의 키 관리·복호화도 중요하다. 기본 FHE만으로 악성 서버의 결과 정확성이나 서비스 가용성을 보장하지도 않는다.

## 왜 큰 하드웨어가 필요한가

많은 lattice 기반 scheme에서 암호문은 큰 polynomial과 여러 residue로 표현된다. RNS 모듈러 연산·NTT/INTT·rotation·key switching이 핵심 비용을 만든다. ciphertext multiplication 뒤의 noise/scale 관리와 큰 evaluation key 이동도 중요하다. bootstrapping은 더 깊은 계산을 가능하게 하는 비싼 재생 절차이며 noise를 단순히 0으로 만드는 연산은 아니다.

[F1](https://arxiv.org/abs/2109.05371)은 programmable FHE primitive 가속, [BTS](https://arxiv.org/abs/2112.15479)는 bootstrapping을 지원하는 대규모 데이터플로의 사례다. 전용 modular arithmetic 유닛만 늘려도 key·ciphertext 공급이 부족하면 처리율이 오르지 않는다. 가속 배율은 같은 보안·정확도·지원 연산·baseline에서 비교해야 하므로 고정된 “수천 배 overhead”를 일반 법칙으로 두지 않는다.

## 다른 전용기와의 접점

[[16_DSA_암호SAT비전전용기]]의 HEAX는 다층 병렬성·key switching 흐름을 통해 전용기를 구체화한다. [[기초_Roofline_모델]]을 적용할 때도 일반 FLOP 대신 modular operation과 실제 byte를 정의하고, NTT·key switching·bootstrapping을 구간별로 나눠 본다.

## TODO(검증 필요)

- 한 scheme의 보안 수준·ring degree·modulus chain을 고정해 multiplication→key switching→rescale/bootstrapping을 추적한다.
- F1/BTS의 성능·면적·전력은 모델 평가인지 제작 칩 실측인지 원문에서 구분한 뒤 수치를 추가한다.
