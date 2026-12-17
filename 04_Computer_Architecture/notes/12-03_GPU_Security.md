---
id: 12-03_GPU_Security
title: GPU 보안
type: concept
domain: [processor]
status: draft
related: ["07-01_GPU_Architecture", "12-01_Hardware_Security", "07-03_GPU_Multitenancy", "12-04_FHE"]
source: ["02_GPU.md 계보6", "Study/CS/Computer_Architecture/_Papers/maps/02_GPU.md", "https://developer.nvidia.com/blog/confidential-computing-on-h100-gpus-for-secure-and-trustworthy-ai/", "Study/CS/Computer_Architecture/_Papers/pdfs/2025_Naylor_CHERI-SIMT.pdf"]
---

# GPU 보안

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 먼저 위협 모델을 나눈다

GPU 보안은 다른 tenant, 악성 kernel, 신뢰하지 않는 host OS/hypervisor, 물리 공격 중 무엇을 막는지에 따라 달라진다. 주소 접근 권한·잔류 데이터·자원 공유·데이터 전송·펌웨어까지 보호 경계를 정해야 한다. [[12-01_Hardware_Security]], [GPU 계보 6](/arch/papers/02_GPU).

<figure>
<svg viewBox="0 0 700 200" role="img" aria-label="다른 tenant·악성 kernel·신뢰 못 할 host·물리 공격 네 위협 모델이 보호해야 할 경계가 서로 다른 지점에 있음을 보여주는 중첩 경계도">
<rect x="20" y="20" width="660" height="160" rx="8" fill="none" stroke="var(--line-2)" stroke-dasharray="4 4"/>
<text x="40" y="38" font-size="10" fill="var(--sub)">물리 공격(칩 자체를 믿을 수 있는가)</text>
<rect x="40" y="48" width="620" height="120" rx="8" fill="none" stroke="var(--mem)" stroke-dasharray="4 4"/>
<text x="60" y="64" font-size="10" fill="var(--mem)">신뢰 못 할 host OS/하이퍼바이저</text>
<rect x="60" y="74" width="580" height="80" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="80" y="90" font-size="10" fill="var(--fg)">GPU 안</text>
<rect x="90" y="98" width="260" height="44" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="220" y="124" text-anchor="middle" font-size="9.5" fill="var(--fg)">tenant A kernel</text>
<rect x="380" y="98" width="260" height="44" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/>
<text x="510" y="124" text-anchor="middle" font-size="9.5" fill="var(--fg)">tenant B kernel (악성 가능)</text>
</svg>
<figcaption class="figcap">그림 — 네 위협(물리·host·tenant 간·악성 kernel)은 서로 다른 경계를 보호한다. "GPU 보안"이라는 말이 어느 경계를 가리키는지 먼저 확인해야 한다</figcaption>
</figure>

멀티테넌시에서는 다른 주소 공간의 데이터 접근을 막는 기능과 cache·대역폭 경쟁으로 정보를 추론하지 못하게 하는 기능이 다르다. [[07-03_GPU_Multitenancy]]의 공간 분할은 간섭을 줄일 수 있으나 모든 side channel이 제거된다는 일반 보장은 아니다. context 전환·메모리 재할당 시 잔류 상태의 초기화도 별도 문제다.

## CPU 추측실행 공격과의 관계

CPU의 Spectre류는 잘못된 경로의 transient 실행이 미세구조 상태를 남기는 구체적 메커니즘을 사용한다. GPU에도 cache·시간·실행 자원·압축 등의 관찰 가능한 공유 상태가 있을 수 있다. 그러나 GPU가 CPU와 동일한 branch predictor·OoO·speculation을 사용한다고 가정해 공격 원인을 복사하면 안 된다.

SIMT의 분기 divergence와 재결합은 그 자체로 CPU의 transient execution과 같지 않다. GPU 추측실행 공격을 인용하려면 대상 세대·실제로 추측되는 연산·공격자의 권한·비밀의 전달 경로를 논문으로 확인해야 한다. 여기서는 보편적으로 확인되지 않은 “모든 GPU의 Spectre 취약성”을 주장하지 않는다.

## Capability와 기밀 컴퓨팅

[CHERI-SIMT](/arch/papers/doc/Reading_List_By_Domain#paper-efbba94ab686c415)는 SIMT GPU에 capability의 bounds·권한·tag 기반 보호를 적용하는 연구다. 이는 공간적 memory safety와 권한 전달의 문제이며, 임의의 use-after-free·side channel·악성 host까지 자동 해결하는 기능은 아니다.

GPU confidential computing은 신뢰 경계 밖의 host 등에서 실행 중 데이터·코드를 보호하는 방향이다. H100 사례에서는 secure boot·attestation·보호된 CPU–GPU 통신·GPU 내부 실행 환경을 결합한다. attestation은 기대한 장치·상태인지 검증한 후 비밀을 제공하기 위한 절차다. 보호 범위 밖인 공격과 지원 configuration은 따로 확인한다. [NVIDIA H100 기술 설명](https://developer.nvidia.com/blog/confidential-computing-on-h100-gpus-for-secure-and-trustworthy-ai/).

## 서로 다른 보장

memory safety, tenant isolation, confidentiality, integrity, availability는 같은 성질이 아니다. TEE를 사용해도 응용 코드의 논리 오류나 모든 side channel이 사라지지 않는다. [[12-04_FHE]]는 서버에서 평문을 처리하는 신뢰 하드웨어 대신 암호문 연산을 사용하지만, 역시 결과 정확성·가용성·metadata 문제를 별도로 다룬다.

## TODO(검증 필요)

- GPU 추측실행 공격은 구체적 원전과 재현 조건을 확보한 뒤 사례를 추가한다.
- confidential computing의 지원 GPU·드라이버·attestation 절차·제외 위협을 목표 버전에 맞춰 확인한다.
