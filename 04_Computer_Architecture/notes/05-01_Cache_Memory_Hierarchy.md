---
id: 05-01_Cache_Memory_Hierarchy
title: 캐시 · 메모리 계층 (기초)
type: concept
domain: [fundamentals]
status: reviewed
source: ['DDCA(Harris&Harris, RISC-V edition) Ch.8 Memory Systems — 표준 교과서 지식']
related: [기초_가상메모리_MMU_TLB, 04_HBM, 04_PIM, 04_DRAM_교란_보안, 05_CXL, 기초_캐시_일관성]
last_verified: '2026-09-09'
legacy_cross_link_note: COSE222_컴퓨터구조(2026-2, 김영근) · COSE321_컴퓨터시스템설계 05_ExamPrep\2026_Spring_final\COSE321_CSD_심화정리\05_Cache.md(★진짜
  개념 노트 — 강의노트+STT+기출 5개년 대조, ARM 계산예제·comparator/multiplexer 비용까지)
---

# 캐시 · 메모리 계층 (기초)

## 왜 계층인가 — 메모리 벽(Memory Wall)
CPU 클럭은 매년 빨라졌지만 DRAM 접근 지연은 거의 안 줄었다 — 이 격차가 "메모리 벽"이다. 완전히 빠른
메모리(SRAM)로만 시스템을 채우면 비싸고 크다. 계층화(작고 빠른 것 → 크고 느린 것)로 "빠른 것처럼 보이게"
만드는 게 캐시의 존재 이유. 근거: **참조 지역성(locality of reference)**.
- **시간적 지역성**: 최근 접근한 데이터는 곧 다시 접근될 가능성이 높다 (루프의 변수)
- **공간적 지역성**: 접근한 주소 근처도 곧 접근될 가능성이 높다 (배열 순회, 인접 명령어)

## 계층 구조 (빠름·비쌈·작음 → 느림·쌈·큼)
```
레지스터 → L1 캐시 → L2 캐시 → L3 캐시(공유) → 메인 메모리(DRAM) → 보조저장장치(SSD/HDD)
 <1ns      ~1ns       ~3-10ns    ~10-30ns        ~100ns             ~100us~
```

