---
id: 05-12_Storage_Systems_RAID
title: 저장장치 — 스토리지 시스템 · RAID
type: concept
domain: [fundamentals]
status: draft
related: ["05-10_NAND_Flash", "05-13_SSD_File_Systems"]
source: ["COD RISC-V 2e §5.11", "CA:AQA Appendix D (Storage Systems)", "Study/CS/Computer_Architecture/_Books/ComputerOrgDesign_PattersonHennessy_RISCV/ComputerOrganizationDesign_RISCV_PattersonHennessy_2e.pdf", "Study/CS/Computer_Architecture/_Books/Computer Architecture - A Quantitative Approach/Computer Architecture_ A Quantitative Approach 6th Edition.pdf"]
---

# 저장장치 — 스토리지 시스템 · RAID

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 매체와 시스템의 구분

[[05-10_NAND_Flash]]는 셀·page program·block erase를 다룬다. 이 노트는 여러 장치를 묶었을 때 성능·고장·복구가 어떻게 바뀌는지를 다룬다. SSD의 FTL·쓰기 증폭은 [[05-13_SSD_File_Systems]]에서 이어진다. *COD 2e §5.11*

I/O 지연은 요청 하나의 완료시간, IOPS는 초당 요청 수, 대역폭은 초당 바이트다. 같은 IOPS도 요청 크기에 따라 대역폭이 달라진다. HDD는 탐색·회전·전송, SSD는 controller·flash·대기열·GC 등의 비용이 중요하다. 읽기/쓰기·순차/무작위·queue depth·tail latency를 함께 명시해야 한다.

## RAID의 배치와 고장 허용

동일 용량 $C$인 $N$개 디스크의 단순 모델이다. metadata·spare·포맷 비용은 제외한다. *CA:AQA 6e Appendix D* (PDF p.854)

| RAID | 배치 | 가용 용량 | 고장 허용 |
|---|---|---|---|
| 0 | striping | $NC$ | 없음 |
| 1 | 2개씩 mirroring | $NC/2$ | 각 mirror 쌍에서 1개 |
| 4 | 전용 parity 장치 | $(N-1)C$ | 임의 1개 |
| 5 | 분산 parity | $(N-1)C$ | 임의 1개 |
| 6 | 독립 parity 2종 | $(N-2)C$ | 임의 2개 |

RAID 1의 표는 짝수 개의 쌍 구성을 가정한다.

<figure>
<svg viewBox="0 0 760 230" role="img" aria-label="RAID 0·1·5의 디스크 배치 비교 — striping, mirroring, 분산 parity">
<text x="20" y="20" font-size="12" font-weight="700" fill="var(--fg)">RAID 0 — striping (고장 허용 없음)</text>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="30" width="80" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="60" y="51">D0</text>
  <rect x="104" y="30" width="80" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="144" y="51">D1</text>
  <rect x="188" y="30" width="80" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="228" y="51">D2</text>
  <rect x="272" y="30" width="80" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="312" y="51">D3</text>
</g>
<text x="400" y="51" font-size="9" fill="var(--sub)">용량 100% 활용, 디스크 1개만 죽어도 전체 손실</text>
<text x="20" y="92" font-size="12" font-weight="700" fill="var(--fg)">RAID 1 — mirroring (쌍마다 1개 허용)</text>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="102" width="80" height="34" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="60" y="123">D0</text>
  <rect x="104" y="102" width="80" height="34" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="144" y="123">D0 복사</text>
  <rect x="200" y="102" width="80" height="34" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="240" y="123">D1</text>
  <rect x="284" y="102" width="80" height="34" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="324" y="123">D1 복사</text>
</g>
<text x="440" y="123" font-size="9" fill="var(--sub)">용량 50%만 활용, 각 쌍에서 1개 고장은 버팀</text>
<text x="20" y="164" font-size="12" font-weight="700" fill="var(--fg)">RAID 5 — 분산 parity (임의 1개 허용)</text>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="20" y="174" width="80" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="60" y="195">D0</text>
  <rect x="104" y="174" width="80" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="144" y="195">D1</text>
  <rect x="188" y="174" width="80" height="34" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="228" y="195">D2</text>
  <rect x="272" y="174" width="80" height="34" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="312" y="195">P(0-2)</text>
</g>
<text x="440" y="195" font-size="9" fill="var(--sub)">parity 위치가 스트라이프마다 돌아가며 분산(병목 완화)</text>
</svg>
<figcaption class="figcap">그림 — RAID 0(스트라이핑, 무보호)·1(미러링, 50% 용량)·5(분산 parity, 임의 1개 고장 허용)의 디스크 배치 차이</figcaption>
</figure>

RAID 5는 parity 장치의 집중 병목을 분산하지만 parity 갱신 자체는 남는다. 작은 쓰기는 기존 데이터·parity를 읽고 둘을 갱신하는 read-modify-write가 필요할 수 있다. full-stripe write는 양상이 다르다. 전원 장애 때 데이터와 parity가 불일치하는 write hole에는 journal·보호된 cache 등 별도 대책이 필요하다.

## 신뢰성·가용성·복구

정상/복구 상태가 반복되는 단순 모델에서

$$A=\frac{MTTF}{MTTF+MTTR}$$

MTTF는 고장까지 평균 시간, MTTR은 복구까지 평균 시간이다. 계산 예로 1000시간과 1시간이면 가용성은 약 99.9001%다. 이는 데이터 손실 확률이나 최악 중단시간을 직접 뜻하지 않는다.

독립·일정 고장률 $\lambda$를 가정한 직렬 시스템의 MTTF는 $1/(N\lambda)$다. 실제 배열에는 공통 전원·펌웨어·동일 배치 결함 등 상관 고장이 있다. rebuild 중 부하·추가 장애·읽기 불능도 고려해야 한다. RAID는 장치 고장 대응이며 오삭제·랜섬웨어·재해를 위한 백업을 대신하지 않는다.

## TODO(검증 필요)

- RAID 5의 작은 쓰기와 full-stripe write를 I/O 횟수로 추적한다.
- 실제 배열의 고장 분포·rebuild 시간·보호 cache 조건을 확인하기 전에는 위 단순 가용성 식으로 내구성을 추정하지 않는다.
