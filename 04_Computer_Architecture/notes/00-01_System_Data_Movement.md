---
id: 00-01_System_Data_Movement
title: 컴퓨터 시스템 전체 데이터 이동
type: hub
domain: [overview]
status: draft
source: ['Hennessy&Patterson COD/CA:AQA — 표준 교과서 지식, 정량 수치는 자릿수 근사']
related: [00_CPU_마이크로아키텍처, 04_HBM, 04_DDR_LPDDR, 05_PCIe, 05_CXL, 12_데이터센터_아키텍처, 02_GPU_아키텍처]
---

# 컴퓨터 시스템 전체 데이터 이동

## 1. 한 문장 정의

데이터는 **CPU의 연산·주소 생성에서 출발해 메모리 계층, 인터커넥트, 가속기·저장장치·네트워크를 지나 다시 결과로 돌아오는 경로**를 따라 이동한다.

## 2. 이 개념이 필요한 이유

논문의 시스템 그림은 장치 이름보다 **데이터가 어느 경계를 건너고, 어떤 저장 장소에 머물며, 어느 링크를 통과하는지**를 압축해서 보여준다.

프로그램·입력 → CPU 명령/주소 처리 → 메모리 계층 → 링크 → 가속기·저장장치·네트워크 → 결과

- **위치를 먼저 읽게 한다** — 코어 안의 레지스터·캐시, 보드 위의 DRAM·GPU, 랙 밖의 네트워크는 같은 “메모리”라는 말로 묶여도 지연·대역폭·공유 방식이 다르다.
- **화살표의 의미를 분리하게 한다** — 굵은 데이터 경로와 얇은 제어·동기화 경로를 나누면, 계산 장치와 이동 경로의 역할이 한눈에 보인다.
- **논문의 기여 지점을 고정한다** — 새 캐시, 메모리, 링크, 가속기, 스케줄러가 전체 경로의 어느 구간을 바꾸는지 먼저 표시할 수 있다.
- **수치의 기준을 만든다** — 대역폭은 장치 이름만으로 결정되지 않고, 온칩·패키지·보드·랙 경계와 함께 읽어야 한다.

## 3. 전체 구조 대표 다이어그램

아래 지도에서 **굵은 실선은 데이터**, **얇은 점선은 제어·동기화**, **점선 박스는 물리적 경계**다. CPU의 코어·캐시는 온칩에 있고, 메모리·가속기·스토리지·NIC는 보드와 랙의 서로 다른 경로에 놓인다.