## 캐시 조직 3종
<figure>
<svg viewBox="0 0 800 320" role="img" aria-label="Direct-mapped, set-associative, fully-associative 캐시 조직 비교">
<defs><marker id="cm2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="130" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Direct-mapped</text>
<text x="130" y="40" text-anchor="middle" font-size="10" fill="var(--sub)">16 entry · 16 set × 1-way</text>
<rect x="60" y="54" width="140" height="28" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="130" y="72" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">memory block</text>
<path d="M130 82 V96 H170 V146" fill="none" stroke="var(--sub)" marker-end="url(#cm2)"/>
<rect x="44" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="66" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">0</text>
<rect x="88" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="110" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">1</text>
<rect x="132" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="154" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">2</text>
<rect x="176" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="198" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">3</text>
<rect x="44" y="138" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="66" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">4</text>
<rect x="88" y="138" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="110" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">5</text>
<rect x="132" y="138" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="154" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">6</text>
<rect x="176" y="138" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="198" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">7</text>
<rect x="44" y="164" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="66" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">8</text>
<rect x="88" y="164" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="110" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">9</text>
<rect x="132" y="164" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="154" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">10</text>
<rect x="176" y="164" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="198" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">11</text>
<rect x="44" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="66" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">12</text>
<rect x="88" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="110" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">13</text>
<rect x="132" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="154" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">14</text>
<rect x="176" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="198" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">15</text>
<text x="130" y="236" text-anchor="middle" font-size="10" fill="var(--sub)">1개 슬롯</text>
<text x="130" y="252" text-anchor="middle" font-size="10" fill="var(--sub)">인덱스가 한 entry로 고정</text>
<text x="400" y="24" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">4-way set-associative</text>
<text x="400" y="40" text-anchor="middle" font-size="10" fill="var(--sub)">16 entry · 4 set × 4-way</text>
<rect x="330" y="54" width="140" height="28" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="72" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">memory block</text>
<path d="M400 82 V96 H500 V177 H488" fill="none" stroke="var(--sub)" marker-end="url(#cm2)"/>
<rect x="312" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="334" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">0</text>
<rect x="356" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="378" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">1</text>
<rect x="400" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="422" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">2</text>
<rect x="444" y="112" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="466" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">3</text>
<rect x="312" y="138" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="334" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">4</text>
<rect x="356" y="138" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="378" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">5</text>
<rect x="400" y="138" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="422" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">6</text>
<rect x="444" y="138" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="466" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">7</text>
<rect x="312" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="334" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">8</text>
<rect x="356" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="378" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">9</text>
<rect x="400" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="422" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">10</text>
<rect x="444" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="466" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">11</text>
<rect x="312" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="334" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">12</text>
<rect x="356" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="378" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">13</text>
<rect x="400" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="422" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">14</text>
<rect x="444" y="190" width="44" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="466" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">15</text>
<rect x="308" y="160" width="184" height="34" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<text x="400" y="236" text-anchor="middle" font-size="10" fill="var(--sub)">4개 슬롯 · 한 set(Set 2 = 8~11)</text>
<text x="400" y="252" text-anchor="middle" font-size="10" fill="var(--sub)">block%16=6 → 6 mod 4=2 → Set 2</text>
<text x="670" y="24" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Fully-associative</text>
<text x="670" y="40" text-anchor="middle" font-size="10" fill="var(--sub)">16 entry · 1 set × 16-way</text>
<rect x="600" y="54" width="140" height="28" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="670" y="72" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">memory block</text>
<path d="M670 82 V96 H770 V164 H758" fill="none" stroke="var(--sub)" marker-end="url(#cm2)"/>
<rect x="582" y="112" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="604" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">0</text>
<rect x="626" y="112" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="648" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">1</text>
<rect x="670" y="112" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="692" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">2</text>
<rect x="714" y="112" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="736" y="129" text-anchor="middle" font-size="9" fill="var(--fg)">3</text>
<rect x="582" y="138" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="604" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">4</text>
<rect x="626" y="138" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="648" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">5</text>
<rect x="670" y="138" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="692" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">6</text>
<rect x="714" y="138" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="736" y="155" text-anchor="middle" font-size="9" fill="var(--fg)">7</text>
<rect x="582" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="604" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">8</text>
<rect x="626" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="648" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">9</text>
<rect x="670" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="692" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">10</text>
<rect x="714" y="164" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="736" y="181" text-anchor="middle" font-size="9" fill="var(--fg)">11</text>
<rect x="582" y="190" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="604" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">12</text>
<rect x="626" y="190" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="648" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">13</text>
<rect x="670" y="190" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="692" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">14</text>
<rect x="714" y="190" width="44" height="26" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="736" y="207" text-anchor="middle" font-size="9" fill="var(--fg)">15</text>
<rect x="578" y="108" width="184" height="112" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
<text x="670" y="236" text-anchor="middle" font-size="10" fill="var(--sub)">16개 슬롯 · 전체</text>
<text x="670" y="252" text-anchor="middle" font-size="10" fill="var(--sub)">태그 비교 후 어느 entry든 선택</text>
</svg>
<figcaption class="figcap">그림 — 16-entry 캐시에서 하나의 memory block이 갈 수 있는 슬롯 수를 direct-mapped(1), 4-way set-associative(4), fully-associative(16)로 비교</figcaption>
</figure>
<p style="font-size:var(--fs-2xs);color:var(--sub)">(모바일 등 좁은 화면에서는 다이어그램을 옆으로 스크롤해서 볼 것 — 3개를 나란히 비교해야 해서 축소하면 글자가 안 보인다)</p>

| 구조 | 매핑 규칙 | 충돌(conflict) | 검색 비용 | ★Hit Time |
|---|---|---|---|---|
| Direct-mapped | 인덱스 비트로 슬롯 1개 고정 | 잦음(같은 슬롯 경쟁) | 낮음(비교 1회) | **가장 짧음** — way-select MUX가 없어 태그비교·데이터읽기를 병렬 처리 |
| Fully associative | 아무 슬롯에나 | 없음(단, compulsory·capacity 미스는 그대로 발생 — "미스가 없다"는 뜻이 아니다) | 높음(전체 비교) | 가장 김 — N-way MUX 지연 |
| N-way set associative | 인덱스 비트로 세트 결정 → 그 세트 안 N곳 중 하나 | 중간 | 중간 | 중간 — way 수만큼 MUX 지연 |

