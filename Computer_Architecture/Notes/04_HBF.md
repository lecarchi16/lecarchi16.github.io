---
id: 04_HBF
title: HBF — High Bandwidth Flash
type: concept
domain: [memory]
status: draft
---

# HBF — High Bandwidth Flash
> NAND를 HBM처럼 TSV로 적층하고 광폭 인터페이스로 뽑아, "대역폭은 HBM에 근접·용량은 8–16배"를 노리는 신흥 메모리. SanDisk·SK하이닉스 주도로 2025년 OCP 표준화가 막 시작됐다 — 아직 상용 전, 학계는 채택 장벽(read amplification)부터 풀고 있다.

## 무엇인가
- **문제** — HBM은 대역폭은 압도적이지만 스택당 수십 GB로 용량이 막혀 있다. LLM 추론의 가중치·KV 캐시는 계속 커지는데, HBM만으로는 "대역폭은 남는데 용량이 모자란" 상황이 반복된다.
- **HBF의 답** — HBM과 같은 2.5D 패키징·TSV 적층 방식을 그대로 쓰되 DRAM 다이 대신 **NAND 다이**를 쌓는다. 핀당 속도·폭은 HBM과 비슷하게 유지해 "HBM과 같은 풋프린트에 8–16배 용량"을 노린다.
- **대가** — NAND는 DRAM보다 접근 지연이 훨씬 크고(μs 단위), 최소 접근 단위(page/block)가 커서 임의 접근에 불리하다. "용량은 얻지만 지연·접근 단위 문제를 새로 떠안는다"가 HBF 채택의 핵심 장벽.

## 표준화 현황 (2026)
- **2025-08-06** SanDisk·SK하이닉스 HBF 표준화 협력 MOU 체결.
- **2026-02-25** OCP(Open Compute Project) 프레임워크에서 글로벌 표준화 킥오프. 목표 스펙: HBM과 같은 풋프린트에 16-die NAND 스택, 읽기 대역폭 1.6 TB/s, 스택당 512 GB(DRAM 대비 8–16배 용량).
- **로드맵**: 샘플 2026년 하반기, 첫 상용 2027년 초 목표.
- **진영 차이** — SK하이닉스는 HBM 중심 + HBF를 용량 보완재로 위치시키는 반면, 삼성은 AI 메모리·스토리지 구조 재편의 한 축으로 더 크게 베팅하는 쪽으로 갈림.
- **업계 발언** — Gelsinger가 SK하이닉스 임원 앞에서 HBM을 "lousy memory"라 직격하며 HBF 부상 서사를 재점화(2026-07).

## 연구 전선 — 채택 장벽을 푸는 두 논문
표준화(하드웨어)와 시스템 연구(소프트웨어)가 같은 시기에 나란히 진행 중인 흔치 않은 국면.

- **read amplification 문제** — HBF는 KB 단위 최소 접근 granularity라, 2차원 타일 연산(행렬곱 등)을 1차원 메모리 레이아웃에 그대로 매핑하면 최대 10배 성능 저하가 난다. 2D 타일과 1D 레이아웃의 불일치가 원인.
- **TileLens** (Ju 외, 조지아텍 Qureshi 그룹, 2026-07) — 타일 경계에 맞춘 **tile-major 2D 레이아웃**(GPU DSL 소프트웨어 확장 + Tensor Memory Accelerator 하드웨어 확장)으로 이 문제를 해결. HBM 전용 대비 1% 이내 성능까지 좁힘(기존 레이아웃은 1.61~6.49배 느림). read amplification을 "레이아웃 불일치" 문제로 정확히 환원한 진단이 논문의 핵심.
- **FlashAccel** (Wang 외, CAS, 2026-07) — HBF를 GPU 패키지에 직접 통합(6스택)하고 지연 흡수용 아키텍처 지원 + 가중치·KV 캐시 전용 데이터 레이아웃 + 이종 메모리 관리 계층을 풀스택으로 설계. HBM 전용 대비 LLM 추론 처리량 2.54배.
- **둘을 같이 읽으면** — TileLens(레이아웃 불일치 해결)와 FlashAccel(시스템 통합)이 상보적이라, 이 둘로 HBF 시스템 연구의 현재 지형이 거의 완성된다.

