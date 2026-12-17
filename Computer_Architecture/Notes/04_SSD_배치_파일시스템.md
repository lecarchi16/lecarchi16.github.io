---
id: 04_SSD_배치_파일시스템
title: SSD 배치 · 파일 시스템
type: concept
domain: [memory]
status: draft
related: ["04_NAND_Flash", "기초_저장장치_스토리지시스템"]
source: ["04_Memory.md 계보6", "Study/CS/Computer_Architecture/_Papers/maps/04_Memory.md", "https://www.usenix.org/conference/fast26/presentation/song", "Study/CS/Computer_Architecture/_Papers/pdfs/2026_Song_Characterizing_Emulating_FDP.pdf"]
---

# SSD 배치 · 파일 시스템

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 논리 블록과 실제 flash 위치

host는 LBA 단위의 block device를 보지만 NAND는 page program·block erase 제약이 있다. FTL은 논리–물리 mapping·out-of-place update·garbage collection(GC)·wear leveling을 수행한다. 덮어쓴 데이터의 이전 page는 무효가 되고, GC는 block 안의 살아 있는 page를 옮긴 뒤 erase한다. [[04_NAND_Flash]], [Memory 계보 6](/arch/papers/04_Memory).

## 쓰기 증폭과 배치

$$WAF=\frac{\text{NAND에 기록한 byte}}{\text{host가 기록한 byte}}$$

분자에 GC·metadata 등을 어디까지 넣었는지, host 기준이 장치 입력인지 응용 입력인지 명시한다. 파일시스템 journal·copy-on-write까지 포함한 전체 증폭은 장치 내부 WAF와 다르다. 계산 예로 host 100 GB, NAND 250 GB이면 WAF=2.5다.

<figure>
<svg viewBox="0 0 700 170" role="img" aria-label="덮어쓴 page가 무효화되고, GC가 살아있는 page만 새 block으로 옮긴 뒤 옛 block을 erase하는 과정">
<text x="20" y="18" font-size="11" font-weight="700" fill="var(--fg)">덮어쓰기 전 block (모두 유효)</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="28" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="50" y="47">P0</text>
  <rect x="84" y="28" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="114" y="47">P1</text>
  <rect x="148" y="28" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="178" y="47">P2</text>
  <rect x="212" y="28" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="242" y="47">P3</text>
</g>
<text x="20" y="90" font-size="11" font-weight="700" fill="var(--fg)">P1 덮어씀 → 새 위치에 쓰고 옛 P1은 무효</text>
<g font-size="8.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="100" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="50" y="119">P0</text>
  <rect x="84" y="100" width="60" height="30" fill="var(--sub)" fill-opacity="0.15" stroke="var(--sub)" stroke-dasharray="3 3"/><text x="114" y="119">무효</text>
  <rect x="148" y="100" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="178" y="119">P2</text>
  <rect x="212" y="100" width="60" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="242" y="119">P3</text>
</g>
<path d="M280 115 H330" stroke="var(--sub)" stroke-width="1.3"/>
<text x="305" y="107" text-anchor="middle" font-size="8" fill="var(--sub)">GC</text>
<rect x="330" y="100" width="180" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="420" y="119" text-anchor="middle" font-size="8.5" fill="var(--fg)">살아있는 P0,P2,P3만 새 block으로 복사</text>
<text x="200" y="155" text-anchor="middle" font-size="8.5" fill="var(--sub)">복사 뒤 옛 block 전체를 erase — 이 "복사한 양"이 host가 쓴 양보다 많아지면 WAF가 커진다</text>
</svg>
<figcaption class="figcap">그림 — 덮어쓰기는 옛 page를 무효로만 표시하고(지우지 않음), GC가 나중에 살아있는 page만 추려 새 block으로 옮긴 뒤에야 옛 block을 erase한다</figcaption>
</figure>

수명이 짧은 데이터와 오래 유지되는 데이터를 같은 erase block에 섞으면, 짧은 데이터가 무효화될 때 긴 데이터를 반복 복사할 수 있다. hot/cold·객체 수명별 배치는 이 복사를 줄이는 방향이다. 그러나 수명 예측이 틀리거나 작은 그룹을 과도하게 분리하면 공간 활용·병렬성이 나빠질 수 있다.

## 파일시스템과 host의 역할

파일시스템은 논리 배치·journal·정렬·write batching·삭제 통지를 관리한다. TRIM/discard는 더 이상 필요 없는 LBA를 장치에 알려 GC가 보존할 양을 줄일 수 있게 한다. 즉시 물리 erase나 보안 삭제를 보장하는 명령으로 이해하지 않는다. overprovisioning·여유 공간·queue depth도 지속 성능에 영향을 준다.

ZNS는 host가 zone의 순차 쓰기·reset 제약을 관리하는 인터페이스다. FDP는 일반 block 쓰기에 placement 정보를 제공해 장치 내부 배치를 유도하는 다른 방식이다. 두 방식을 같은 “host가 물리 주소를 직접 선택”하는 모델로 설명하면 안 된다.

## FDP를 관찰하는 사례

[WARP](/arch/papers/doc/Reading_List_By_Domain#paper-2dad933f5f541014)는 FDP 장치의 reclaim unit handle과 객체 수명·GC의 관계를 분석하고 에뮬레이션한다. 배치 표식과 수명이 맞으면 이득이 날 수 있지만 오분류·자원 간섭에 따라 결과가 달라진다. [FAST 2026 원문 안내](https://www.usenix.org/conference/fast26/presentation/song).

[[기초_저장장치_스토리지시스템]]의 RAID는 장치 위의 배열 구성이고, 이 노트는 파일시스템–FTL 경계다. 평가에는 preconditioning·steady state·쓰기량·tail latency·장치 사용률을 함께 적는다.

## TODO(검증 필요)

- 실제 SSD에서 SMART/telemetry가 보고하는 host/NAND 쓰기 단위와 WAF 계산 범위를 확인한다.
- FDP의 placement별 isolation·오분류 효과는 WARP와 실제 장치를 구분해 비교한다.