direct-mapped의 핵심 장점은 비교 횟수가 적다는 것보다 **Hit Time(접근 지연) 자체가 가장 짧다는 것**이다 — 예: AMD Opteron
데이터캐시(2-way, 64KiB, 9비트 index로 512세트 선택)처럼 실제 구현에서도 associativity가 올라갈수록
way 선택 MUX 지연이 늘어 hit time이 길어진다(*CAQA 2.2 / COD 5.4, 그림 B.5*). associativity가 충돌
미스를 줄이는 대가로 hit time을 늘린다는 게 이 표의 진짜 트레이드오프.

세트 번호는 "주소 % 세트 수"처럼 나눗셈으로 구하는 것이 아니라 **주소 비트 중 정해진 구간(Index 필드)을 그대로 세트 번호로 쓰는 것**이다(2의 거듭제곱
크기라 모듈로가 곧 하위 비트 추출과 같아지긴 하지만, "% 세트수"라고 쓰면 오프셋 비트까지 나눗셈에 섞여
들어가는 것처럼 오해하기 쉽다). 또한 fully associative도 "용량 미스만"이 아니라 **첫 접근은 항상 미스
(compulsory)** — associativity와 무관하게 발생한다(*COD 5.4 / CAQA 2.2*).

실제 CPU는 대부분 4-way~16-way set associative를 쓴다 — 충돌 미스와 검색 비용의 절충.

## 주소 분해 (캐시 인덱싱)
<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="캐시 주소 분해와 인덱싱">
<defs><marker id="cm1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="40" y="20" font-size="11" font-weight="700" fill="var(--sub)">32비트 주소 예시: 0xABCDEA70</text>
<text x="40" y="35" font-size="10" fill="var(--sub)">상위 비트 → 하드웨어가 바라보는 태그·세트·라인 내부 위치</text>
<text x="220" y="50" text-anchor="middle" font-size="10" fill="var(--sub)">31 … 12</text>
<text x="520" y="50" text-anchor="middle" font-size="10" fill="var(--sub)">11 … 4</text>
<text x="700" y="50" text-anchor="middle" font-size="10" fill="var(--sub)">3 … 0</text>
<rect x="40" y="54" width="360" height="58" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<rect x="400" y="54" width="240" height="58" rx="5" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<rect x="640" y="54" width="120" height="58" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<line x1="400" y1="54" x2="400" y2="112" stroke="var(--line-2)" stroke-width="2"/>
<line x1="640" y1="54" x2="640" y2="112" stroke="var(--line-2)" stroke-width="2"/>
<text x="220" y="78" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Tag · 20비트</text>
<text x="220" y="97" text-anchor="middle" font-size="11" fill="var(--sub)">0xABCDE</text>
<text x="520" y="78" text-anchor="middle" font-size="13" font-weight="700" fill="var(--fg)">Index · 8비트</text>
<text x="520" y="97" text-anchor="middle" font-size="11" fill="var(--sub)">0xA7</text>
<text x="700" y="78" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Offset · 4비트</text>
<text x="700" y="97" text-anchor="middle" font-size="11" fill="var(--sub)">0x0</text>
<path d="M220 112 V156" fill="none" stroke="var(--sub)" marker-end="url(#cm1)"/>
<path d="M520 112 V156" fill="none" stroke="var(--accent)" marker-end="url(#cm1)"/>
<path d="M700 112 V156" fill="none" stroke="var(--sub)" marker-end="url(#cm1)"/>
<rect x="40" y="166" width="220" height="72" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="150" y="188" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Tag 비교</text>
<text x="150" y="208" text-anchor="middle" font-size="10" fill="var(--sub)">set 내부 각 way의 Tag와 비교</text>
<text x="150" y="224" text-anchor="middle" font-size="10" fill="var(--sub)">일치하면 hit</text>
<rect x="290" y="166" width="220" height="72" rx="6" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="400" y="188" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">캐시 세트 선택</text>
<text x="400" y="208" text-anchor="middle" font-size="10" fill="var(--sub)">Index 0xA7 → set[167]</text>
<text x="400" y="224" text-anchor="middle" font-size="10" fill="var(--sub)">해당 행을 하드웨어가 선택</text>
<rect x="540" y="166" width="220" height="72" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="650" y="188" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">라인 내부 선택</text>
<text x="650" y="208" text-anchor="middle" font-size="10" fill="var(--sub)">Offset 0x0 → 첫 바이트</text>
<text x="650" y="224" text-anchor="middle" font-size="10" fill="var(--sub)">16B 라인 예시</text>
<rect x="40" y="260" width="720" height="28" rx="5" fill="var(--accent-soft)"/>
<text x="400" y="278" text-anchor="middle" font-size="10" fill="var(--fg)">Index 비트는 해당 주소를 캐시 세트 번호로 직접 디코드한다</text>
</svg>
<figcaption class="figcap">그림 — 32비트 주소를 Tag·Index·Offset으로 나누고, Index 값 0xA7이 캐시의 set[167]을 선택하는 예시</figcaption>
</figure>

