---
id: 11-06_Datacenter_Offload
title: 데이터센터 — 연산 오프로드
type: concept
domain: [systems]
status: draft
related: ["11-05_Datacenter_Architecture", "03-01_Performance_Amdahls_Law"]
source: ["06_Datacenter.md 계보2", "Study/CS/Computer_Architecture/_Papers/maps/06_Datacenter.md", "https://docs.nvidia.com/networking/display/BlueField2DPUENUG/Supported%2BInterfaces", "Study/CS/Computer_Architecture/_Papers/pdfs/2014_Putnam_Reconfigurable_Fabric_Accelerating.pdf"]
---

# 데이터센터 — 연산 오프로드

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## CPU에서 무엇을 옮기는가

오프로드는 네트워크·저장·보안·데이터 처리의 일부를 NIC·DPU·FPGA·storage controller 등으로 옮기는 선택이다. CPU 사용률이 줄어드는 것과 서비스 전체 시간·에너지가 줄어드는 것은 다르다. 옮길 연산과 자료 이동·제어 비용을 함께 계산해야 한다. [Datacenter 계보 2](/arch/papers/06_Datacenter), [[11-05_Datacenter_Architecture]].

## SmartNIC·DPU의 구성

SmartNIC는 packet 처리·통신 기능을 확장한 NIC를 가리키는 넓은 이름이고, DPU는 네트워크와 programmable core·전용 엔진을 결합해 인프라 처리를 맡기는 방향의 제품군이다. 용어만으로 모든 기능을 보장할 수 없다. BlueField-2 사례는 Arm core·ConnectX NIC·PCIe switch를 결합한다. [공식 구조 설명](https://docs.nvidia.com/networking/display/BlueField2DPUENUG/Supported%2BInterfaces).

<figure>
<svg viewBox="0 0 700 150" role="img" aria-label="CPU가 네트워크 처리까지 전부 하는 경로와 SmartNIC/DPU가 일부를 맡아 CPU 사용률을 줄이는 경로의 비교">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">오프로드 없음 — CPU가 전부</text>
<rect x="20" y="28" width="300" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="170" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">CPU: 응용 + checksum·암호화·가상switch 전부</text>
<text x="20" y="98" font-size="11" font-weight="700" fill="var(--fg)">오프로드 — DPU가 일부를 맡음</text>
<rect x="20" y="108" width="180" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="110" y="129" text-anchor="middle" font-size="9.5" fill="var(--fg)">CPU: 응용만</text>
<rect x="210" y="108" width="180" height="34" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="300" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">DPU: checksum·암호화·가상switch</text>
<text x="500" y="129" font-size="8.5" fill="var(--sub)">단, 자료 이동·제어 비용은 남음</text>
</svg>
<figcaption class="figcap">그림 — 오프로드는 CPU의 일(위)을 DPU/SmartNIC로 옮긴다(아래). CPU 사용률은 줄지만 호출·전송 비용까지 사라지는 건 아니다</figcaption>
</figure>

checksum·segmentation·RDMA·가상 switch·암호화·storage protocol 등이 후보지만 지원 범위·fast path·예외 slow path는 다르다. packet마다 제어 core를 거치는 것과 line-rate 전용 엔진을 사용하는 것도 구분한다. host와 분리된 관리·보안 경계를 만들 수 있으나 firmware·control plane 신뢰가 추가된다.

## 저장·메모리·FPGA 오프로드

압축·암호화·filtering을 데이터 근처에서 수행하면 host bus로 옮길 byte를 줄일 수 있다. 압축은 compute 비용과 압축률, filtering은 선택도에 따라 손익이 바뀐다. 결과가 원본만큼 크거나 원격 접근이 자주 필요하면 이동 비용이 남는다.

[Catapult](/arch/papers/doc/Reading_List_By_Domain#paper-b4ef5bf11f81d95c)는 server에 붙은 FPGA들을 fabric으로 연결해 서비스 일부를 가속한 원전이다. in-storage computing은 storage 안에서, memory-side execution은 memory 부근에서 수행한다. 모두 같은 오프로드 개념이지만 상태·프로그래밍·일관성 계약은 다르다.

## 손익 계산

단순 비교에서는 $T_{offload}=T_{submit}+T_{move}+T_{queue}+T_{device}+T_{complete}$를 host 경로와 비교한다. 겹쳐 실행되는 항목은 합이 아니라 실제 critical path로 계산한다. host CPU를 해방해 다른 요청을 처리하는 효과까지 보려면 전체 처리량·SLO를 측정한다.

오프로드한 비율이 작으면 [[03-01_Performance_Amdahls_Law]]의 상한에 걸린다. batch를 키우면 고정 호출비를 줄이지만 tail latency가 늘 수 있다. 장애 시 host fallback·중복 처리·순서·state ownership을 정하지 않으면 기능 정확성도 흔들린다.

## TODO(검증 필요)

- 하나의 서비스에서 host·device 경로의 byte·CPU cycles·queue·p99 latency를 같은 부하로 비교한다.
- 목표 DPU의 지원 offload와 예외 경로·메모리 일관성·장애 복구 조건을 문서로 확인한다.