<figure>
<svg viewBox="0 0 760 930" role="img" aria-label="CPU, 메모리, GPU와 가속기, NVMe 스토리지, NIC, 소켓 간 인터커넥트가 온칩·오프칩·랙 경계 안에서 세로로 이어진 전체 시스템 구조">
<defs>
<marker id="sysAtlas1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker>
</defs>
<rect x="10" y="10" width="740" height="900" rx="10" fill="none" stroke="var(--line-2)" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="26" y="32" font-size="12" fill="var(--sub)">랙 경계</text>
<rect x="26" y="44" width="708" height="856" rx="10" fill="none" stroke="var(--line-2)" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="42" y="66" font-size="12" fill="var(--sub)">보드·케이블 — 오프칩 영역</text>
<rect x="42" y="82" width="676" height="150" rx="8" fill="none" stroke="var(--line-2)" stroke-width="1.4" stroke-dasharray="5 4"/>
<text x="58" y="101" font-size="11" fill="var(--sub)">소켓 A · CPU 패키지</text>
<rect x="58" y="112" width="380" height="104" rx="8" fill="none" stroke="var(--line-2)" stroke-width="1.4" stroke-dasharray="5 4"/>
<text x="74" y="129" font-size="10" fill="var(--sub)">온칩 — CPU 다이</text>
<rect x="74" y="144" width="170" height="60" rx="7" fill="var(--inset)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="159" y="168" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CPU 코어</text>
<text x="159" y="186" text-anchor="middle" font-size="9.5" fill="var(--sub)">명령·주소·연산</text>
<rect x="264" y="144" width="160" height="60" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="344" y="168" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">L1/L2/L3 캐시</text>
<text x="344" y="186" text-anchor="middle" font-size="9.5" fill="var(--sub)">가까운 데이터</text>
<path d="M244 174 H264" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<rect x="458" y="144" width="230" height="60" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="573" y="168" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--fg)">I/O·PCIe 루트</text>
<text x="573" y="186" text-anchor="middle" font-size="9.5" fill="var(--sub)">DMA·장치 제어</text>
<path d="M424 174 H458" fill="none" stroke="var(--sub)" stroke-width="2" marker-end="url(#sysAtlas1)"/>
<text x="458" y="138" font-size="8.5" fill="var(--sub)">← 설정·MMIO</text>
<rect x="74" y="272" width="330" height="56" rx="7" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="239" y="296" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">메모리 컨트롤러</text>
<text x="239" y="314" text-anchor="middle" font-size="9.5" fill="var(--sub)">채널·주소 변환</text>
<rect x="74" y="344" width="200" height="56" rx="7" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="174" y="368" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">DRAM</text>
<text x="174" y="386" text-anchor="middle" font-size="9.5" fill="var(--sub)">주 메모리</text>
<path d="M200 328 V344" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<path d="M344 204 C 320 235 280 255 239 272" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<text x="330" y="248" font-size="8.5" fill="var(--sub)">데이터·주소</text>
<path d="M573 204 C 520 240 460 255 404 285" fill="none" stroke="var(--sub)" stroke-width="2" stroke-dasharray="3 2" marker-end="url(#sysAtlas1)"/>
<text x="468" y="280" font-size="8.5" fill="var(--sub)">DMA↔메모리</text>
<rect x="270" y="440" width="220" height="56" rx="7" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="380" y="464" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">PCIe / CXL</text>
<text x="380" y="482" text-anchor="middle" font-size="9.5" fill="var(--sub)">호스트 ↔ 장치 링크</text>
<path d="M573 204 C 560 300 450 400 404 440" fill="none" stroke="var(--sub)" stroke-width="2" stroke-dasharray="3 2" marker-end="url(#sysAtlas1)"/>
<text x="502" y="362" font-size="8.5" fill="var(--sub)">제어·동기화</text>
<rect x="42" y="520" width="676" height="150" rx="8" fill="none" stroke="var(--line-2)" stroke-width="1.4" stroke-dasharray="5 4"/>
<text x="166" y="539" font-size="11" fill="var(--sub)">가속기 패키지 · GPU</text>
<rect x="200" y="560" width="220" height="70" rx="7" fill="var(--inset)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="310" y="588" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU·가속기</text>
<text x="310" y="606" text-anchor="middle" font-size="9.5" fill="var(--sub)">SM·행렬 유닛</text>
<rect x="460" y="560" width="200" height="70" rx="7" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="560" y="584" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--fg)">GDDR/HBM</text>
<text x="560" y="600" text-anchor="middle" font-size="9" fill="var(--sub)">일반GPU=GDDR</text>
<text x="560" y="614" text-anchor="middle" font-size="9" fill="var(--sub)">AI가속기=HBM</text>
<path d="M420 595 H460" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<path d="M380 496 V560" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<rect x="200" y="720" width="200" height="60" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="300" y="744" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NVMe 스토리지</text>
<text x="300" y="762" text-anchor="middle" font-size="9.5" fill="var(--sub)">영속 데이터</text>
<rect x="460" y="720" width="180" height="60" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="550" y="744" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">NIC</text>
<text x="550" y="762" text-anchor="middle" font-size="9.5" fill="var(--sub)">이더넷·원격 랙</text>
<path d="M300 496 C 230 560 240 650 300 720" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<path d="M490 468 C 740 520 740 680 600 720" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<text x="470" y="690" font-size="8.5" fill="var(--sub)">PCIe/CXL 경유</text>
<rect x="100" y="810" width="260" height="56" rx="7" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="230" y="834" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">소켓 간 인터커넥트</text>
<text x="230" y="852" text-anchor="middle" font-size="9.5" fill="var(--sub)">소켓 A ↔ 소켓 B</text>
<rect x="400" y="810" width="260" height="56" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="530" y="834" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">소켓 B · 원격 메모리</text>
<text x="530" y="852" text-anchor="middle" font-size="9.5" fill="var(--sub)">다른 CPU·메모리 도메인</text>
<path d="M159 216 C 120 400 150 700 180 810" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<path d="M360 838 H400" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<path d="M60 892 H110" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas1)"/>
<text x="120" y="896" font-size="10" fill="var(--sub)">데이터 흐름</text>
<path d="M260 892 H310" fill="none" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#sysAtlas1)"/>
<text x="320" y="896" font-size="10" fill="var(--sub)">제어·동기화</text>
</svg>
<figcaption class="figcap">그림 — 전체 시스템 지도: CPU 내부의 코어·캐시에서 출발한 데이터가 메모리 컨트롤러·DRAM, PCIe/CXL·GPU·GDDR/HBM, NVMe, NIC, 소켓 간 인터커넥트로 갈라진다. 점선 박스는 온칩·오프칩·랙 경계를 표시한다.</figcaption>
</figure>

