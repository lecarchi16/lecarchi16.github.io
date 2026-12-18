---
id: 05-02_Cache_Coherence
title: 캐시 일관성 (Cache Coherence, 기초)
type: mechanism
domain: [fundamentals]
status: reviewed
source: [표준 컴퓨터구조 교과서 지식(MESI) + KU/Coursework/2026_Spring/COSE321_컴퓨터시스템설계/01_Lectures/ACA-Lec07_Coherence.md(ARM
    Cortex-A9/A8 실제 구현 포함)]
related: [기초_캐시_메모리계층, 05_CXL, 00_CPU_마이크로아키텍처]
last_verified: '2026-09-09'
---

# 캐시 일관성 (Cache Coherence, 기초)

> [[05-01_Cache_Memory_Hierarchy]]의 다음 장 — 그 노트는 "캐시 하나, 코어 하나" 기준이었고 멀티코어 일관성은
> 범위 밖이라고 TODO로 남겨뒀다. 이 노트가 그 TODO를 채운다.

## 1. 한 문장 정의
멀티코어에서 여러 코어가 각자 L1 캐시에 같은 메모리 주소의 사본을 들고 있을 때, 한 코어가 값을 바꾸면 다른 코어의 사본이 낡은 값(stale)이 되는 문제를 막는 프로토콜이 캐시 일관성(coherence)이다.

## 2. 이 개념이 필요한 이유
멀티코어에서는 각 코어의 private L1이 같은 주소를 동시에 들고 있을 수 있다. 예를 들어 메모리의 X = 0을 Core 0과 Core 1이 각각 읽으면 두 L1에 X = 0의 복사본이 생긴다. 이때 Core 0이 X = 1을 쓰면 Core 0의 복사본은 최신 값이지만 Core 1의 복사본은 낡은 값(stale)이 된다. Core 1이 자기 L1만 보고 읽으면 이미 폐기된 값을 읽게 된다.

coherence protocol은 다른 복사본을 **invalidate(무효화)**하거나 최신 데이터를 가진 코어가 값을 전달하고 소유권을 넘기도록 한다. 논문에서 다음 표현이 나오면 바로 이 흐름과 연결해서 읽는다.

- **coherence traffic**: 캐시 라인의 소유권·데이터·상태를 맞추기 위해 코어와 interconnect를 오가는 요청, 응답, 메타데이터 트래픽
- **invalidation**: 다른 코어가 가진 같은 라인을 더 이상 읽을 수 없게 Invalid로 바꾸는 제어 동작
- **cache-to-cache transfer**: 메모리나 L3를 거치지 않고 최신 라인을 가진 캐시에서 요청한 캐시로 직접 전달하는 동작

코어 수가 늘수록 이 트래픽 자체가 성능·전력의 병목이 되고, CXL 같은 신기술은 이 개념을 소켓 밖과 랙 단위로 확장하는 것이므로 이 구조를 먼저 이해해야 논문의 동기를 따라갈 수 있다.

