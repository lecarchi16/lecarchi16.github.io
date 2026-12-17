---
id: 05_CoWoS_2.5D패키징
title: CoWoS · 2.5D 패키징 — 인터포저 위에서 GPU와 HBM을 잇는 법
type: concept
domain: [interconnect]
status: draft
---

# CoWoS · 2.5D 패키징 — 인터포저 위에서 GPU와 HBM을 잇는 법
> `04_HBM.md`가 "왜 초광폭 인터페이스가 필요한가"를 다뤘다면, 이 노트는 그 배선을 실제로 누가 무슨 공정으로 만드는지, 그리고 그 공정 하나가 왜 최근 AI 칩 공급 전체의 병목이 됐는지를 다룬다.

## 무엇인가
- **정의**: Chip on Wafer on Substrate. TSMC가 2012년 상용화한 2.5D 패키징 — GPU와 HBM 스택을 하나의 실리콘 인터포저 위에 나란히(수평) 배치하고, 인터포저 내부 배선으로 연결한다.
- **3층 구조**: 유기 기판 → 실리콘 인터포저(서브마이크론급 배선) → 그 위의 다이들. 인터포저는 65nm급 웨이퍼 공정으로 따로 만드는 "칩 하나"라, 대면적 수율 관리 부담이 그대로 비용에 얹혀 일반 패키징 대비 5~10배 비싸다.
- **왜 필요한가**: 인터포저의 배선 폭이 1μm 이하로 일반 기판(PCB)의 약 1/50. HBM3E의 1024-bit 인터페이스처럼 수천 개 마이크로범프가 필요한 초광폭 연결은 이 정밀도가 아니면 물리적으로 못 낸다.
- **실측 성능**: H100(CoWoS-S) 3.35 TB/s, B200(CoWoS-L) 8 TB/s 메모리 대역폭.

<figure>
<svg viewBox="0 0 800 260" role="img" aria-label="CoWoS 세 변형 비교 — S·R·L">
<text x="24" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">CoWoS-S — 전면 실리콘</text>
<rect x="24" y="34" width="230" height="130" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="139" y="66" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">인터포저 전체가</text>
<text x="139" y="84" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">단일 실리콘 웨이퍼</text>
<text x="139" y="110" text-anchor="middle" font-size="10" fill="var(--sub)">최고 배선밀도·최고성능</text>
<text x="139" y="126" text-anchor="middle" font-size="10" fill="var(--sub)">비용 최고 · ~3.3x reticle</text>
<text x="139" y="150" text-anchor="middle" font-size="10" fill="var(--accent)">A100 · H100</text>
<text x="285" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">CoWoS-R — 유기 RDL</text>
<rect x="285" y="34" width="230" height="130" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="66" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">실리콘 대신</text>
<text x="400" y="84" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">유기 재료(RDL)</text>
<text x="400" y="110" text-anchor="middle" font-size="10" fill="var(--sub)">저비용 · 면적 제한 없음</text>
<text x="400" y="126" text-anchor="middle" font-size="10" fill="var(--sub)">배선밀도·대역폭 낮음</text>
<text x="400" y="150" text-anchor="middle" font-size="10" fill="var(--accent)">네트워킹 ASIC</text>
<text x="546" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">CoWoS-L — 하이브리드</text>
<rect x="546" y="34" width="230" height="130" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="661" y="66" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">유기 RDL +</text>
<text x="661" y="84" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">국소 실리콘 브릿지(LSI)</text>
<text x="661" y="110" text-anchor="middle" font-size="10" fill="var(--sub)">성능+확장성+비용 균형</text>
<text x="661" y="126" text-anchor="middle" font-size="10" fill="var(--sub)">5.5~9x reticle 확장</text>
<text x="661" y="150" text-anchor="middle" font-size="10" fill="var(--accent)">B200 이후 메인스트림</text>
<rect x="24" y="188" width="752" height="52" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="209" text-anchor="middle" font-size="11" fill="var(--fg)">추세: AI 모델↑ → HBM 스택 수↑ → 인터포저 대면적 필요 → CoWoS-S 한계(≈3.3x) 도달 → CoWoS-L로 이동</text>
<text x="400" y="228" text-anchor="middle" font-size="11" fill="var(--fg)">차세대 CoPoS(패널 기반, 2028~2029 양산) — 웨이퍼의 원형 낭비를 없애 비용을 더 낮추려는 시도</text>
</svg>
<figcaption class="figcap">그림 — CoWoS-S(전면 실리콘)·R(유기 RDL)·L(하이브리드) 세 변형의 구조·용도 비교</figcaption>
</figure>

## GPU와 HBM이 한 패키지가 되는 8단계
책임 소재가 회사별로 나뉜다 — 이 분업 구조 자체가 아래 "공급망" 절의 SK하이닉스-TSMC-삼성 구도를 만든다.

**메모리 회사 (①~④)**
1. DRAM core die 제조 — 1b~1c nm 공정, 이후 30μm까지 박막화
2. Base die 수령 — TSMC(또는 자체 파운드리)에서 로직 베이스 다이 공급받음
3. Stack 적층 — TSV + 본딩(MR-MUF·TC-NCF 등)으로 12~16층
4. KGSD 검증 — 적층 스택 전체를 wafer·package 레벨로 테스트

**TSMC (⑤~⑦)**
5. HBM stack 수령 — 검증 통과분만 TSMC로 물류 이송
6. CoWoS-L 인터포저 결합 — HBM 스택 8개 + GPU 다이 2개가 인터포저 위에서 stitching
7. Molding·최종 패키징 — Lid·TIM·기판 결합

