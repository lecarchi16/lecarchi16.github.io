---
id: 02_GPU_스토리지_연동
title: GPU × 저장장치 연동
type: concept
domain: [processor]
status: draft
related: ["02_GPU_아키텍처", "04_NAND_Flash", "04_SSD_배치_파일시스템", "10_AI_LLM_서빙"]
source: ["02_GPU.md 계보5", "https://docs.nvidia.com/gpudirect-storage/overview-guide/index.html", "Study/CS/Computer_Architecture/_Papers/maps/02_GPU.md", "https://arxiv.org/abs/2203.04910", "Study/CS/Computer_Architecture/_Papers/pdfs/2022_Qureshi_GPU-Initiated_On-Demand_High-Throughput.pdf"]
---

# GPU × 저장장치 연동

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 데이터 경로와 제어 경로

전통적 경로는 storage→host memory→GPU memory이며 host buffer와 추가 복사가 병목이 될 수 있다. GPUDirect Storage(GDS)는 지원 경로에서 DMA로 storage와 GPU memory 사이를 전송해 host bounce buffer를 줄인다. CPU가 요청·파일시스템·권한 관리를 전혀 수행하지 않는다는 뜻은 아니다. [GDS 공식 안내](https://docs.nvidia.com/gpudirect-storage/overview-guide/index.html), [GPU 계보 5](/arch/papers/02_GPU).

<figure>
<svg viewBox="0 0 700 180" role="img" aria-label="전통 경로(storage에서 host 버퍼를 거쳐 GPU로)와 GDS 직접 경로(storage에서 GPU로 DMA 직접)의 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">전통 경로 — host buffer 경유</text>
<rect x="20" y="28" width="140" height="40" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="90" y="52" text-anchor="middle" font-size="10" fill="var(--fg)">Storage</text>
<path d="M160 48 H220" stroke="var(--sub)" stroke-width="1.4"/>
<rect x="220" y="28" width="140" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="290" y="52" text-anchor="middle" font-size="10" fill="var(--fg)">Host 버퍼</text>
<path d="M360 48 H420" stroke="var(--sub)" stroke-width="1.4"/>
<rect x="420" y="28" width="140" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="490" y="52" text-anchor="middle" font-size="10" fill="var(--fg)">GPU 메모리</text>
<text x="290" y="85" text-anchor="middle" font-size="8.5" fill="var(--sub)">복사 2번 — host bounce buffer가 병목</text>
<text x="20" y="118" font-size="11" font-weight="700" fill="var(--fg)">GDS 직접 경로 — DMA로 한 번에</text>
<rect x="20" y="128" width="140" height="40" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="90" y="152" text-anchor="middle" font-size="10" fill="var(--fg)">Storage</text>
<path d="M160 148 C 280 110 380 110 420 148" stroke="var(--accent)" stroke-width="1.6" fill="none"/>
<text x="290" y="112" text-anchor="middle" font-size="8.5" fill="var(--accent)">DMA 직접 전송</text>
<rect x="420" y="128" width="140" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="490" y="152" text-anchor="middle" font-size="10" fill="var(--fg)">GPU 메모리</text>
<text x="620" y="152" font-size="8.5" fill="var(--sub)">제어: 응용·FS·드라이버</text>
</svg>
<figcaption class="figcap">그림 — 전통 경로는 host 버퍼를 거쳐 복사가 두 번 일어나지만(위), GDS는 DMA로 storage와 GPU 메모리를 직접 연결한다(아래). 제어(요청·권한 확인)는 여전히 CPU/드라이버가 담당한다</figcaption>
</figure>

지원되지 않는 메모리·파일시스템·배치 조건에서는 호환 경로의 buffer를 사용할 수 있다. API를 호출했다는 사실과 실제 직접 경로 사용은 구분해야 한다. PCIe topology·peer-to-peer 경로·정렬·전송 크기·동시 요청 수도 성능을 좌우한다.

## GDS와 BaM의 차이

[BaM](/arch/papers/doc/Reading_List_By_Domain#paper-c06c430997055ad0)은 GPU thread가 데이터 의존적으로 storage 요청을 시작하도록 제어 경로를 옮기는 연구다. GPU-side software cache는 요청을 합치고, 동시 queue로 I/O 병렬성을 만든다. 큰 streaming I/O를 미리 요청하는 GDS의 전형적 사용과 세밀한 on-demand 접근을 구분한다. [BaM 원전](https://arxiv.org/abs/2203.04910).

Little의 법칙으로 대역폭 $B$, 평균 I/O 지연 $L$, 요청 크기 $S$이면 포화에 필요한 동시 요청 수의 단순 추정은 $N\approx BL/S$다. 계산용으로 8 GB/s·100 μs·4 KiB이면 약 195개다. 실제 필요량은 queue·SSD·PCIe·software 한계에 따라 달라진다.

## HBM을 넘는 데이터와 오프로드

LLM의 checkpoint·weight·KV cache를 SSD에 두면 용량을 늘릴 수 있지만 HBM 접근과 같은 비용이 되지는 않는다. 재사용 거리·전송 단위·prefetch·compute/I/O overlap·꼬리지연이 중요하다. checkpoint 저장은 write durability·복구까지, KV 오프로드는 요청별 deadline까지 함께 봐야 한다.

[[04_NAND_Flash]]의 매체 읽기/쓰기·GC 특성은 I/O 지연에, [[04_SSD_배치_파일시스템]]의 배치·쓰기 증폭은 지속 처리율과 수명에 영향을 준다. [[10_AI_LLM_서빙]]과 연결할 때는 응용의 cache 정책과 DMA 경로를 별개로 적는다.

## TODO(검증 필요)

- 실제 구성에서 direct/compatibility 경로와 CPU 사용률·실효 대역폭을 확인한다.
- KV/weight 오프로드는 요청 크기·batch·재사용·SLO를 고정해 이득이 나는 범위를 측정한다.