## 3. 전체 구조 대표 다이어그램 — private L1, 공유 L3, interconnect
<figure>
<svg viewBox="0 0 900 300" role="img" aria-label="코어별 L1 캐시와 공유 L3, 코어 간 인터커넥트 구조">
<defs><marker id="coh1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker><marker id="coh4" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--cmp)"/></marker><marker id="coh5" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--accent)"/></marker></defs>
<rect x="30" y="20" width="140" height="90" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="100" y="44" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">Core 0</text>
<text x="100" y="62" text-anchor="middle" font-size="9.5" fill="var(--sub)">L1 캐시</text>
<text x="100" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">주소 X 사본</text>
<rect x="220" y="20" width="140" height="90" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="290" y="44" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">Core 1</text>
<text x="290" y="62" text-anchor="middle" font-size="9.5" fill="var(--sub)">L1 캐시</text>
<text x="290" y="78" text-anchor="middle" font-size="9" fill="var(--sub)">주소 X 사본</text>
<rect x="410" y="20" width="140" height="90" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="480" y="44" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">Core 2</text>
<text x="480" y="62" text-anchor="middle" font-size="9.5" fill="var(--sub)">L1 캐시</text>
<rect x="600" y="20" width="140" height="90" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="670" y="44" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">Core 3</text>
<text x="670" y="62" text-anchor="middle" font-size="9.5" fill="var(--sub)">L1 캐시</text>
<path d="M100 110 V150" fill="none" stroke="var(--accent)" stroke-width="2" marker-end="url(#coh5)"/>
<path d="M290 110 V150" fill="none" stroke="var(--sub)" stroke-width="2" marker-end="url(#coh1)"/>
<path d="M480 110 V150" fill="none" stroke="var(--sub)" stroke-width="2" marker-end="url(#coh1)"/>
<path d="M670 110 V150" fill="none" stroke="var(--sub)" stroke-width="2" marker-end="url(#coh1)"/>
<rect x="30" y="150" width="710" height="50" rx="6" fill="var(--mem)" fill-opacity=".2" stroke="var(--mem)"/>
<text x="385" y="180" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">코어 간 인터커넥트(버스 또는 mesh) — coherence 트래픽이 흐르는 경로</text>
<path d="M100 150 C175 128 235 120 290 110" fill="none" stroke="var(--cmp)" stroke-dasharray="5 4" marker-end="url(#coh4)"/>
<path d="M100 150 C270 126 490 120 670 110" fill="none" stroke="var(--cmp)" stroke-dasharray="5 4" marker-end="url(#coh4)"/>
<text x="440" y="136" text-anchor="middle" font-size="9.5" fill="var(--cmp)">invalidate / ownership control</text>
<path d="M385 200 V230" fill="none" stroke="var(--sub)" stroke-width="2" marker-end="url(#coh1)"/>
<rect x="235" y="230" width="300" height="50" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="385" y="260" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">공유 L3 / 메모리</text>
</svg>
<figcaption class="figcap">그림 — 코어 0·1이 같은 주소 X를 각자 L1에 캐싱한 상태. 한쪽이 X를 쓰면 인터커넥트를 통해 다른 쪽에 알려야 한다(invalidate 또는 update).</figcaption>
</figure>

## 4. 단계별 동작 다이어그램 — MESI 상태 전이

