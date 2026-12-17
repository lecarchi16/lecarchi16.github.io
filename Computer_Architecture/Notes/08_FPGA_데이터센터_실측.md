---
id: 08_FPGA_데이터센터_실측
title: FPGA — 데이터센터·네트워크·HBM 실측
type: concept
domain: [systems]
status: draft
related: ["10_FPGA_재구성컴퓨팅", "04_HBM", "기초_Roofline_모델"]
source: ["08_FPGA.md 계보3", "Study/CS/Computer_Architecture/_Papers/maps/08_FPGA.md", "https://arxiv.org/abs/2609.26551", "Study/CS/Computer_Architecture/_Papers/pdfs/2014_Putnam_Reconfigurable_Fabric_Accelerating.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2024_Lim_Beehive.pdf", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Galimberti_Toki.pdf"]
---

# FPGA — 데이터센터·네트워크·HBM 실측

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 배치 방식은 결합할 수 있다

server-attached FPGA는 PCIe 등으로 host에 연결해 호출·DMA를 주고받는다. network-attached FPGA는 network에서 요청을 받아 host 왕복을 줄일 수 있다. 한 FPGA가 두 경로를 동시에 가질 수 있으므로 상호 배타적인 제품 분류는 아니다. [FPGA 계보 3](/arch/papers/08_FPGA), [[10_FPGA_재구성컴퓨팅]].

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="server-attached FPGA(PCIe로 호스트에 종속)와 network-attached FPGA(네트워크에서 직접 요청을 받음)의 경로 비교, 둘을 겸한 Catapult 방식">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">server-attached</text>
<rect x="20" y="28" width="100" height="40" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="70" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">Host CPU</text>
<path d="M120 48 H170" stroke="var(--sub)" stroke-width="1.4"/>
<text x="145" y="42" text-anchor="middle" font-size="8" fill="var(--sub)">PCIe</text>
<rect x="170" y="28" width="100" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="220" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">FPGA</text>
<text x="400" y="18" font-size="11" font-weight="700" fill="var(--fg)">network-attached</text>
<rect x="400" y="28" width="100" height="40" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="450" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">Network</text>
<path d="M500 48 H550" stroke="var(--sub)" stroke-width="1.4"/>
<rect x="550" y="28" width="100" height="40" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="600" y="52" text-anchor="middle" font-size="9.5" fill="var(--fg)">FPGA</text>
<text x="450" y="80" text-anchor="middle" font-size="8.5" fill="var(--sub)">host 왕복 없이 요청 직접 수신</text>
<rect x="150" y="110" width="400" height="50" fill="var(--cmp)" fill-opacity="0.2" stroke="var(--cmp)" stroke-dasharray="4 3"/>
<text x="350" y="130" text-anchor="middle" font-size="9.5" fill="var(--fg)">Catapult — 서버별 PCIe + FPGA간 전용 fabric</text>
<text x="350" y="148" text-anchor="middle" font-size="8.5" fill="var(--sub)">한 FPGA가 두 경로를 동시에 가질 수 있음 — 상호배타 아님</text>
</svg>
<figcaption class="figcap">그림 — server-attached(PCIe로 host 종속)와 network-attached(네트워크 직접 수신)는 별개 배치지만, Catapult처럼 한 FPGA가 둘 다 가질 수 있다</figcaption>
</figure>

[Catapult](/arch/papers/doc/Reading_List_By_Domain#paper-b4ef5bf11f81d95c)는 서버별 FPGA의 PCIe 연결과 FPGA 사이 전용 fabric을 함께 사용한 서비스 배치 사례다. 가속 kernel 외에 host ABI·shell·role 교체·모니터링·장애 복구가 필요하다. [Beehive](/arch/papers/doc/Reading_List_By_Domain#paper-2c58c2b18ccd1e8d)는 직접 연결 가속기의 network stack 조합과 진행 보장을 보는 연결점이다.

## FPGA+HBM도 메모리 한계를 갖는다

HBM의 총 pin bandwidth와 사용자 회로가 실제로 얻는 대역폭은 다르다. pseudo-channel/bank 배치·burst 길이·주소 패턴·outstanding 요청·controller arbitration·AXI 경로·clock·routing이 영향을 준다. 많은 PE를 만들어도 같은 channel에 몰리면 처리율이 오르지 않는다. [[04_HBM]]과 [[기초_Roofline_모델]]을 함께 적용한다.

[Toki](/arch/papers/doc/Reading_List_By_Domain#paper-47b88e448bf01b3a)는 RISC-V soft core 실행과 host PCIe DMA traffic을 함께 넣어 HBM을 관찰한다. 단순 synthetic generator만으로는 드러나지 않는 local/host 간섭을 분석하는 사례다. [원전 초록](https://arxiv.org/abs/2609.26551). 이 노트는 vault에서 새 FPGA 실험을 수행한 보고서는 아니다.

## 실측의 경계를 정하기

1. kernel-only: 입력이 이미 device에 있는 상태의 처리율을 잰다.
2. DMA 포함: 입력·출력 byte와 전송시간을 포함한다.
3. service 전체: host 준비·network·queue·가속·복구까지 측정한다.

세 결과를 같은 “가속 배율”로 섞지 않는다. FPGA clock·배치/배선 후 timing·LUT/FF/BRAM/URAM/DSP 사용량·HBM mapping·host interface를 기록한다. board power와 kernel의 증가 전력도 다르다.

double buffering으로 DMA와 compute를 겹칠 수 있지만 공유 HBM·PCIe 경로를 경쟁하면 overlap이 완전하지 않다. 평균 bandwidth뿐 아니라 요청 latency 분포·backpressure·channel별 편차를 보아야 한다.

## TODO(검증 필요)

- 실제 board와 bitstream을 확보한 뒤 순차/무작위·단독/동시 DMA의 channel별 대역폭을 측정한다.
- Catapult·Toki의 수치를 추가할 때 board·구성·측정 경계·원문 표를 함께 대조한다.
