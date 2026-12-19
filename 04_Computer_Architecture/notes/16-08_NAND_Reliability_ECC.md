---
id: 16-08_NAND_Reliability_ECC
title: NAND 신뢰성 — 오류 원인 · ECC · read-retry · refresh
type: concept
domain: [storage]
status: draft
related: ["05-10_NAND_Flash", "16-01_SSD_Organization", "16-02_Advanced_NAND_Commands", "16-03_FTL_Address_Translation_GC", "16-07_Wear_Leveling", "16-09_Cross_Layer_NVMe", "12-02_RowHammer"]
source: ["Study/CS/Computer_Architecture/_ChipStandards/_whitepapers/NAND_Flash/Cai-Mutlu_Flash-SSD-Errors-Mitigation-Recovery_ProcIEEE.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/pns_modern_storage_systems_spring2026_m9_flash_memory_ssds.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L20_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_ComputerArchitecture_Fall2026/해설_KR/L21_해설.md", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/flash-correct-and-refresh_iccd12.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/Reducing-SSD-Read-Latency-by-Optimizing-Read-Retry_asplos21.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/3D-NAND-flash-lifetime-early-retention-loss-and-process-variation_sigmetrics18_pomacs18-twocolumn.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/flash-memory-failures-in-the-field-at-facebook_sigmetrics15.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/fast16-papers-schroeder.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/flash-read-disturb-errors_dsn15.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/flash-memory-data-retention_hpca15.pdf", "Study/CS/Computer_Architecture/_Courses/ComputerArchitecture/ETH_Mutlu_Arch/ETH_PnS_ModernSSDs_S2026/slides/flash-programming-interference_iccd13.pdf"]
---

# NAND 신뢰성 — 오류 원인 · ECC · read-retry · refresh
NAND flash는 원래 "많이 틀리는" 매체다. 셀의 threshold voltage(Vth) 분포가 움직이고 넓어져 이웃 상태와 겹치는 것이 모든 오류의 공통 형태이고, SSD 컨트롤러는 ECC·read-retry·refresh로 이 겹침을 흡수한다.

## 오류는 Vth 분포가 겹쳐서 생긴다

셀 구조·program·erase 동작은 [[05-10_NAND_Flash]]에 있다. 여기서는 "값이 어떻게 틀리는가"만 본다.

- **값 = Vth 구간.** floating gate(또는 charge trap)에 갇힌 전자량이 Vth를 정하고, Vth가 어느 구간에 있느냐로 비트 값을 정한다.
	- SLC는 2개 상태(ER, P1), MLC는 4개(ER·P1·P2·P3), TLC는 8개(ER·P1~P7)다.
	- 이웃 상태의 비트 값은 Hamming distance 1로 배치한다(예: MLC ER=11, P1=01, P2=00, P3=10). 한 칸 밀려도 비트 하나만 틀리게 하려는 배치다.
- **분포인 이유.** 같은 상태로 program해도 program 동작마다, 셀마다 편차가 있어 Vth가 한 점이 아니라 확률분포로 퍼진다.
- **read reference voltage.** 이웃 상태 분포 사이 경계 전압(MLC의 Va·Vb·Vc)을 control gate에 걸어 셀이 켜지는지 본다.
	- MLC LSB page는 Vb 하나, MSB page는 Va와 Vc 두 번 감지한다.
	- TLC는 LSB 1개, CSB 2개, MSB 4개의 기준 전압이 필요하다.
	- 감지하지 않는 같은 bitline의 다른 셀에는 pass-through voltage(Vpass)를 걸어 무조건 켠다. 이 Vpass가 뒤의 read disturb 원인이다.
- **오류의 공통 형태.** 시간·동작에 따라 분포가 **이동(shift)**하고 **넓어지면(widen)** 꼬리가 이웃 구간으로 넘어간다. 고정된 기준 전압으로 읽으면 넘어간 셀이 raw bit error가 된다.
- **RBER**(raw bit error rate)는 ECC 전 오류 비트 비율, **UBER**(uncorrectable bit error rate)는 ECC 후에도 남는 오류 비율이다.

<figure>
<svg viewBox="0 0 800 290" role="img" aria-label="MLC 네 상태 ER·P1·P2·P3의 Vth 분포. 프로그램 직후 실선 분포와 retention 뒤 이동·확대된 점선 분포, 기준 전압 Va·Vb·Vc와 골짜기로 옮긴 Vopt, Vc로 읽을 때 P2로 오판되는 P3 셀 음영">
<defs><marker id="rel1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--accent)"/></marker></defs>
<polygon points="510,230 520,228.6 530,223.7 540,214.5 550,199.8 560,179.6 560,230" fill="var(--accent-soft)" stroke="none"/>
<path d="M60 230 H770 M60 230 V70" fill="none" stroke="var(--sub)"/>
<g fill="none" stroke="var(--sub)" stroke-dasharray="3 3">
  <path d="M235 72 V230 M400 72 V230 M560 72 V230"/>
</g>
<path d="M519 72 V230" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
<g fill="none" stroke="var(--accent)" stroke-width="1.8">
  <path d="M85 230 C118 230 120.75 110 140 110 C159.25 110 162 230 195 230"/>
  <path d="M275 230 C302 230 304.25 110 320 110 C335.75 110 338 230 365 230"/>
  <path d="M435 230 C462 230 464.25 110 480 110 C495.75 110 498 230 525 230"/>
  <path d="M595 230 C622 230 624.25 110 640 110 C655.75 110 658 230 685 230"/>
</g>
<g fill="none" stroke="var(--mem)" stroke-width="1.6" stroke-dasharray="5 4">
  <path d="M80 230 C122 230 125.5 130 150 130 C174.5 130 178 230 220 230"/>
  <path d="M240 230 C279 230 282.25 135 305 135 C327.75 135 331 230 370 230"/>
  <path d="M383 230 C426.2 230 429.8 138 455 138 C480.2 138 483.8 230 527 230"/>
  <path d="M510 230 C558 230 562 140 590 140 C618 140 622 230 670 230"/>
</g>
<path d="M554 66 H527" fill="none" stroke="var(--accent)" marker-end="url(#rel1)"/>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <text x="235" y="60">Va</text><text x="400" y="60">Vb</text><text x="560" y="60">Vc</text>
  <text x="519" y="60" fill="var(--accent)" font-weight="700">Vopt</text>
  <text x="140" y="100">ER 11</text><text x="320" y="100">P1 01</text><text x="480" y="100">P2 00</text><text x="640" y="100">P3 10</text>
  <text x="36" y="150" fill="var(--sub)">셀 수</text>
</g>
<path d="M620 26 H650" stroke="var(--accent)" stroke-width="1.8"/>
<path d="M620 44 H650" stroke="var(--mem)" stroke-width="1.6" stroke-dasharray="5 4"/>
<g font-size="10" fill="var(--fg)"><text x="656" y="30">프로그램 직후</text><text x="656" y="48">retention 뒤</text></g>
<text x="770" y="248" font-size="10" text-anchor="end" fill="var(--sub)">Vth →</text>
<text x="535" y="248" font-size="9" text-anchor="middle" fill="var(--sub)">음영: Vc로 읽으면 P2로 오판되는 P3 셀</text>
<text x="400" y="274" font-size="11" text-anchor="middle" fill="var(--fg)">분포가 이동·확대되면 고정 기준 전압이 틀린다 → 골짜기(Vopt)로 옮겨 읽는 것이 read-retry</text>
</svg>
<figcaption class="figcap">그림 — MLC Vth 분포. retention 뒤 높은 상태는 왼쪽으로, ER은 오른쪽으로 움직이며 넓어지고, 고정된 Vc는 P3 꼬리를 P2로 잘못 읽는다(모양은 개념 예시).</figcaption>
</figure>

## 오류의 일생 — 한 P/E cycle 안에서 쌓인다

block은 erase → page 순서대로 program → 보관·read 반복 → 다시 erase의 주기(P/E cycle)를 돈다. 각 단계가 서로 다른 오류를 만들고, cycle이 늘수록 모든 오류가 커진다.

- **P/E 내구성의 세대 변화(평면 NAND).** 5x-nm MLC는 block당 약 10,000 P/E cycle을 견뎠지만, 1x-nm MLC는 약 3,000, 1x-nm TLC는 약 1,000에 그친다.
- **block이 닳았다(worn out)**는 기준은 "제조사가 보장한 최소 retention 기간 동안 데이터 손실을 피할 수 없게 된 상태"다. 수명은 ECC 한계와 retention 요구가 함께 정한다.
- 수명 계산(DWPD·TBW)은 [[16-07_Wear_Leveling]]에서 다룬다.

<figure>
<svg viewBox="0 0 800 330" role="img" aria-label="P/E cycle 안의 네 단계(erase, program, 보관, read)마다 생기는 오류와 주 완화 기법, 그리고 공통 안전망 read-retry·LDPC soft decoding·superpage parity·복구">
<defs><marker id="rel2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<g font-size="10" letter-spacing="1" font-weight="700" fill="var(--sub)">
  <text x="16" y="30">동작 단계</text><text x="16" y="108">생기는 오류</text><text x="16" y="212">주 완화 기법</text>
</g>
<g fill="var(--card)" stroke="var(--line-2)">
  <rect x="16" y="38" width="177" height="40" rx="5"/><rect x="213" y="38" width="177" height="40" rx="5"/>
  <rect x="410" y="38" width="177" height="40" rx="5"/><rect x="607" y="38" width="177" height="40" rx="5"/>
</g>
<g font-size="11" font-weight="700" text-anchor="middle" fill="var(--fg)">
  <text x="104.5" y="63">erase (block 단위)</text><text x="301.5" y="63">program (ISPP)</text>
  <text x="498.5" y="63">보관 (시간 경과)</text><text x="695.5" y="63">read 반복</text>
</g>
<g fill="none" stroke="var(--sub)">
  <path d="M193 58 H211" marker-end="url(#rel2)"/><path d="M390 58 H408" marker-end="url(#rel2)"/><path d="M587 58 H605" marker-end="url(#rel2)"/>
  <path d="M104.5 80 V112" marker-end="url(#rel2)"/><path d="M301.5 80 V112" marker-end="url(#rel2)"/>
  <path d="M498.5 80 V112" marker-end="url(#rel2)"/><path d="M695.5 80 V112" marker-end="url(#rel2)"/>
  <path d="M104.5 196 V216" marker-end="url(#rel2)"/><path d="M301.5 196 V216" marker-end="url(#rel2)"/>
  <path d="M498.5 196 V216" marker-end="url(#rel2)"/><path d="M695.5 196 V216" marker-end="url(#rel2)"/>
</g>
<g fill="var(--cmp)" fill-opacity="0.18" stroke="var(--cmp)">
  <rect x="16" y="116" width="177" height="78" rx="5"/><rect x="213" y="116" width="177" height="78" rx="5"/>
  <rect x="410" y="116" width="177" height="78" rx="5"/><rect x="607" y="116" width="177" height="78" rx="5"/>
</g>
<g text-anchor="middle">
  <g font-size="11" font-weight="700" fill="var(--fg)">
    <text x="104.5" y="136">P/E cycling 오류</text><text x="301.5" y="136">program 오류 · 간섭</text>
    <text x="498.5" y="136">retention 오류</text><text x="695.5" y="136">read disturb 오류</text>
  </g>
  <g font-size="9" fill="var(--sub)">
    <text x="104.5" y="153">산화막에 전자 포획</text><text x="104.5" y="169">분포 오른쪽 이동·확대</text><text x="104.5" y="185">다른 모든 오류를 키움</text>
    <text x="301.5" y="153">중간 단계 값 오판</text><text x="301.5" y="169">윗 wordline program이</text><text x="301.5" y="185">결합으로 Vth를 올림</text>
    <text x="498.5" y="153">전하 누설, 가장 지배적</text><text x="498.5" y="169">높은 상태가 왼쪽으로</text><text x="498.5" y="185">3D: 수 시간 안 급증</text>
    <text x="695.5" y="153">Vpass가 약한 program</text><text x="695.5" y="169">ER·P1이 가장 취약</text><text x="695.5" y="185">분포 오른쪽 이동</text>
  </g>
</g>
<g fill="var(--inset)" stroke="var(--accent)">
  <rect x="16" y="220" width="177" height="58" rx="5"/><rect x="213" y="220" width="177" height="58" rx="5"/>
  <rect x="410" y="220" width="177" height="58" rx="5"/><rect x="607" y="220" width="177" height="58" rx="5"/>
</g>
<g text-anchor="middle">
  <g font-size="10" fill="var(--fg)">
    <text x="104.5" y="244">wear leveling</text><text x="301.5" y="244">two-step · shadow 순서</text>
    <text x="498.5" y="244">refresh (FCR)</text><text x="695.5" y="244">read reclaim</text>
  </g>
  <g font-size="9" fill="var(--sub)">
    <text x="104.5" y="262">수명 상한 = ECC 한계</text><text x="301.5" y="262">NAC(이웃 값 보고 재판독)</text>
    <text x="498.5" y="262">Vopt 추적 read(ROR)</text><text x="695.5" y="262">Vpass 조정</text>
  </g>
</g>
<rect x="16" y="290" width="768" height="28" rx="5" fill="var(--accent-soft)"/>
<text x="400" y="308" font-size="10" text-anchor="middle" fill="var(--fg)">공통 안전망: read-retry → LDPC soft decoding → superpage parity → RFR·RDR 복구</text>
</svg>
<figcaption class="figcap">그림 — 오류 원인 지도. P/E cycle의 각 단계가 만드는 오류와 그 오류를 겨냥한 완화 기법, 그리고 모든 오류에 공통으로 걸리는 정정·복구 단계.</figcaption>
</figure>

## 오류 종류별 원리 · 특징 · 완화

### P/E cycling 오류 (wearout)
- **원리.** program·erase의 고전압 스트레스가 반복되면 tunnel oxide에 전자가 갇혀 산화막 품질이 떨어진다.
- **특징.** 같은 ISPP 조건이면 닳은 셀에 전자가 더 쉽게 들어가 분포가 **오른쪽으로 이동**한다.
	- 공정·마모 편차 때문에 분포가 **넓어진다**. 이동량은 ER·P1 같은 낮은 상태가 P7보다 크다.
	- 측정은 program 직후 바로 읽어 retention·read disturb를 뺀 조건이다(TLC, 0 → 3,000 P/E 비교).
- **완화.** wear leveling으로 마모를 고르게 퍼뜨리고([[16-07_Wear_Leveling]]), ECC가 감당하는 RBER에 닿는 P/E 수를 수명 상한으로 잡는다.

### program 오류
- **원리.** MLC two-step programming과 TLC foggy-fine programming은 중간 단계 값을 다시 읽어 최종 상태를 정한다. 이 중간 값이 틀리면 틀린 값으로 program된다.
	- 중간 값 읽기는 flash 칩 안에서 일어나 컨트롤러의 ECC를 거치지 않는다.
	- copyback(칩 안에서 page 복사)도 같은 이유로 오류를 옮긴다([[16-02_Advanced_NAND_Commands]]).
- **특징.** MSB 단계는 Vth를 올리기만 하므로 오류는 낮은 상태 → 높은 상태 방향(ER→P3, P1→P2)으로 몰린다.
	- 부분 program된 셀은 Vth가 Vpass의 절반 이하라 read disturb에도 더 약하다.
	- TLC는 중간 값을 SLC buffer에 두고 읽으므로 MLC보다 program 오류에 덜 취약하다.
- **완화.** 원인이 ECC를 거치지 않는 칩 안 재판독이므로, copyback 대신 컨트롤러에서 ECC로 고친 값을 다시 쓰면 그 경로는 막힌다. 대가는 채널 전송과 ECC 시간이다.

### cell-to-cell program interference
- **원리.** 이웃 셀을 program해 Vth가 오르면 기생 커패시턴스 결합으로 피해 셀(victim)의 Vth도 같이 오른다.
	- 피해량은 이웃의 Vth 변화량의 선형 결합으로 잘 맞는다.

$$\Delta V_{victim} = \sum_X K_X \, \Delta V_X$$

- **특징.** 결합 계수 $K_X$는 wordline 방향 이웃이 가장 크고, 공정이 작아질수록 커진다.

| 공정 | wordline 이웃 | bitline 이웃 | 대각 이웃 |
|---|---|---|---|
| 2y-nm | 0.060 | 0.032 | 0.012 |
| 1x-nm | 0.110 | 0.055 | 0.020 |

- **program 순서가 이웃을 줄인다.** all-bitline NAND는 한 wordline의 셀을 동시에 program하고 wordline을 아래에서 위로 채운다.
	- 그래서 완전히 program된 셀을 흔드는 것은 사실상 **바로 위 wordline**(wordline 이웃 1개 + 대각 이웃 2개)뿐이다.
- **계산 예 — 한 번에 program할 때와 두 단계로 나눌 때.** Vth 단위는 서베이가 쓰는 정규화 눈금(0~512)이다.
	- 예: 위 wordline 셀 3개가 ER에서 높은 상태로 가며 $\Delta V = 300$씩 오른다고 하자(one-shot programming).
	- 1x-nm: $0.110 \times 300 + 2 \times 0.020 \times 300 = 33 + 12 = 45$.
	- 2y-nm: $0.060 \times 300 + 2 \times 0.012 \times 300 = 18 + 7.2 = 25.2$.
	- TLC 8상태가 0~512를 나눠 쓰면 상태 하나의 폭은 대략 $512/8 = 64$다(예). 45는 그 폭의 70%라 한 칸을 넘기 쉽다.
	- two-step: 위 wordline의 LSB 단계는 피해 셀의 MSB 단계보다 먼저 끝난다. 피해 셀이 완성된 뒤 받는 것은 위 wordline MSB 단계뿐이고, 그 몫이 $\Delta V = 100$이라면(예) 1x-nm에서 $0.11 \times 100 + 2 \times 0.02 \times 100 = 15$로 줄어든다.
- **완화.** two-step·shadow program sequencing(LSB·MSB program 순서를 엇갈려 마지막 이웃 영향을 줄임), 이웃 셀 값을 읽고 기준 전압을 바꿔 다시 읽는 neighbor-cell assisted correction(NAC).
	- 이웃 값과 피해량의 관계를 모델로 만들어 기준 전압을 조정하면 RBER가 64% 줄고 수명이 30% 늘어난다(program interference 특성화 논문의 평가).

### retention 오류
- **원리.** 저장 뒤 시간이 지나며 전하가 샌다. 실측 연구에서 flash 오류 중 **가장 지배적인** 원천이다.
	- 1x-nm MLC 셀에 저장된 전자는 약 100개라 전자 몇 개만 잃어도 상태가 바뀔 수 있다.
	- P/E 스트레스로 산화막에 갇힌 전하가 trap-assisted tunneling(TAT)을 일으켜 SILC(stress-induced leakage current)를 키운다.
	- 갇혔던 전하가 저절로 빠지는 detrapping은 Vth를 양쪽으로 흔든다.
- **특징(실측, TLC 1일·1개월·1년 보관).**
	- 높은 상태는 왼쪽(낮은 전압)으로, 낮은 상태는 오른쪽으로 이동한다. 낮은 상태에서는 TAT가 약하고 대신 양전하(hole)가 빠지기 때문이다.
	- 보관이 길수록 분포가 넓어진다.
	- 높은 상태일수록 내부 전기장이 강해 더 많이 이동한다.
	- 같은 보관 기간이라도 P/E가 많고 온도가 높을수록 오류가 많다.
	- 오류는 대부분 한 칸 아래 상태로의 이동이다. 강의 측정에서 MLC는 00→01, 01→10 전이가 가장 많았다.
- **완화.** 주기적 refresh(아래 절), 보관 시간에 맞춘 기준 전압 추적, ECC 실패 뒤 누설 속도 차이를 이용한 복구(RFR).

### read disturb 오류
- **원리.** read할 때 같은 block의 읽지 않는 wordline에 Vpass(예: +6 V)를 건다. program 전압(예: +15 V)보다 낮지만 약한 program 효과가 생겨 Vth가 조금씩 오른다.
- **특징.** 낮은 상태일수록 $V_{pass} - V_{th}$가 커서 터널 전류가 강하다. 그래서 ER·P1이 가장 많이 움직인다.
	- 공정 편차로 셀마다 취약도가 다르다. 취약한 셀은 ER 분포 오른쪽 꼬리로, 강한 셀은 P1 왼쪽 꼬리로 모인다.
	- P7 같은 최상위 상태의 왼쪽 꼬리는 오히려 내려간다.
	- 허용 read 수는 세대마다 줄었다. SLC는 block당 평균 100만 번, 1세대 MLC는 10만 번 뒤에 read disturb 오류가 예상됐지만, 최근 MLC는 2만 번 만에도 나타난다.
- **계산 예 — read reclaim 비용.**
	- 예: block = 576 page × 16 KiB = 9 MiB, 허용 read 수 20,000회, 이 block의 hot data를 초당 1,000번 읽는다.
	- 20,000 / 1,000 = 20 s마다 block 전체를 새 block으로 옮겨야 한다.
	- 하루 $86{,}400 / 20 = 4{,}320$회 × 9 MiB ≈ 38 GiB를 추가로 쓴다. 512 GiB SSD라면 0.074 DWPD가 read 때문에 생긴다.
- **완화.** read 횟수가 문턱을 넘은 block을 옮기는 read reclaim, block별로 Vpass를 낮추는 조정, 취약 셀 판별로 복구하는 RDR.
	- Vpass 조정은 실제 workload trace 평가에서 내구성을 평균 21% 늘렸고, RDR은 RBER를 36% 줄였다(read disturb 특성화 논문의 평가).

### 3D NAND 특유의 오류
- **구조 차이.** 대부분의 3D NAND는 floating gate 대신 절연체에 전하를 가두는 charge trap 셀을 쓴다. 24~96층을 쌓는 대신 공정은 30~50 nm로 평면(10~15 nm)보다 크다.
- **줄어든 것.** 셀이 커서 cell-to-cell interference와 read disturb는 약하다. 제조사는 3D NAND에서 one-shot programming으로 돌아갔고, 내구성(최대 P/E)은 한 자릿수 이상 늘었다.
- **새로 생긴 세 가지(실측).**
	- **early retention loss**: program 뒤 수 시간 안에 retention 오류가 빠르게 늘고, 그 뒤에는 천천히 는다. 3D NAND block의 retention 오류율은 program 뒤 약 3시간 안에 한 자릿수 커졌다.
	- **layer-to-layer process variation**: 층마다 평균 오류율이 다르다. 가운데 층의 RBER가 맨 위층의 6배까지 됐다.
	- **retention interference**: 세로로 이웃한 셀이 높은 상태(전하가 많음)일수록 피해 셀의 누설이 느리다.
- **완화.** 층별로 기준 전압을 따로 맞추는 LaVAR, 층 편차를 고려해 RAID 묶음을 짜는 LI-RAID, 데이터 나이에 맞춰 기준 전압을 바꾸는 ReMAR, 이웃 값으로 다시 읽는 ReNAC(대표 연구 절).

### 오류 요약표

| 오류 | 원인 | 분포 변화 | 주 완화 |
|---|---|---|---|
| P/E cycling | 산화막 전자 포획 | 오른쪽 이동·확대 | wear leveling, 수명 상한 |
| program | 중간 단계 값 오판 | 낮은 → 높은 상태로 오기록 | 컨트롤러 경유 복사 |
| cell-to-cell interference | 이웃 program의 결합 | 오른쪽 이동 | 프로그램 순서, NAC |
| retention | 전하 누설(TAT·detrapping) | 높은 상태 왼쪽, 확대 | refresh, Vopt 추적 |
| read disturb | Vpass의 약한 program | 낮은 상태 오른쪽 | read reclaim, Vpass 조정 |
| 3D early retention loss | charge trap 빠른 초기 누설 | 수 시간 안 왼쪽 이동 | 나이 기반 read(ReMAR) |
| 3D 층 편차 | 층별 공정 차이 | 층마다 다른 RBER | 층별 기준 전압(LaVAR) |

## ECC — codeword · 정정 능력 t · coding rate

컨트롤러는 host page를 여러 chunk로 나누고 chunk마다 parity를 붙여 **codeword**를 만든다. coding rate = chunk 크기 / codeword 크기이며, rate가 높을수록 공간은 아끼지만 보호가 약하다.

- **정정 능력 t.** codeword 하나에서 고칠 수 있는 최대 오류 비트 수다. 알고리즘(BCH·LDPC), codeword 길이, coding rate가 함께 정한다.
- **보조 장치.** ECC가 "다 고쳤다"고 잘못 판단할 때를 잡으려고 codeword에 CRC를 함께 넣는다.
	- 쓰기 전 scrambler(LFSR, 논리 주소를 seed로)로 0과 1의 비율을 고르게 만든다. 데이터 패턴에 따른 오류를 줄이고, 뒤의 disparity 기반 기준 전압 탐색을 가능하게 한다.
- **요구 수준.** 컨트롤러 ECC는 RBER $10^{-3}$~$10^{-2}$ 수준을 받아 JEDEC 기준(정정 후 $10^{-15}$)을 맞춘다. 제조사 목표 UBER는 $10^{-16}$이다.

### BCH — 한 번 읽은 hard bit로 정해진 t까지
- 대수적 부호다. 한 번의 read로 얻은 0/1(hard decision)만 쓰고, 오류가 t개 이하면 반드시 고친다.
- GF($2^m$) 위 BCH는 codeword 길이 $n \le 2^m - 1$이고 parity가 최대 $m \cdot t$ 비트다(부호 이론의 일반 성질).
- t를 넘으면 컨트롤러는 read-retry로 기준 전압을 바꿔 다시 읽고, 그래도 안 되면 NAC → superpage parity(page 묶음 XOR) 순으로 간다.

### LDPC — 여러 번 읽은 soft 정보로 점진적으로 강해진다
- **hard decoding**은 최적 기준 전압으로 한 번 읽어 푼다. 정정 강도는 비슷한 rate의 BCH와 비슷하다.
- **soft decoding**은 기준 전압을 하나씩 더해 Vth 구간을 잘게 나누고, 구간마다 미리 계산한 LLR(log likelihood ratio)을 decoder에 준다.

$$\mathrm{LLR} = \log \frac{P(x = 0 \mid V_{th})}{P(x = 1 \mid V_{th})}$$

- level 1은 구간 2개, level 3은 기준 전압 3개로 구간 4개(R0~R3)를 만든다. level이 오를수록 정보가 쌓여 강해지지만 read가 늘어난다.
- 상태 분포를 Gaussian(AWGN)으로 보면 LLR을 닫힌 식으로 구할 수 있다. 실제 분포는 Gaussian이 아니어서 보정하거나 표로 저장한다.
- **지연 비용(서베이의 대략적 추정).** soft decoding은 level당 약 80 µs, superpage parity 복구는 약 10 ms다. 5단계 soft decoding은 최대 480 µs가 들지만 codeword 실패율을 다섯 자릿수 낮춘다.

### 계산 예 1 — 1 KiB codeword의 parity와 coding rate
- 전제: data chunk 1 KiB = 8,192 bit, BCH, t = 72(최근 SSD의 예로 자주 쓰이는 1 KiB당 72 bit).
- $n \approx 8{,}192 + \text{parity} \le 2^{14} - 1 = 16{,}383$이므로 $m = 14$.
- parity $= m \cdot t = 14 \times 72 = 1{,}008$ bit = 126 B, codeword 길이 $l = 9{,}200$ bit.
- coding rate $= 8{,}192 / 9{,}200 = 0.890$.
- 16 KiB page는 codeword 16개라 parity만 $16 \times 126 = 2{,}016$ B다(예). page마다 spare 영역이 필요한 이유다.
- t = 40이면 parity 560 bit = 70 B, $l = 8{,}752$, rate 0.936이다.

### 계산 예 2 — RBER에서 UBER까지
- 오류가 독립·동일 분포라고 가정하면 codeword 실패 확률은 t개를 넘는 오류가 생길 확률이다.

$$P_{ECFR} = \sum_{k=t+1}^{l} \binom{l}{k} \, \mathrm{RBER}^k \, (1 - \mathrm{RBER})^{l-k}, \qquad \mathrm{UBER} = \frac{P_{ECFR}}{l}$$

- 위 두 codeword로 계산한 값이다(이항분포 꼬리합을 직접 계산).

| RBER | t=40 실패 확률 | t=40 UBER | t=72 실패 확률 | t=72 UBER |
|---|---|---|---|---|
| $1 \times 10^{-3}$ | $2.4 \times 10^{-15}$ | $2.7 \times 10^{-19}$ | $4.7 \times 10^{-40}$ | $5.1 \times 10^{-44}$ |
| $2 \times 10^{-3}$ | $1.1 \times 10^{-6}$ | $1.3 \times 10^{-10}$ | $5.5 \times 10^{-22}$ | $6.0 \times 10^{-26}$ |
| $3 \times 10^{-3}$ | $4.6 \times 10^{-3}$ | $5.2 \times 10^{-7}$ | $5.0 \times 10^{-13}$ | $5.5 \times 10^{-17}$ |
| $4 \times 10^{-3}$ | 0.17 | $2.0 \times 10^{-5}$ | $8.6 \times 10^{-8}$ | $9.4 \times 10^{-12}$ |
| $5 \times 10^{-3}$ | 0.68 | $7.8 \times 10^{-5}$ | $1.4 \times 10^{-4}$ | $1.5 \times 10^{-8}$ |

- UBER $10^{-16}$을 지키는 최대 RBER는 t = 40에서 약 $1.2 \times 10^{-3}$, t = 72에서 약 $3.0 \times 10^{-3}$이다.
- 서베이의 비교 예와 맞는다. rate 0.935인 BCH는 RBER $1.0 \times 10^{-3}$까지, rate 0.936인 LDPC는 soft decoding으로 $5.0 \times 10^{-3}$까지 UBER $10^{-16}$을 지킨다.
- **절벽 모양이 핵심이다.** 평균 오류 수 $l \cdot \mathrm{RBER}$가 t에 다가가면 실패 확률이 몇 자릿수씩 뛴다.
	- 그래서 수명은 "RBER가 ECC 한계선에 닿는 P/E 수"로 거의 결정된다.

### 계산 예 3 — soft LDPC가 read를 얼마나 늘리나 (서베이의 예)
- 조건: 99.99%의 정정을 한 번의 read로 끝낸다. hard LDPC 실패율 $\le 10^{-4}$이고, 이 지점이 RBER $2.0 \times 10^{-3}$이다.
- page당 codeword 4개, 최악으로 실패 codeword가 모두 다른 page에 있으면 read의 0.04%가 soft decoding을 탄다.
- soft decoding이 추가 read 7번이면 전체 read는 $0.04\% \times 7 = 0.28\%$ 늘 뿐이다. 이 비용으로 BCH의 2배 RBER를 견딘다.
- 수명 끝(RBER $2.0 \times 10^{-3}$)에서도 soft LDPC는 $5.0 \times 10^{-3}$까지 고칠 수 있다. 이 차이가 **reliability margin**이고, 지연을 더 내고 수명을 늘리는 교환에 쓴다.

## read-retry와 그 지연

- **원리.** 기준 전압을 설계 시점에 고정하면 분포가 움직인 뒤 틀린다. read-retry는 ECC가 실패하면 기준 전압을 바꿔 같은 page를 다시 읽는다(평면 NAND는 대략 30 nm 이하 세대부터 도입).
	- 성공하거나 준비된 전압 조합을 다 쓸 때까지 반복한다. 명령 수준 동작은 [[16-02_Advanced_NAND_Commands]].
- **최적 기준 전압 Vopt.** 이웃 두 분포가 만나는 골짜기가 오류가 가장 적은 지점이다.
	- retention 때문에 Vopt는 천천히, 낮아지는 한 방향으로만 움직인다. 같은 block의 page들은 비슷하게 움직인다.
	- 그래서 block별로 Vopt를 하루 한 번쯤 배경에서 학습해 두고, 다음 read의 시작점으로 쓴다(ROR). 이 기법은 수명을 64% 늘리고 ECC 지연을 10.1% 줄였으며, 512 GB SSD에 768 KB의 저장 비용이 든다.
	- 오류가 ECC 한계를 넘어 개수를 셀 수 없을 때는 scrambling 덕에 0과 1이 반씩이어야 한다는 성질로 이분 탐색한다(disparity 기반 근사).
	- 마지막에 program된 page는 보관 시간이 가장 짧아 block 전체 Vopt의 상한이 된다. 이 page를 표본으로 쓴다.

### 계산 예 — retry 단계가 쌓이는 지연
- 전제(read-retry 논문의 실측 칩 파라미터): $t_R = 90$ µs, $t_{DMA} = 16$ µs(1 Gb/s I/O, 16 KiB page), $t_{ECC} = 20$ µs(1 KiB당 72 bit 정정).
- retry 단계가 $N_{RR}$번이면

$$t_{READ} = (t_R + t_{DMA} + t_{ECC}) + N_{RR} \times (t_R + t_{DMA} + t_{ECC})$$

| 경우 | $N_{RR}$ | 일반 read-retry | 파이프라인(PR²) | PR² + 재시도 $t_R$ 25% 단축 |
|---|---|---|---|---|
| 새 page | 0 | 126 µs | 126 µs | 126 µs |
| 가벼운 노화 | 3 | 504 µs | 432 µs | 365 µs |
| 1년 보관 · 2K P/E 평균 | 19.9 | 2,633 µs | 1,953 µs | 1,505 µs |

- 1년 보관·2K P/E 조건의 평균 19.9단계는 논문의 측정값이고, read가 평균 21배 느려진다는 결과와 위 계산(2,633 / 126 ≈ 20.9)이 맞는다.
- PR²는 CACHE READ로 다음 단계의 sensing을 앞 단계의 전송·ECC와 겹친다. 재시도 부분이 $N_{RR} \times t_R + t_{DMA} + t_{ECC}$가 되어 $(N_{RR} - 1)(t_{DMA} + t_{ECC})$를 아낀다.
- 오른쪽 열은 재시도 단계의 $t_R$만 25% 줄인다고 가정한 계산이다(AR²의 아이디어, 대표 연구 절).
- host가 "얼마나 오래 복구할지"를 고르는 NVMe Read Recovery Level은 [[16-09_Cross_Layer_NVMe]]에 있다.

## refresh — Flash Correct-and-Refresh(FCR)

retention·read disturb 오류는 시간이 지나야 쌓인다. 그러니 ECC 한계에 닿기 전에 읽고, 고치고, 다시 쓰면 된다. DRAM refresh와 같은 발상이다.

- **remapping 기반 refresh.** valid page를 읽어 ECC로 고친 뒤 새 block에 쓰고 매핑을 바꾼다. 다양한 workload에서 수명이 평균 9배 늘지만, 추가 쓰기로 마모가 빨라진다.
- **in-place refresh.** 고친 데이터를 칩으로 돌려보내 Verify-ISPP로 새어 나간 전하만 다시 채운다. erase가 없다.
	- 다시 program되는 셀은 보통 1% 미만이고 펄스도 몇 번이면 돼 이웃 간섭이 작다.
	- ISPP는 Vth를 올리기만 하므로 낮은 상태의 오른쪽 이동(retention·read disturb)은 못 고치고, program 오류가 매번 더해질 수 있다.
- **hybrid.** 오른쪽 이동 오류 수가 문턱 이하면 in-place, 넘으면 remapping. 수명이 평균 31배 는다.
- **adaptive-rate.** P/E가 적을 땐 드물게(예: 1년에 한 번), 많아지면 자주(예: 주 1회) refresh한다. 온도 센서 값과 Arrhenius 식으로 오류 누적 속도를 추정해 주기를 바꾸기도 한다.
	- FCR 논문은 가장 약한 512b-BCH에 adaptive FCR을 얹어 평균 46배 수명을 얻었다. refresh 없이 ECC만 32k-BCH로 키우면 약 4배였다.
	- 강의의 에너지 측정은 refresh 주기 3일에서 2.6%(remapping)·1.8%(hybrid), 1일에서 7.8%·5.5% 증가다.
- **ECC가 실패한 뒤의 복구.** 셀마다 누설 속도(또는 read disturb 취약도)가 다르다는 점을 쓴다.
	- 실패한 page에 일부러 retention·read disturb를 더 주고 겹친 구간 셀이 얼마나 움직이는지 본다. 빨리 움직이는 셀은 원래 높은 상태였다고 판정해 일부 오류를 ECC 없이 고친다.
	- RFR(retention failure recovery)은 RBER를 50% 줄여 정정 능력을 사실상 2배로 만든다.

### 계산 예 — refresh 주기의 수명 비용
- 예: 1 TB TLC SSD, block당 1,000 P/E 예산, cold data가 가득 차 있어 refresh가 전 용량을 remapping으로 다시 쓴다(WAF 무시).

| refresh 주기 | 연간 추가 P/E | 1,000 P/E 대비 | 배경 쓰기 대역폭 |
|---|---|---|---|
| 1년 | 1 | 0.1% | 0.03 MB/s |
| 3주 | 17.4 | 1.7% | 0.55 MB/s |
| 3일 | 121.7 | 12.2% | 3.9 MB/s |
| 1일 | 365 | 36.5% | 11.6 MB/s |

- 1일 주기는 refresh만으로 3년이 안 돼 예산을 다 쓴다. 수명 초반엔 길게, 마모가 쌓일수록 짧게 잡는 adaptive-rate가 필요한 이유다.
- in-place를 섞으면 erase가 줄어 이 비용의 상당 부분이 사라진다.

## 현장 분석 — 데이터센터 SSD에서 본 것

실험실 특성화는 칩 몇 개에 통제된 패턴을 건다. 현장 연구는 수만~수십만 대 SSD의 내부 카운터만 보는 대신 실제 workload와 소프트웨어 스택의 효과를 담는다.

### Facebook — 약 4년, 수백만 운영 시간의 MLC PCIe SSD
- SSD 수명 주기에 early detection → early failure → useful life → wearout의 뚜렷한 기간이 있다. 실패율은 쓴 양에 따라 단조 증가하지 않는다.
- 플랫폼별로 SSD의 4.2%~34.1%가 uncorrectable error를 한 번 이상 보고했다.
- 오류는 몇 대에 몰린다. 모든 플랫폼에서 오류가 가장 많은 상위 10% SSD가 uncorrectable error의 80% 이상을 차지했다.
	- 연속한 두 주에 대해, 첫 주에 오류가 난 SSD의 99.8%가 둘째 주에도 오류를 냈다.
- 현장에서는 read disturb 오류가 두드러지지 않았다.
- 온도가 높을수록 실패가 늘지만, throttling을 쓰는 SSD는 그 영향이 크게 줄었다.
- 논리 데이터가 물리 주소 공간에 듬성듬성 배치될수록(매핑 metadata가 많을수록) 실패율이 높았다.
- OS가 보고한 쓰기 양은 SSD 쪽 buffering·쓰기 감소 기법 때문에 실제 flash 쓰기 양보다 많을 수 있다.

### Google — 6년, 10개 모델(MLC·eMLC·SLC)
- 처음 4년 안에 드라이브의 20~63%가 uncorrectable error를 한 번 이상 겪었다. 1,000 드라이브-일당 2~6일이 영향을 받았다.
- RBER는 P/E에 따라 지수가 아니라 **선형**으로 늘었고, P/E 한계를 넘어도 급증하지 않았다.
- **RBER는 uncorrectable error를 예측하지 못했다.** 높은 RBER가 uncorrectable error 증가로 이어지지 않았다.
- **UBER는 의미 있는 지표가 아니었다.** uncorrectable error 수와 read 수 사이에 상관이 없어, read 수로 나누면 read가 적은 드라이브의 값이 부풀려진다.
- 사용량과 별개로 현장 사용 기간(나이)이 신뢰성에 영향을 준다.
- SLC가 MLC보다 신뢰성이 높지 않았다.
- 30~80%가 bad block을, 2~7%가 bad chip을 최소 하나 겪었다. 이전 오류는 이후 uncorrectable error를 예측하는 신호였다.
- HDD보다 교체율은 낮지만 uncorrectable error율은 높았다.

### 두 연구가 갈리는 곳

| 쟁점 | Facebook | Google |
|---|---|---|
| 초기 실패(infant mortality) | 뚜렷함 | 관찰되지 않음 |
| read disturb | 현장에서 주된 오류 아님 | uncorrectable error는 안 만들지만 RBER에는 영향 |
| 데이터 범위 | 젊은 MLC 한 시점 snapshot | 드라이브별 전 수명 시계열 |

- Google 논문은 차이의 원인으로 두 회사의 burn-in 테스트 차이와, Facebook 데이터가 수명 초반(수백 P/E 이하)만 보았다는 점을 든다.
- 설계 교훈: 오류 예측은 RBER보다 과거 오류·bad block 이력이 낫고, 수명 초반에도 별도 대책이 필요하다.

## 설계 선택지와 대가

| 선택지 | 얻는 것 | 대가 |
|---|---|---|
| ECC 강화(t 증가) | 견디는 RBER 상승 | parity 공간·decoder 면적·전력 |
| LDPC soft decoding | BCH의 수 배 RBER 감당 | 추가 read와 꼬리 지연 |
| read-retry | 이동한 분포를 따라감 | 단계마다 read 1회분 지연 |
| Vopt 학습(ROR·ReMAR) | retry 횟수 감소 | 배경 sampling·block별 metadata |
| remapping refresh | retention·disturb 초기화 | 추가 쓰기와 마모 |
| in-place refresh | erase 없이 전하 보충 | 낮은 상태 오류 못 고침, program 오류 누적 |
| read reclaim | read disturb 상한 | hot block 반복 이동 |
| Vpass 낮추기 | read disturb 감소 | 일부 셀이 덜 켜져 read 오류 |
| superpage parity | 다른 수단 실패 시 복구 | 용량 일부와 ms 단위 복구 |

- 강의 전체의 교훈은 "ECC만 키우지 말고 오류를 이해해 앞단에서 줄여라"다. RBER가 P/E에 따라 빠르게 늘지만 ECC 정정 능력은 그만큼 싸게 늘지 않는다.
- DRAM의 disturbance·refresh 문제와 구조가 같다. [[12-02_RowHammer]]와 비교해 볼 만하다.

## 대표 연구

### Flash Correct-and-Refresh (Cai 외)
- **문제**: MLC 미세화로 P/E 내구성이 약 3k 수준인데, 기업용 요구(하루 10회 전체 쓰기, 3~5년)는 50k P/E 이상을 요구한다.
- **기존 한계**: 더 강한 ECC는 면적·전력·지연이 크고, P/E에 따라 RBER가 빠르게 늘어 수익이 줄어든다.
- **아이디어**: 지배적 오류가 retention이므로, ECC 한계에 닿기 전에 주기적으로 읽어 약한 ECC로 고치고 remap 또는 제자리 재program한다. 주기는 P/E에 맞춰 바꾼다(remapping·hybrid·adaptive-rate 세 가지).
- **결과**: 실측 오류 데이터로 구동한 SSD 시뮬레이션에서 추가 하드웨어 없이 평균 46배 수명을 얻었고, 더 강한 ECC로는 얻을 수 없는 수준이었다.

### Reducing SSD Read Latency by Optimizing Read-Retry (Park 외, ASPLOS 2021)
- **문제**: 3D NAND·다중 비트 셀에서 read-retry가 잦아 read 지연이 단계 수에 비례해 늘어난다. 3개월 보관·0 P/E에서도 모든 read가 3단계 넘게 retry했다.
- **기존 한계**: Vopt에 가까운 시작점을 찾는 기법도 retry를 없애지 못한다. 노화된 SSD에서는 여전히 read마다 최소 3단계가 든다.
- **아이디어**: (1) PR²는 CACHE READ로 retry 단계를 파이프라인화한다. (2) AR²는 마지막 retry 단계에 남는 큰 ECC 여유를 이용해 단계마다 $t_R$을 줄인다.
	- 160개 실제 3D TLC 칩 측정에서 제조사 최악 조건(1년 보관, 1.5K P/E)에서도 $t_R$을 25% 줄일 수 있었다.
- **결과**: PR²가 retry 단계 지연을 28.5% 줄였다. 두 기법을 합치면 12개 workload에서 state-of-the-art 기준 대비 SSD 응답 시간을 최대 31.5%(평균 17%) 개선했고, 컨트롤러만 조금 바꾸며 NAND 칩은 바꾸지 않는다.

### Improving 3D NAND Flash Memory Lifetime by Tolerating Early Retention Loss and Process Variation (Luo 외, SIGMETRICS 2018)
- **문제**: 3D NAND는 셀 구조(charge trap)와 적층 구조가 달라 평면 NAND의 오류 모델이 맞지 않는다. 실측 공개 자료도 부족했다.
- **기존 한계**: 평면 NAND용 모델·완화 기법은 층마다 다른 오류율과 수 시간 안의 급격한 누설을 반영하지 않는다.
- **아이디어**: 실측으로 세 현상(층 간 편차, early retention loss, retention interference)을 찾고 분석 모델을 만든 뒤 네 기법으로 대응한다.
	- LaVAR(층별 기준 전압), LI-RAID(층 편차를 섞은 RAID 묶음), ReMAR(데이터 나이 기반 기준 전압), ReNAC(retention interference를 고려한 재판독).
- **결과**: 네 기법을 합쳐 수명이 1.85배 늘었다. 수명을 고정하면 ECC 저장 비용을 78.9% 줄일 수 있다.

## 출처
- 강의: ETH Zürich P&S Understanding and Designing Modern Storage Systems, Spring 2026, M9 — Flash Memory and Solid-State Drives.
- 강의: ETH Zürich Computer Architecture, Fall 2026, L20 — Flash Memory and Solid-State Drives I, L21 — Flash Memory and Solid-State Drives II(한국어 해설).
- 서베이: Yu Cai, Saugata Ghose, Erich F. Haratsch, Yixin Luo, Onur Mutlu, "Error Characterization, Mitigation, and Recovery in Flash-Memory-Based Solid-State Drives", *Proceedings of the IEEE*, 2017.
- 논문: Yu Cai, Gulay Yalcin, Onur Mutlu, Erich F. Haratsch, Adrian Cristal, Osman S. Unsal, Ken Mai, "Flash Correct-and-Refresh: Retention-Aware Error Management for Increased Flash Memory Lifetime".
- 논문: Yu Cai, Yixin Luo, Erich F. Haratsch, Ken Mai, Onur Mutlu, "Data Retention in MLC NAND Flash Memory: Characterization, Optimization, and Recovery".
- 논문: Yu Cai, Yixin Luo, Saugata Ghose, Erich F. Haratsch, Ken Mai, Onur Mutlu, "Read Disturb Errors in MLC NAND Flash Memory: Characterization, Mitigation, and Recovery".
- 논문: Yu Cai, Onur Mutlu, Erich F. Haratsch, Ken Mai, "Program Interference in MLC NAND Flash Memory: Characterization, Modeling, and Mitigation".
- 논문: Yixin Luo, Saugata Ghose, Yu Cai, Erich F. Haratsch, Onur Mutlu, "Improving 3D NAND Flash Memory Lifetime by Tolerating Early Retention Loss and Process Variation", SIGMETRICS 2018(Proc. ACM Meas. Anal. Comput. Syst.).
- 논문: Jisung Park, Myungsuk Kim, Myoungjun Chun, Lois Orosa, Jihong Kim, Onur Mutlu, "Reducing Solid-State Drive Read Latency by Optimizing Read-Retry", ASPLOS 2021.
- 논문: Justin Meza, Qiang Wu, Sanjeev Kumar, Onur Mutlu, "A Large-Scale Study of Flash Memory Failures in the Field", SIGMETRICS 2015.
- 논문: Bianca Schroeder, Raghav Lagisetty, Arif Merchant, "Flash Reliability in Production: The Expected and the Unexpected", USENIX FAST 2016.

## TODO(검증 필요)
- 계산 예 2의 이항 꼬리합을 직접 짜서 t·codeword 길이를 바꿔 보고, 서베이의 BCH 0.935 → RBER $1.0 \times 10^{-3}$ 결과와 비교한다.
- MQSim에 retry 단계 수 표(P/E·보관 시간별)를 넣어 일반 read-retry와 PR² 방식의 평균·99% read 지연 차이를 재 본다.
- 실제 NVMe SSD에 같은 LBA를 오래 보관한 뒤 fio로 random read 지연 분포를 재서, 갓 쓴 데이터와 오래된 데이터의 꼬리 지연 차이를 확인한다.