## 4. 단계별 동작 다이어그램

시나리오: **CPU가 GPU에 작업을 맡기고 결과를 다시 CPU 메모리에서 받는 과정**. 실제 구현에서는 CPU가 매 바이트를 직접 복사하기보다 장치의 DMA와 큐·doorbell을 이용해 전송을 겹칠 수 있다.

<figure>
<svg viewBox="0 0 1120 250" role="img" aria-label="CPU가 GPU에 작업을 맡기고 결과를 CPU 메모리로 받는 다섯 단계 데이터 흐름">
<defs>
<marker id="sysAtlas2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker>
</defs>
<text x="20" y="27" font-size="10" fill="var(--sub)">굵은 실선 = 데이터 이동 · 얇은 점선 = 제어·동기화</text>
<rect x="20" y="82" width="180" height="80" rx="8" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="110" y="111" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--fg)">① CPU 명령 발행</text>
<text x="110" y="132" text-anchor="middle" font-size="9.5" fill="var(--sub)">커널·주소·동기화</text>
<text x="110" y="148" text-anchor="middle" font-size="9.5" fill="var(--sub)">작업 설명자 준비</text>
<rect x="240" y="82" width="190" height="80" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="335" y="111" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--fg)">② 호스트 메모리</text>
<text x="335" y="132" text-anchor="middle" font-size="9.5" fill="var(--sub)">DRAM → PCIe/CXL</text>
<text x="335" y="148" text-anchor="middle" font-size="9.5" fill="var(--sub)">DMA 데이터 전송</text>
<rect x="470" y="82" width="180" height="80" rx="8" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="560" y="111" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">③ GPU 메모리 적재</text>
<text x="560" y="132" text-anchor="middle" font-size="9.5" fill="var(--sub)">입력 타일·가중치</text>
<text x="560" y="148" text-anchor="middle" font-size="9.5" fill="var(--sub)">GDDR/HBM에 배치</text>
<rect x="690" y="82" width="180" height="80" rx="8" fill="var(--inset)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="780" y="111" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--fg)">④ 가속기 연산</text>
<text x="780" y="132" text-anchor="middle" font-size="9.5" fill="var(--sub)">SM·행렬 유닛</text>
<text x="780" y="148" text-anchor="middle" font-size="9.5" fill="var(--sub)">GDDR/HBM에서 읽고 쓰기</text>
<rect x="910" y="82" width="190" height="80" rx="8" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="1005" y="111" text-anchor="middle" font-size="12.5" font-weight="700" fill="var(--fg)">⑤ 결과 회수</text>
<text x="1005" y="132" text-anchor="middle" font-size="9.5" fill="var(--sub)">GPU메모리→링크→DRAM</text>
<text x="1005" y="148" text-anchor="middle" font-size="9.5" fill="var(--sub)">CPU가 결과 사용</text>
<path d="M200 122 H240" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas2)"/>
<path d="M430 122 H470" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas2)"/>
<path d="M650 122 H690" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas2)"/>
<path d="M870 122 H910" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas2)"/>
<path d="M110 82 C110 45 780 45 780 82" fill="none" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#sysAtlas2)"/>
<text x="420" y="40" font-size="9.5" fill="var(--sub)">명령·완료·동기화 신호</text>
</svg>
<figcaption class="figcap">그림 — CPU의 명령 발행과 DMA 데이터 경로를 분리해 본 GPU 오프로드 순서: 호스트 DRAM의 입력이 링크를 건너 GPU 메모리(GDDR 또는 HBM)에 놓이고, 연산 뒤 결과가 반대 방향으로 돌아온다.</figcaption>
</figure>

## 5. 병목 또는 설계 선택 다이어그램

아래 막대는 특정 제품의 보장 수치가 아니라 **대표 피크 대역폭의 자릿수 단위 비교**다. 온칩 캐시와 HBM은 내부 병렬성·채널 수에 따라 넓어지고, PCIe·NVMe·NIC는 외부 링크·장치 경계에서 속도가 정해진다.