MESI는 캐시 줄마다 하나씩 붙은 FSM이다. 입력은 프로세서 요청(read, write)과 버스에서 엿본 다른 코어의 요청이고, 출력은 버스 동작(무효화, 쓰기 되돌림)이다. 출력을 화살표에 `입력/동작`으로 적으므로 Mealy 표기다. 상태와 이벤트 조합이 많아 프로토콜 명세는 보통 그림보다 표로 적는다. FSM 자체의 구성과 Moore·Mealy 구분은 [[01-03_Sequential_Logic]].
<figure>
<svg viewBox="0 0 700 460" role="img" aria-label="MESI 프로토콜 4개 상태와 전이">
<defs><marker id="coh2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker><marker id="coh6" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--cmp)"/></marker><marker id="coh7" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--accent)"/></marker></defs>
<circle cx="180" cy="90" r="55" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="180" y="85" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">M</text>
<text x="180" y="102" text-anchor="middle" font-size="8.5" fill="var(--sub)">Modified</text>
<circle cx="520" cy="90" r="55" fill="var(--inset)" stroke="var(--line-2)" stroke-width="1.5"/>
<text x="520" y="85" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">E</text>
<text x="520" y="102" text-anchor="middle" font-size="8.5" fill="var(--sub)">Exclusive</text>
<circle cx="520" cy="330" r="55" fill="var(--mem)" fill-opacity=".2" stroke="var(--mem)" stroke-width="1.5"/>
<text x="520" y="325" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">S</text>
<text x="520" y="342" text-anchor="middle" font-size="8.5" fill="var(--sub)">Shared</text>
<circle cx="180" cy="330" r="55" fill="var(--inset)" stroke="var(--line-2)" stroke-width="1.5"/>
<text x="180" y="325" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">I</text>
<text x="180" y="342" text-anchor="middle" font-size="8.5" fill="var(--sub)">Invalid</text>
<path d="M465 120 H235" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#coh7)"/>
<text x="350" y="135" text-anchor="middle" font-size="8.5" fill="var(--accent)">local write(내가 E, silent) → M</text>
<path d="M145 275 V145" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#coh2)"/>
<text x="112" y="215" text-anchor="middle" font-size="8" fill="var(--sub)" transform="rotate(-90 112 215)">쓰기 미스(PrWr,BusRdX) → M</text>
<path d="M180 145 V275" fill="none" stroke="var(--cmp)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#coh6)"/>
<text x="205" y="215" text-anchor="middle" font-size="8" fill="var(--cmp)" transform="rotate(-90 205 215)">remote BusRdX → invalidate</text>
<path d="M520 145 V275" fill="none" stroke="var(--cmp)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#coh6)"/>
<text x="555" y="215" text-anchor="middle" font-size="8.5" fill="var(--cmp)">remote BusRd → E에서 S로</text>
<path d="M235 330 H465" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#coh2)"/>
<text x="350" y="320" text-anchor="middle" font-size="8.5" fill="var(--sub)">로컬 read miss, 다른 코어도 보유 중 → S</text>
<path d="M465 355 H235" fill="none" stroke="var(--cmp)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#coh6)"/>
<text x="350" y="375" text-anchor="middle" font-size="8.5" fill="var(--cmp)">remote BusRdX/BusInv → invalidate</text>
<path d="M225 298 L475 122" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#coh2)"/>
<text x="215" y="255" text-anchor="middle" font-size="8" fill="var(--sub)">로컬 read miss,</text>
<text x="215" y="266" text-anchor="middle" font-size="8" fill="var(--sub)">다른 사본 없음 → E</text>
<path d="M219 129 Q322 210 460 285" fill="none" stroke="var(--cmp)" stroke-width="1.5" stroke-dasharray="5 4" marker-end="url(#coh6)"/>
<text x="470" y="250" text-anchor="middle" font-size="8" fill="var(--cmp)">remote BusRd →</text>
<text x="470" y="261" text-anchor="middle" font-size="8" fill="var(--cmp)">flush 후 S</text>
<path d="M481 291 Q378 210 240 135" fill="none" stroke="var(--accent)" stroke-width="1.5" marker-end="url(#coh7)"/>
<text x="440" y="180" text-anchor="middle" font-size="8" fill="var(--accent)">local write(내가 S) →</text>
<text x="440" y="191" text-anchor="middle" font-size="8" fill="var(--accent)">BusUpgr 후 M</text>
<text x="350" y="430" text-anchor="middle" font-size="9.5" fill="var(--sub)">실선=로컬 이벤트(이 코어의 read/write) · 점선=원격 이벤트(다른 코어의 버스 트랜잭션을 snoop)</text>
</svg>
<figcaption class="figcap">그림 — MESI 4개 상태(Modified/Exclusive/Shared/Invalid)의 전이 9종(로컬 4·원격 5). E 상태가 있어 "읽고 바로 쓰는" 흔한 패턴에서 BusInv 없이 조용히 E→M으로 갈 수 있다는 게 MSI 대비 MESI의 핵심 이득이다.</figcaption>
</figure>