<figure>
<svg viewBox="0 0 800 200" role="img" aria-label="HBF 구조와 채택 장벽 해결 축">
<defs><marker id="whf1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="20" width="200" height="70" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="116" y="42" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBM</text>
<text x="116" y="60" text-anchor="middle" font-size="10" fill="var(--sub)">DRAM 적층</text>
<text x="116" y="75" text-anchor="middle" font-size="10" fill="var(--sub)">대역폭 ○ 용량 ×</text>
<path d="M216 55 H260" fill="none" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#whf1)"/>
<text x="238" y="45" text-anchor="middle" font-size="9" fill="var(--sub)">DRAM→NAND</text>
<rect x="264" y="20" width="200" height="70" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="364" y="42" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">HBF</text>
<text x="364" y="60" text-anchor="middle" font-size="10" fill="var(--sub)">NAND 적층, 같은 풋프린트</text>
<text x="364" y="75" text-anchor="middle" font-size="10" fill="var(--sub)">용량 8–16배, 대역폭 근접</text>
<path d="M364 90 V110" fill="none" stroke="var(--sub)" marker-end="url(#whf1)"/>
<text x="364" y="124" text-anchor="middle" font-size="10" fill="var(--sub)">대가 — 지연↑ · 접근단위(KB) 큼</text>
<rect x="530" y="10" width="254" height="80" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="657" y="30" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">TileLens (레이아웃)</text>
<text x="657" y="46" text-anchor="middle" font-size="9" fill="var(--sub)">2D 타일-메모리 정렬</text>
<text x="657" y="61" text-anchor="middle" font-size="9" fill="var(--sub)">read amplification 해결</text>
<rect x="530" y="100" width="254" height="80" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="657" y="120" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">FlashAccel (시스템)</text>
<text x="657" y="136" text-anchor="middle" font-size="9" fill="var(--sub)">GPU 통합·관리계층</text>
<text x="657" y="151" text-anchor="middle" font-size="9" fill="var(--sub)">처리량 2.54배</text>
<path d="M474 50 C 500 50, 500 50, 530 50" fill="none" stroke="var(--sub)" marker-end="url(#whf1)"/>
<path d="M474 60 C 500 60, 500 140, 530 140" fill="none" stroke="var(--sub)" marker-end="url(#whf1)"/>
</svg>
<figcaption class="figcap">그림 — HBM에서 다이만 NAND로 바꾼 게 HBF, 남는 문제(지연·접근단위)를 레이아웃(TileLens)과 시스템 통합(FlashAccel) 두 축이 각각 공략</figcaption>
</figure>

## 계보·논문 연결
- `04_HBM.md` — HBM 자체 스펙·2.5D 패키징 배경은 그 노트가 원본. HBF는 "DRAM 다이를 NAND로 바꾼 파생"이라 그 노트의 파생 지도에도 표시됨.
- 관계 지도 `_Papers/maps/04_Memory.md` **계보 3 "LLM 메모리 장벽"**의 용량 축이 정확히 이 노트.
- 도메인 큐 `_Papers/domains/04_Memory.md`: TileLens, FlashAccel.

## 1차 자료
- SanDisk 발표: https://www.sandisk.com/company/newsroom/press-releases/2025/2025-08-06-sandisk-to-collaborate-with-sk-hynix-to-drive-standardization-of-high-bandwidth-flash-memory-technology
- SK하이닉스 뉴스룸: https://news.skhynix.com/sk-hynix-and-sandisk-begin-global-standardization-ofnext-generation-memory-hbf/
- OCP 공식 표준 문서 — 미수집(2026-02 킥오프 단계, 정식 스펙 미공개). 공개되면 `_ChipStandards/_whitepapers/Memory_DRAM/`에 추가할 것.