★주의: **온칩 캐시 수치는 멀티코어 칩 전체의 합산(aggregate) 대역폭이다.** 코어 하나의 L1D 접근은 실제로 수백 GB/s급(예: 4GHz 기준 256~512 GB/s)이지, TB/s급이 아니다 — PCIe·NVMe처럼 "단일 링크" 기준 수치와 같은 축에 놓고 직접 비교하면 안 된다(antigravity 검증, 2026-09-08).

<figure>
<svg viewBox="0 0 980 360" role="img" aria-label="온칩 캐시, HBM, PCIe Gen5 x16, NVMe, 이더넷 NIC의 대역폭 자릿수 비교 막대">
<defs>
<marker id="sysAtlas5" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker>
</defs>
<text x="20" y="28" font-size="13" font-weight="700" fill="var(--fg)">대표 대역폭의 대략적 크기 비교</text>
<text x="20" y="49" font-size="10" fill="var(--sub)">막대 길이는 자릿수 감각용이며, 단위와 경로가 서로 다르다.</text>
<path d="M245 62 H310" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#sysAtlas5)"/>
<text x="245" y="72" font-size="9" fill="var(--sub)">상대적 폭 — 왼쪽 기준</text>
<text x="20" y="101" font-size="11" fill="var(--fg)">온칩 캐시 접근(칩 합산)</text>
<rect x="245" y="82" width="560" height="28" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="245" y="82" width="520" height="28" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="820" y="101" font-size="10" fill="var(--sub)">~TB/s급(합산, 코어당은 수백GB/s)</text>
<text x="20" y="151" font-size="11" fill="var(--fg)">HBM</text>
<rect x="245" y="132" width="560" height="28" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="245" y="132" width="415" height="28" rx="6" fill="var(--mem-soft)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="675" y="151" font-size="10" fill="var(--sub)">수백 GB/s~TB/s</text>
<text x="20" y="201" font-size="11" fill="var(--fg)">PCIe Gen5 x16</text>
<rect x="245" y="182" width="560" height="28" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="245" y="182" width="205" height="28" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="465" y="201" font-size="10" fill="var(--sub)">~64 GB/s급</text>
<text x="20" y="251" font-size="11" fill="var(--fg)">NVMe SSD</text>
<rect x="245" y="232" width="560" height="28" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="245" y="232" width="78" height="28" rx="6" fill="var(--mem-soft)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="338" y="251" font-size="10" fill="var(--sub)">수 GB/s급</text>
<text x="20" y="301" font-size="11" fill="var(--fg)">Ethernet / NIC</text>
<rect x="245" y="282" width="560" height="28" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="245" y="282" width="125" height="28" rx="6" fill="var(--line)" stroke="var(--sub)"/>
<text x="385" y="301" font-size="10" fill="var(--sub)">수십~수백 Gbps</text>
<rect x="20" y="325" width="940" height="24" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="490" y="341" text-anchor="middle" font-size="9.5" fill="var(--fg)">구체 수치는 세대·제품·방향·효율·접근 패턴마다 다르므로 검증 필요 — GB/s와 Gbps도 같은 축으로 직접 환산하지 않는다.</text>
</svg>
<figcaption class="figcap">그림 — 온칩 캐시 접근 ~TB/s급, HBM 수백 GB/s~TB/s, PCIe Gen5 x16 ~64 GB/s급, NVMe 수 GB/s급, NIC 수십~수백 Gbps라는 자릿수 감각을 막대 길이로 표현한 도식. 정확한 최신 수치는 세대·제품별 대조가 필요하다.</figcaption>
</figure>

## 6. 주요 변형과 비교