| 전이 | 조건 | 의미 |
|---|---|---|
| I → E | 로컬 read miss, snoop 결과 다른 캐시에 사본 없음 | 나만 갖는 clean 사본 획득 |
| I → S | 로컬 read miss, 다른 캐시에 사본 있음 | 공유 사본 획득 |
| I → M | 로컬 write miss(PrWr, BusRdX) | 쓰기 미스 시 바로 M으로(구현에 따라 E를 거칠 수도 있음) |
| E → M | 로컬 write hit | **silent**(버스 트래픽 없음) — E의 존재 이유 |
| E → S | 원격 BusRd snoop | 다른 코어가 읽어감, 나는 clean 상태 유지하며 강등 |
| S → M | 로컬 write hit(BusUpgr/BusInv) | 다른 사본 무효화 요청 후 승격 |
| S → I | 원격 BusRdX/BusInv snoop | 다른 코어가 씀, 내 사본 폐기 |
| M → S | 원격 BusRd snoop | 최신 데이터를 flush(공급)하고 강등 |
| M → I | 원격 BusRdX snoop | 다른 코어가 씀, 내 사본 폐기(데이터도 넘겨줌) |

(출처: `ACA-Lec07_Coherence.md`, COSE321 컴퓨터시스템설계 2026-1 강의자료 §9-10)

## 5. 병목 다이어그램 — False Sharing
<figure>
<svg viewBox="0 0 800 240" role="img" aria-label="false sharing 병목">
<defs><marker id="coh3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="30" y="30" width="300" height="70" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="180" y="52" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">캐시 라인 (예: 64바이트)</text>
<rect x="50" y="65" width="120" height="24" rx="3" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="110" y="82" text-anchor="middle" font-size="9" fill="var(--fg)">변수 A(코어0 씀)</text>
<rect x="180" y="65" width="120" height="24" rx="3" fill="var(--mem)" fill-opacity=".25" stroke="var(--mem)"/>
<text x="240" y="82" text-anchor="middle" font-size="9" fill="var(--fg)">변수 B(코어1 씀)</text>
<text x="380" y="60" text-anchor="middle" font-size="10" fill="var(--sub)">A와 B는 서로 다른 변수인데</text>
<text x="380" y="76" text-anchor="middle" font-size="10" fill="var(--sub)">같은 캐시라인에 있다</text>
<path d="M30 130 H730" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#coh3)"/>
<text x="200" y="122" font-size="9.5" fill="var(--sub)">코어0이 A를 씀</text>
<text x="450" y="122" font-size="9.5" fill="var(--sub)">→ 라인 전체 invalidate(B도 같이)</text>
<text x="200" y="150" font-size="9.5" fill="var(--sub)">코어1이 B를 씀</text>
<text x="450" y="150" font-size="9.5" fill="var(--sub)">→ 라인 전체 invalidate(A도 같이)</text>
<rect x="30" y="170" width="700" height="50" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="380" y="200" text-anchor="middle" font-size="10.5" fill="var(--fg)">실제로는 서로 다른 데이터를 썼는데도, 캐시라인 단위 invalidate라 계속 서로를 무효화 — 데이터 공유가 없어도 트래픽 발생</text>
</svg>
<figcaption class="figcap">그림 — False sharing: 서로 다른 코어가 서로 다른 변수를 쓰지만 같은 캐시라인에 있어서 라인 단위 invalidate가 반복되는 병목.</figcaption>
</figure>

Lock-free 자료구조(CAS 기반)의 성능은 이 coherence 동작에 직결된다. CAS가 도는 라인이 이미 이 코어의 M 상태면 빠르지만, 여러 코어가 번갈아 같은 라인을 M으로 뺏어가는 **cache line bouncing**(M→I→M→I…)이 일어나면 매우 느려진다. False sharing 회피(padding으로 무관한 변수를 다른 라인에 배치)가 lock-free 설계의 핵심 이유가 이것이다.

**Coherence ≠ Consistency**: 위 상태전이는 **같은 주소**에 대한 write들이 모든 코어에 같은 순서로 보이도록(write serialization) 보장할 뿐이다. **서로 다른 주소** 사이의 write 순서(예: 코어 A가 `x=1; y=2` 순서로 썼을 때 다른 코어들이 그 순서를 그대로 보는지)는 별도의 **메모리 일관성 모델**(Sequential Consistency, TSO, Relaxed 등)이 규정한다. Coherence protocol과 memory consistency model은 서로 다른 계층의 보장이다.