```
[ Tag | Index | Offset ]
```
- **Offset**: 캐시라인 내부 바이트 위치(라인 크기가 64B면 6비트)
- **Index**: 몇 번 세트인지 (set-associative/direct-mapped에서만 존재)
- **Tag**: 실제로 이 라인이 원하는 그 데이터가 맞는지 확인하는 나머지 비트

## 미스 3C 모델
3C는 일상어 설명이 아니라
**"동일 용량의 이상적인 Fully-Associative(LRU) 캐시"를 기준으로 한 상대적 정의**다.
- **Compulsory(강제, cold miss)**: 처음 접근이라 캐시에 아예 없던 경우 — associativity와 무관하게, 그 이상적 캐시에서도 발생.
- **Capacity(용량)**: **그 이상적(동일 용량 Fully-Associative) 캐시에서도 여전히 나는 미스** — 작업집합이 캐시 용량 자체보다 커서 어떤 배치 방식을 써도 못 피함.
- **Conflict(충돌)**: **실제(direct-mapped/set-associative) 캐시의 미스 중, 그 이상적 캐시의 미스를 뺀 나머지** — 배치 자유도가 부족해서 추가로 나는 미스(fully associative면 이 항목이 0).

## 쓰기 정책
<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="Write-back eviction 흐름">
<defs><marker id="cm3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="30" y="105" width="180" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="120" y="126" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">교체 후보 캐시 라인</text>
<text x="120" y="143" text-anchor="middle" font-size="10" fill="var(--sub)">eviction 발생</text>
<path d="M210 129 H235" fill="none" stroke="var(--sub)" marker-end="url(#cm3)"/>
<polygon points="300,82 365,129 300,176 235,129" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="300" y="125" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">dirty bit?</text>
<text x="300" y="142" text-anchor="middle" font-size="10" fill="var(--sub)">= 1인가?</text>
<path d="M300 82 V70 H430" fill="none" stroke="var(--sub)" marker-end="url(#cm3)"/>
<text x="365" y="64" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">dirty = 1</text>
<rect x="440" y="18" width="320" height="98" rx="6" fill="var(--accent-soft)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="600" y="34" text-anchor="middle" font-size="11.5" font-weight="700" fill="var(--fg)">write buffer로 즉시 이동 → 새 블록 바로 읽기 시작</text>
<rect x="455" y="46" width="84" height="26" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="497" y="63" text-anchor="middle" font-size="9.5" fill="var(--fg)">캐시 라인</text>
<path d="M545 59 H600" fill="none" stroke="var(--accent)" stroke-width="3" marker-end="url(#cm3)"/>
<rect x="605" y="46" width="80" height="26" rx="4" fill="var(--inset)" stroke="var(--mem)" stroke-width="1.5"/>
<text x="645" y="63" text-anchor="middle" font-size="9" fill="var(--fg)">write buffer</text>
<path d="M685 59 C710 59 710 90 685 90" fill="none" stroke="var(--sub)" stroke-width="1.3" stroke-dasharray="4 3" marker-end="url(#cm3)"/>
<rect x="605" y="80" width="84" height="24" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="647" y="96" text-anchor="middle" font-size="9" fill="var(--sub)">메모리(백그라운드)</text>
<text x="497" y="100" text-anchor="middle" font-size="8.5" fill="var(--sub)">새 블록 읽기와 병렬(직렬 대기 아님)</text>
<path d="M300 176 V190 H430" fill="none" stroke="var(--sub)" marker-end="url(#cm3)"/>
<text x="365" y="184" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">dirty = 0 (clean)</text>
<rect x="440" y="150" width="320" height="60" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="173" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">그냥 버림</text>
<text x="600" y="191" text-anchor="middle" font-size="10" fill="var(--sub)">메모리로 데이터 이동 없음</text>
<text x="600" y="205" text-anchor="middle" font-size="10" fill="var(--sub)">clean 라인 교체</text>
<path d="M760 67 H780 V228 H560" fill="none" stroke="var(--sub)"/>
<path d="M600 210 V228 H560" fill="none" stroke="var(--sub)"/>
<path d="M560 228 V242" fill="none" stroke="var(--sub)" marker-end="url(#cm3)"/>
<rect x="260" y="245" width="340" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="430" y="270" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">새 메모리 블록을 캐시에 적재</text>
</svg>
<figcaption class="figcap">그림 — Write-back eviction: dirty면 write buffer로 즉시 밀어넣고 새 블록 읽기를 바로 시작(메모리 기록은 백그라운드), clean이면 바로 버림 — 직렬 대기가 아니다</figcaption>
</figure>