<figure>
<svg viewBox="0 0 1040 300" role="img" aria-label="CPU와 GPU가 공유 메모리 풀을 쓰는 통합메모리 구조와 호스트 DRAM과 GPU 전용 메모리를 분리하는 디스크리트 GPU 구조 비교">
<defs>
<marker id="sysAtlas3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker>
</defs>
<rect x="15" y="15" width="490" height="260" rx="8" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="260" y="40" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">통합메모리 구조</text>
<text x="260" y="57" text-anchor="middle" font-size="9.5" fill="var(--sub)">Apple M시리즈·일부 APU의 공통 방향</text>
<rect x="60" y="82" width="145" height="56" rx="7" fill="var(--inset)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="132" y="105" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CPU</text>
<text x="132" y="122" text-anchor="middle" font-size="9.5" fill="var(--sub)">코어·캐시</text>
<rect x="315" y="82" width="145" height="56" rx="7" fill="var(--inset)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="387" y="105" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU</text>
<text x="387" y="122" text-anchor="middle" font-size="9.5" fill="var(--sub)">통합 가속기</text>
<rect x="185" y="188" width="170" height="56" rx="7" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="270" y="211" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">공유 메모리 풀</text>
<text x="270" y="228" text-anchor="middle" font-size="9.5" fill="var(--sub)">공통 주소·대역폭</text>
<path d="M132 138 C132 164 190 180 220 188" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas3)"/>
<path d="M387 138 C387 164 350 180 320 188" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas3)"/>
<rect x="535" y="15" width="490" height="260" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="780" y="40" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">디스크리트 GPU 구조</text>
<text x="780" y="57" text-anchor="middle" font-size="9.5" fill="var(--sub)">호스트 DRAM과 GPU 전용 메모리를 별도 보유</text>
<rect x="555" y="82" width="125" height="56" rx="7" fill="var(--inset)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="617" y="105" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CPU</text>
<text x="617" y="122" text-anchor="middle" font-size="9.5" fill="var(--sub)">호스트</text>
<rect x="705" y="82" width="145" height="56" rx="7" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="777" y="105" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">PCIe / CXL</text>
<text x="777" y="122" text-anchor="middle" font-size="9.5" fill="var(--sub)">분리 경계</text>
<rect x="875" y="82" width="125" height="56" rx="7" fill="var(--inset)" stroke="var(--cmp)" stroke-width="1.5"/>
<text x="937" y="105" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">GPU</text>
<text x="937" y="122" text-anchor="middle" font-size="9.5" fill="var(--sub)">장치</text>
<rect x="555" y="188" width="125" height="56" rx="7" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="617" y="211" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">호스트 DRAM</text>
<text x="617" y="228" text-anchor="middle" font-size="9.5" fill="var(--sub)">CPU 메모리</text>
<rect x="875" y="188" width="125" height="56" rx="7" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="937" y="209" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">GPU 메모리</text>
<text x="937" y="223" text-anchor="middle" font-size="8.5" fill="var(--sub)">GDDR(일반)·HBM(AI가속기)</text>
<path d="M680 110 H705" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas3)"/>
<path d="M850 110 H875" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas3)"/>
<path d="M617 138 V188" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas3)"/>
<path d="M937 138 V188" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas3)"/>
</svg>
<figcaption class="figcap">그림 — 통합메모리는 CPU·GPU가 하나의 메모리 풀과 주소 공간을 공유하는 방향이고, 디스크리트 GPU는 호스트 DRAM과 GPU 전용 메모리(일반 GPU는 GDDR, 데이터센터 AI가속기는 HBM) 사이를 PCIe/CXL·DMA가 잇는다.</figcaption>
</figure>

| 관점 | 통합메모리 | 디스크리트 GPU |
| --- | --- | --- |
| 메모리 배치 | CPU·GPU가 하나의 메모리 풀을 공유 | 호스트 DRAM과 GPU 전용 메모리(GDDR/HBM)를 분리 |
| 데이터 경로 | 공통 메모리 계층·패브릭 안에서 접근 | PCIe/CXL 경계와 DMA를 거쳐 전송 |
| 설계 초점 | 공유 대역폭·지연·일관성 | 링크 대역폭·GDDR/HBM 대역폭·전송 겹치기 |
| 시스템 효과 | 별도 장치 메모리 복사가 줄어드는 방향 | 용량·대역폭을 장치별로 확장하는 방향 |
| ★핵심 트레이드오프 | CPU(저지연 지향)·GPU(고대역폭 지향)가 **같은 메모리 버스 대역폭을 두고 경합**(bandwidth contention) | CPU(DDR)·GPU(GDDR/HBM)가 **독립 대역폭을 전용**으로 씀 — 그 대신 PCIe/CXL 복사 비용 발생 |

## 7. 논문에서 이 구조가 어떻게 표현되는지

논문 시스템 그림은 다음 읽기 순서로 데이터 경로를 복원한다.