**NVIDIA (⑧)**
8. 시스템 통합 — GPU를 보드로, 보드를 NVL72 랙 시스템으로

## 왜 중요한가 — 아키텍처 관점
- **전력의 실제 지배 요인**: AI 가속기 총 소비전력의 30~40%가 메모리 I/O. 프로세서-HBM 거리가 CoWoS의 수mm냐 일반 패키지의 수cm냐가 그대로 구동 전력 차이로 나타난다.
- **메모리 세대 전환이 곧 패키징 재설계**: HBM4에서 인터페이스가 1024→2048비트로 두 배 되면서 인터포저를 처음부터 다시 설계해야 했다. 메모리 스펙과 패키징 공정이 분리되지 않는다.
- **출하량이 패키징 캐파에 종속**: NVL72 랙 하나(GPU 72개)가 CoWoS-L 웨이퍼 14~18장을 소모 — AI 칩이 아무리 잘 설계돼도 인터포저 웨이퍼 공급이 출하량 상한이 된다.

## 공급망·현재 전선 (2026)
- **TSMC 캐파**: 2024년 월 35,000장 → 2026년 120,000~130,000장(4배 증설)에도 수요가 앞서가 부족 지속. 구조적 부족은 2027년까지 전망.
- **NVIDIA 점유율**: 2026년 CoWoS 전체 캐파의 약 60%(연 595,000장), CoWoS-L만 따지면 70% 선점.
- **OSAT 외주**: TSMC가 240,000~270,000장(전체의 약 20%)을 외주 위탁.
- **한국의 위치**:
  - SK하이닉스 — HBM 세계 1위권이지만 자체 첨단 패키징 라인이 없어 CoWoS를 전적으로 TSMC에 의존. HBM4부터는 파운드리 위탁까지 추가로 얹힘.
  - 삼성 — 파운드리+HBM+패키징(I-Cube)을 유일하게 수직통합 보유하나, 파운드리 투자를 축소(2026년 약 $3.5B)하고 있어 "강점은 있는데 고객 확보가 과제"인 상태.
  - 한국 OSAT(네패스·하나마이크론·SFA반도체) — HBM 후공정·팬아웃 패키징으로는 성장 중이지만, CoWoS급 2.5D 실리콘 인터포저 기술이 없어 이 시장에는 진입 자체가 안 됨.
  - 정책 — 미국이 첨단 패키징 전용 지원($3B)을 따로 두는 것과 달리, 한국은 메모리·파운드리 중심 지원이라 패키징 특화 지원이 미흡한 상태로 지적됨.

## 참고 자료
- `04_HBM.md` — 이 패키징이 실어 나르는 메모리 자체의 구조·세대·아키텍처적 의미.
- `05_UCIe_칩렛.md` — 패키지 **안**에서 다이끼리 잇는 표준(UCIe)과의 관계: CoWoS는 그 물리적 기판이고, AMD MI300X는 SoIC 3D 적층 + CoWoS(이른바 "3.5D")를 함께 쓴 실물 사례.
- `07_CPU_SoC.md` — 모놀리식 vs 칩렛이 "무엇을 통합하느냐"의 물리적 구현 축이라면, CoWoS는 그 칩렛을 실제로 붙이는 공정 중 하나.
- **구조·개념 설명**: SemiHub CoWoS 시리즈(5편, 2026-07) https://semihub.io/blog/cowos-guide-1.html~5.html — 각주·출처 표기가 없는 블로그라 개별 수치는 아래처럼 별도 대조함.
- **공급망 수치 대조 결과(2026-07-31 검증)**:
  - TSMC 캐파 35K(2024)→130K장/월(2026 말) — [TrendForce](https://www.trendforce.com/news/2026/06/15/news-tsmc-cowos-supply-demand-gap-reportedly-seen-narrowing-from-20-to-10-by-end-2026-as-capacity-expands/), Morgan Stanley 리서치 인용 보도와 일치. 일부 매체는 140K까지도 언급 — 상한선은 출처별로 편차 있음.
  - NVIDIA 점유율 60%·연 595,000장 — Morgan Stanley 리서치노트([BigGo Finance](https://finance.biggo.com/news/B4HCopsBZ4N-kGRr7STX) 등 재인용)와 수치 정확히 일치.
  - 삼성 파운드리 투자 $3.5B(2026, 반토막) — [Tom's Hardware](https://www.tomshardware.com/tech-industry/samsung-to-cut-foundry-investment-in-half-to-usd3-5b-says-report-rivals-expected-to-invest-more) 보도와 일치. 단, 이건 파운드리 한정 수치고, 삼성 반도체 **전체**(메모리+파운드리+R&D) 투자는 2026년 110조원으로 오히려 전년比 21.7%p 증가([전자신문](https://www.etnews.com/20260319000413) 3/19)했다 — 파운드리만 축소, 메모리 쪽에서 전체를 끌어올리는 구도.
  - 삼성 하이브리드 본딩(HCB) 수율 약 10% — [TrendForce](https://www.trendforce.com/news/2026/04/29/news-sk-hynix-reportedly-completes-12-high-hybrid-bonding-hbm-validation-works-to-raise-yields-for-mass-production/), [Tom's Hardware](https://www.tomshardware.com/pc-components/dram/samsung-to-adopt-hybrid-bonding-for-hbm4-memory) 보도와 일치.
  - 검증 안 됨/주의: OSAT 외주 물량(24~27만장) MR-MUF 자체 수율(~80%)은 위 서치에서 독립 확인 못 함 — SemiHub 원문 수치 그대로 남겨둠, 추가 검증 필요.