- **Write-through**: 캐시와 메모리에 동시에 씀 — 단순하지만 메모리 트래픽 많음. 매 쓰기마다 메모리 지연을
  다 기다리면 느려지므로 실제로는 **write buffer**(쓰기를 큐에 담아두고 CPU는 바로 다음 명령어로 진행)를
  같이 둔다.
- **Write-back**: 캐시에만 쓰고 dirty bit 표시. 그 라인이 밀려날 때(eviction) **dirty bit이 켜져 있는
  경우에만** 메모리에 반영(write-back)하고, **clean이면 그냥 버린다**(메모리 트래픽 절약이 이 정책의
  핵심 이득인데 매번 쓴다고 하면 그 이득이 사라진다) — 대부분의 실제 CPU (*COD 5.3 / DDCA 8.3.4*).
  실제 구현은 메모리 쓰기가 끝날 때까지 기다렸다가 새 블록을
  채우는 **직렬 처리가 아니다** — dirty 블록을 **write buffer(victim buffer)**로 즉시 밀어넣어 그
  기록은 백그라운드로 넘기고, 새 블록 읽기는 그와 병렬로(critical word first 등으로) 바로 시작한다.
- **Write-allocate vs No-write-allocate**: write miss 시 그 라인을 캐시에 새로 채울지 여부. 보통
  write-back과 write-allocate를, write-through와 no-write-allocate를 짝짓는다(자주 쓰는 조합일 뿐 —
  캐시 채움 여부와 쓰기 전파 방식은 원래 독립적인 두 축이다).

## 교체 정책 (associative일 때)
세트가 꽉 찼을 때 어느 way를 내보낼지 고른다. 후보는 그 세트 안의 way(보통 4~16개)뿐이고, 매 미스마다 하드웨어가 나노초 안에 정해야 해서 세트당 상태 비트 수가 곧 비용이다.

| 정책 | 내보내는 라인 | 세트당 상태 비트 | 특징 |
|---|---|---|---|
| LRU | 가장 오래 안 쓴 라인 | way 순서 전체: ⌈log₂(N!)⌉ (8-way면 16비트) | 정확히 만드는 건 2~4-way 정도까지 |
| Tree-PLRU | 이진 트리 비트가 가리키는 쪽 | N − 1 (8-way면 7비트) | L1에서 흔하다. 접근할 때마다 경로의 비트를 그 반대쪽으로 돌린다 |
| Bit-PLRU (NRU) | 최근 사용 비트가 0인 첫 way | N | 모든 비트가 1이 되면 한꺼번에 지운다 |
| FIFO (라운드로빈) | 가장 먼저 들어온 라인 | log₂N (포인터 하나) | 재사용을 전혀 보지 않는다 |
| Random | 무작위 | 거의 없음 (LFSR 하나) | 특정 접근 패턴에서 최악이 되지 않는다 |
| RRIP (SRRIP·BRRIP·DRRIP) | 다시 쓰일 때까지 가장 멀다고 예측한 라인 | way당 2비트 | 한 번 훑고 지나가는 데이터에 강하다, 주로 LLC |