## 6. 주요 변형과 비교
| 관점 | Snooping | Directory-based |
|---|---|---|
| 방식 | 모든 캐시가 버스를 감시(snoop), 요청을 브로드캐스트 | 디렉터리가 "누가 이 주소를 캐싱 중인지" 추적, 필요한 코어에만 메시지 전송 |
| 적합 규모 | 코어 수 적을 때(버스 브로드캐스트 비용 감당 가능, 대략 8~16코어까지) | 코어 수 많을 때(브로드캐스트 대신 point-to-point) |
| 확장성 | 낮음(버스 대역폭이 병목) | 높음(디렉터리 크기·정확도가 새 병목) |
| 실사례 | Cortex-A9 MPCore + SCU(2코어 L1 D$ 간 MESI snoop) | 대규모 멀티코어(Intel 최신 세대 등)는 snoop+directory 하이브리드 |

### MOESI — MESI + Owned
AMD 등 일부 아키텍처는 MESI에 **O(Owned)** 상태를 더한 MOESI를 쓴다. O는 "dirty 데이터를 들고 있으면서 동시에 다른 캐시에 S로 공유를 허용"하는 상태 — BusRd snoop이 오면 owner가 직접 데이터를 공급하고, **memory writeback을 미룰 수 있다**(M→S 전이에서 항상 memory까지 flush해야 하는 MESI의 낭비를 줄임). ARM Cortex-A8부터 일부 모델이 MOESI를 쓴다.

### ARM 실제 구현
- **Cortex-A9 MPCore + SCU(Snoop Control Unit)**: 코어 최대 4개의 L1 D$ 사이에서 MESI snooping을 수행. SCU가 local directory + bus filter 역할을 겸해 불필요한 snoop 트래픽을 줄인다. L2$는 PIPT(Physically Indexed Physically Tagged)로 L1과 coherent하게 유지된다.
- **ARMv8 + ACE(AXI Coherency Extensions)**: AMBA 4 버스 표준의 일부로, bus 레벨에서 cache 상태 신호(snoop 요청·CMO)를 표준화해 서로 다른 IP 블록(코어·GPU·가속기)끼리도 coherent하게 묶을 수 있게 한다.

(출처: `ACA-Lec07_Coherence.md`, COSE321 컴퓨터시스템설계 2026-1 강의자료 §11-13)

## 7. 논문에서 이 구조가 어떻게 표현되는지
논문의 coherence 관련 그림은 보통 (a) 상태 전이도(원+화살표, 이 노트의 4절과 같은 형식)로 프로토콜 자체를 설명하거나, (b) 코어-인터커넥트 블록도로 트래픽 경로를 보여준다. "invalidation", "cache-to-cache transfer", "coherence miss" 같은 용어가 나오면 이 노트의 개념을 그 논문의 구체 설계에 대입해서 읽으면 된다.

## 8. 이어서 볼 내부 문서
- [[05-01_Cache_Memory_Hierarchy]]
- [[09-03_CXL]]
- [[04-08_CPU_Microarchitecture_OoO]]

## 9. 신뢰 가능한 출처와 검증 상태
출처: 표준 컴퓨터구조 교과서 지식(MESI 프로토콜은 CA:AQA/COD 공통 내용) + `KU/Coursework/2026_Spring/COSE321_컴퓨터시스템설계/01_Lectures/ACA-Lec07_Coherence.md`(고려대 COM515 Advanced Computer Architecture 자료 기반, ARM Cortex-A9/A8 실제 구현·ACE 표준 포함). MESI 전이표(4절)와 ARM 구현·MOESI(6절)는 이 강의자료로 대조·보강함. 실제 프로세서의 인코딩 세부는 제조사·세대마다 다를 수 있다.

검증 상태: codex 초안 + 실제 강의자료 대조 완료(2026-09-09). 원 강의자료 자체의 1차 출처(ARM TRM 등)까지는 추가 대조 안 함.