<figure>
<svg viewBox="0 0 1040 245" role="img" aria-label="논문 시스템 그림의 박스, 굵은 데이터 화살표, 얇은 점선 제어 화살표, 점선 물리 경계 관례">
<defs>
<marker id="sysAtlas4" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker>
</defs>
<rect x="25" y="58" width="455" height="145" rx="8" fill="none" stroke="var(--line-2)" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="42" y="80" font-size="11" fill="var(--sub)">점선 박스 = 칩·보드·랙의 물리적 경계</text>
<rect x="60" y="118" width="135" height="54" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="127" y="141" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">하드웨어 유닛 A</text>
<text x="127" y="158" text-anchor="middle" font-size="9.5" fill="var(--sub)">코어·캐시·버퍼</text>
<rect x="330" y="118" width="135" height="54" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="397" y="141" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">하드웨어 유닛 B</text>
<text x="397" y="158" text-anchor="middle" font-size="9.5" fill="var(--sub)">메모리·가속기</text>
<path d="M195 137 H330" fill="none" stroke="var(--sub)" stroke-width="3" marker-end="url(#sysAtlas4)"/>
<text x="263" y="126" text-anchor="middle" font-size="9.5" fill="var(--sub)">굵은 실선 = 데이터</text>
<path d="M195 167 C240 212 285 212 330 167" fill="none" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#sysAtlas4)"/>
<text x="263" y="222" text-anchor="middle" font-size="9.5" fill="var(--sub)">얇은 점선 = 제어·동기화</text>
<rect x="555" y="58" width="455" height="145" rx="8" fill="none" stroke="var(--line-2)" stroke-width="1.5" stroke-dasharray="6 4"/>
<text x="572" y="80" font-size="11" fill="var(--sub)">경계를 따라 장치와 링크의 위치를 먼저 표시</text>
<rect x="590" y="110" width="155" height="64" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="667" y="136" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">칩 내부</text>
<text x="667" y="153" text-anchor="middle" font-size="9.5" fill="var(--sub)">캐시·연산 유닛</text>
<rect x="815" y="110" width="155" height="64" rx="7" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="892" y="136" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">보드·랙</text>
<text x="892" y="153" text-anchor="middle" font-size="9.5" fill="var(--sub)">DRAM·링크·NIC</text>
<path d="M745 142 H815" fill="none" stroke="var(--sub)" stroke-width="2.5" marker-end="url(#sysAtlas4)"/>
<text x="780" y="130" text-anchor="middle" font-size="9.5" fill="var(--sub)">경계 통과</text>
</svg>
<figcaption class="figcap">그림 — 논문 그림을 읽는 기본 범례: 박스는 하드웨어 유닛, 굵은 화살표는 대역폭이 큰 데이터 경로라는 관례, 얇은 점선은 제어·동기화, 점선 박스는 칩·보드·랙 경계다.</figcaption>
</figure>

- **박스**는 코어, 캐시, 메모리 컨트롤러, DRAM, 링크, 가속기, 저장장치 같은 하드웨어 유닛으로 읽는다.
- **화살표의 굵기**는 관례상 대역폭 또는 병렬 데이터 경로의 폭을 나타낸다. 먼저 그림의 범례와 본문 정의를 확인한다.
- **실선**은 데이터 이동, **점선**은 제어·동기화 신호로 해석한다.
- **점선 박스**는 칩·패키지·보드·랙처럼 물리적 경계를 표시하는 경우가 많다.
- **경계 밖의 화살표**는 링크·DMA·프로토콜·버퍼를 함께 확인하고, 경계 안의 화살표는 내부 데이터패스·캐시·메모리 계층을 확인한다.

이 관례가 논문마다 조금씩 다를 수 있다. 같은 도형을 만났을 때도 **그 논문의 범례, 캡션, 시스템 구성 설명이 우선**이다.

## 8. 이어서 볼 내부 문서

- [[04-08_CPU_Microarchitecture_OoO]]
- [[05-06_HBM]]
- [[05-05_DDR_LPDDR]]
- [[09-02_PCIe]]
- [[09-03_CXL]]
- [[11-05_Datacenter_Architecture]]
- [[07-01_GPU_Architecture]]

## 9. 신뢰 가능한 출처와 검증 상태

출처: Hennessy&Patterson Computer Architecture: A Quantitative Approach / Computer Organization and Design (표준 교과서 지식, 특정 판 페이지 대조는 안 함).

검증 상태: AI(codex) 초안, 2026-09-08 antigravity 반증 검증으로 4건 정정(온칩캐시 합산대역폭 명시·GPU 메모리 GDDR/HBM 구분·I/O경로 정정·통합메모리 경합 트레이드오프 추가 — codex 사용량 한도로 Claude가 직접 반영). 정량 수치는 여전히 자릿수 단위 근사이며 세대별 실제 수치 대조 필요.