### 계산 예시 — 4-way Tree-PLRU가 LRU와 다른 답을 내는 경우
- 비트 3개: b0(왼쪽 쌍 {w0,w1} 대 오른쪽 쌍 {w2,w3}), b1(w0 대 w1), b2(w2 대 w3). 각 비트는 "다음에 내보낼 쪽"을 가리키고, 접근하면 그 경로의 비트를 접근한 쪽의 반대로 돌린다.
- 접근 순서 w0 → w1 → w2 → w3 → w0 뒤의 상태:
```
w0: b0=오른쪽  b1=w1
w1: b0=오른쪽  b1=w0
w2: b0=왼쪽              b2=w3
w3: b0=왼쪽              b2=w2
w0: b0=오른쪽  b1=w1     (b2=w2 그대로)
```
- 다음 미스의 희생자: b0=오른쪽 → b2=w2 → **w2**.
- 진짜 LRU 순서는 w0(최근) → w3 → w2 → w1(가장 오래)라서 LRU라면 **w1**을 내보낸다. 비트 3개(LRU는 5비트)로 줄인 대가로 가끔 두 번째로 오래된 라인을 고른다.

### 삽입 정책 — 새 라인을 어디에 넣는가
- LRU는 새 라인을 "가장 최근(MRU)" 자리에 넣는다. 한 번만 읽고 버리는 큰 배열을 훑으면 그 라인들이 세트를 다 밀어내고, 다시 쓸 라인이 쫓겨난다(scan·thrashing).
- **LIP / BIP / DIP**(Qureshi 외, ISCA 2007): 새 라인을 LRU 자리에 넣고(LIP), 가끔(예: 1/32)만 MRU에 넣는다(BIP). DIP는 일부 세트를 LRU로, 일부를 BIP로 돌려 미스가 적은 쪽을 나머지 세트에 쓴다(set dueling).
- **RRIP**(Jaleel 외, ISCA 2010): way마다 "다시 쓰일 때까지의 거리" 예측값 RRPV(0~3)를 둔다.
	- 새 라인은 2(먼 편)로 넣는다. hit하면 0으로 내린다.
	- 희생자는 3인 라인이다. 3이 없으면 세트의 모든 값을 1씩 올리고 다시 찾는다.
	- 한 번만 쓰인 라인은 0이 되지 못해 먼저 나간다. BRRIP는 새 라인을 대부분 3으로 넣고, DRRIP는 SRRIP와 BRRIP를 set dueling으로 고른다.
- **학습 기반**: Hawkeye(ISCA 2016)는 지난 접근에 OPT(Belady)를 거꾸로 적용해 "OPT라면 남겼을 라인"을 내는 PC를 학습한다. Mockingjay(HPCA 2022)가 그 후속이다.
- **우회(bypass)**: 아예 캐시에 넣지 않는다. x86의 non-temporal store(`MOVNT*`)는 캐시를 거치지 않고 write-combining 버퍼로 바로 메모리에 쓴다.

### 포함 정책 — 계층 사이에 같은 라인을 둘 것인가
| 방식 | 규칙 | 장점 | 비용 |
|---|---|---|---|
| Inclusive | L1·L2에 있는 라인은 L3에도 반드시 있다 | L3만 보면 코어들의 캐시 내용을 알 수 있어 coherence 검사가 쉽다 | L3에서 쫓겨나면 L1·L2에서도 지워야 한다(back-invalidation). 실효 용량 = L3 |
| Exclusive | 한 라인은 한 계층에만 있다 | 실효 용량 = 각 계층의 합 | L2에서 나간 라인을 L3로 옮기는 victim 트래픽 |
| NINE | 어느 쪽도 강제하지 않는다 | 둘 사이 절충 | coherence에 별도 snoop filter·디렉터리가 필요 |

- Intel 클라이언트 L3는 오래 inclusive였고, Skylake-SP 서버부터 non-inclusive로 바꿨다. AMD Zen의 L3는 L2에서 밀려난 라인을 받는 victim 캐시다.

## 성능 수식 — AMAT
```
AMAT = Hit Time + Miss Rate × Miss Penalty
```
멀티레벨 캐시는 각 레벨을 재귀적으로 적용: $\text{AMAT}_{L1} = \text{HitTime}_{L1} + \text{MissRate}_{L1} \times \text{AMAT}_{L2} \cdots$

## OS와의 접점 — 캐시는 정책, 페이지 교체는 그 확장판
캐시의 "미스율을 낮추는 문제"는 OS 가상메모리의 **페이지 교체 알고리즘**(LRU, Clock 등, [[05-03_Virtual_Memory_MMU_TLB]])과
구조적으로 동일한 문제다 — 다만 캐시는 하드웨어가 나노초 단위로 결정하고, 페이지 교체는 OS 커널이 소프트웨어로
결정한다(미스 페널티가 디스크 접근 수준이라 더 정교한 알고리즘을 쓸 여유가 있다). DCSS301(운영체제) 강의의
"캐싱(caching)" 슬라이드가 바로 이 일반 원리를 재사용한다.

## 더 깊이 — 이 위에 쌓이는 심화 노트
여기서 다룬 3C 모델·AMAT·write 정책은 "캐시 하나, 코어 하나" 기준이다. 실제 논문은 이 위에 다음을 얹는다:
- [[05-06_HBM]] — 이 노트의 "빠르고 작음 → 느리고 큼" 계층 자체를 대역폭 중심으로 재설계(TSV로 DRAM을 쌓아 핀 병목을 우회). AMAT의 Miss Penalty 항을 줄이는 게 아니라 애초에 그 항의 구조를 바꾸는 접근.
- [[05-07_PIM_NDP]] — 캐시 계층을 "거치는" 게 아니라 **메모리 안에서 연산해 계층 이동 자체를 생략**. 이 노트의 전제("연산은 캐시 밖에서, 데이터만 캐시로 옮긴다")가 깨지는 지점.
- [[12-02_RowHammer]] — Rowhammer류는 캐시 미스로 유도한 반복 DRAM 접근을 공격 표면으로 쓴다. 이 노트의 "미스가 왜 나는가"가 그대로 공격 벡터가 된다.
- [[09-03_CXL]] — 캐시 일관성(coherence)을 소켓 밖·랙 단위로 확장.
- [[05-02_Cache_Coherence]] — 이 노트는 단일 코어 관점이라 다루지 않은 멀티코어 일관성(MESI 등)의 다음 장. COSE321 강의자료(ARM 실제 구현 포함)로 대조·보강됨.

## 여기서 겹치는 과목
- COSE222(컴퓨터구조) — 캐시 설계·성능 계산이 핵심 챕터
- DCSS301(운영체제) — 캐싱을 페이지 교체·버퍼캐시로 일반화한 정책 레벨
- COSE321(컴퓨터시스템설계) — ARM 캐시 강의(Lec10)가 direct-mapped/set-associative/fully의 access
  time·hit rate·비용 트레이드오프를 ARM 구체 수치(1KB/64B라인 계산 예, comparator 개수, direct 1클럭 vs
  fully ~5클럭)로 다룬다.

## TODO(검증 필요)
- pseudo-LRU 실제 구현(트리 기반) 예시

## 출처
- Hennessy & Patterson, *Computer Architecture: A Quantitative Approach* 2.2, 부록 B(Review of Memory Hierarchy) 그림 B.3·B.5·B.8·B.9 — 세트 인덱스 계산, Hit Time 트레이드오프, 3C 모델, write buffer
- Patterson & Hennessy, *Computer Organization and Design* 5.3–5.4
- Harris & Harris, *Digital Design and Computer Architecture* 8.3
- Qureshi 외, "Adaptive Insertion Policies for High Performance Caching"(ISCA 2007) — LIP·BIP·DIP
- Jaleel 외, "High Performance Cache Replacement Using Re-Reference Interval Prediction (RRIP)"(ISCA 2010)
- COSE321 컴퓨터시스템설계 Lec10 ARM Caches
- 캐시 크기·비트 수 예시는 교육용으로 단순화했다.
