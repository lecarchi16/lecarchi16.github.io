---
id: 08-02_AI_Accelerators
title: AI 가속기 — DSA로서의 신경망 프로세서
type: concept
domain: [ai-accel]
status: draft
---

# AI 가속기 — DSA로서의 신경망 프로세서
> 행렬곱이 지배하는 DNN 워크로드에 특화한 도메인 특화 아키텍처(DSA). 실행 모델은 시스톨릭 어레이·공간 데이터플로·벡터+텐서 혼합의 세 갈래로 갈리지만, 설계를 실제로 지배하는 것은 연산기가 아니라 온칩 SRAM과 오프칩 HBM 사이의 데이터 이동이다. DSA 일반론(왜 지금 특화가 이기는지, 공통 설계 원칙)은 `08-01_DSA.md` 참조.

## 무엇인가
- **환원** — DNN의 추론·학습 연산은 대부분 행렬곱(GEMM)과 컨볼루션으로 환원된다.
- **DSA 논거의 출발점** — 범용 CPU의 명령어 인출·분기예측·비순차 실행 오버헤드를 걷어내고 MAC(곱셈-누적) 유닛을 수만 개 깔면 전용 칩이 자릿수 단위로 이긴다.
- **진짜 문제** — MAC를 늘리는 것 자체는 쉽다. 문제는 그 MAC들이 놀지 않도록 데이터를 공급하는 일.
- **데이터 이동이 지배** — 오프칩 DRAM 접근 에너지는 MAC 한 번보다 자릿수로 비싸므로(Sze 서베이의 핵심 논지), 모든 가속기는 레지스터 → 로컬 버퍼 → 글로벌 SRAM → 오프칩 HBM 계층을 두고 **"한 번 읽어온 데이터를 몇 번 재사용하는가"**로 설계가 갈린다.
- **실행 모델 세 갈래** — 이 재사용 전략을 하드웨어 어디에 박는가의 선택.

- **시스톨릭 어레이 — TPU 갈래.**
  - **구조** — 가중치를 PE(처리 요소) 격자에 사전 로드해 고정, 입력 활성값이 옆으로·부분합이 아래로 격자를 흐른다.
  - **이점** — 데이터가 SRAM을 거치지 않고 이웃 PE 레지스터로 직접 전달 → 제어 로직 최소·대형 SRAM 읽기/쓰기 급감(TPUv1 논문이 채택 이유를 정확히 이렇게 명시).
  - **규모** — TPUv1의 MXU는 256×256 = 65,536개 8비트 MAC 격자.
- **공간 데이터플로 — Eyeriss·CGRA 갈래.**
  - **구조** — PE마다 로컬 레지스터 파일·제어, 연산·데이터의 공간 배치(매핑)를 소프트웨어가 선택.
  - **Eyeriss row-stationary** — 필터 행을 PE의 레지스터 파일에 고정해 가중치·입력·부분합 모든 데이터 타입의 재사용을 가장 싼 저장소(RF) 수준에서 극대화(14×12 PE, 108 KB 글로벌 버퍼).
  - **상용 후예** — 재구성 데이터플로 계열(SambaNova RDU)·컴파일러 정적 스케줄 계열(Groq).
- **벡터+텐서 혼합 — GPU·Gaudi 갈래.**
  - **구조** — 프로그래머블 벡터/SIMT 유닛 위에 행렬 엔진을 얹은 절충(GPU는 SM 안에 텐서코어, Gaudi 3는 MME 8개 + TPC VLIW 벡터 DSP 64개 분업).
  - **강점** — 전용도가 낮은 대신 새 연산자·새 모델을 소프트웨어로 흡수 → 상용 백가쟁명 속에서 GPU가 버티는 이유.

**공통 골격.** 세 갈래 모두 수십–수백 MB의 온칩 SRAM과 오프칩 HBM(같은 폴더 `HBM.md`) 사이에서 타일링으로 재사용을 짜내는 구조.
- **극단 선택지도 이 축 위** — Groq는 외부 DRAM을 아예 제거하고 온칩 SRAM만으로 가중치 상주, Cerebras는 웨이퍼 전체를 한 칩으로 만들어 44 GB를 온칩에.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="시스톨릭 어레이 구조 — 가중치 고정 4×4 PE 격자">
<defs><marker id="wa1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="435" y="26" text-anchor="middle" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">가중치 W — 각 PE 레지스터에 사전 로드 후 고정 (weight-stationary)</text>
<text x="84" y="52" text-anchor="middle" font-size="10" fill="var(--sub)">입력(활성값)</text>
<text x="84" y="66" text-anchor="middle" font-size="10" fill="var(--sub)">옆으로 흐름 →</text>
<line x1="156" y1="56" x2="224" y2="56" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="156" y1="106" x2="224" y2="106" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="156" y1="156" x2="224" y2="156" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="156" y1="206" x2="224" y2="206" stroke="var(--sub)" marker-end="url(#wa1)"/>
<rect x="230" y="40" width="80" height="32" rx="4" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="270" y="60" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">PE · W</text>
<rect x="340" y="40" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="380" y="60" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="450" y="40" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="490" y="60" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="560" y="40" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="60" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="230" y="90" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="270" y="110" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="340" y="90" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="380" y="110" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="450" y="90" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="490" y="110" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="560" y="90" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="110" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="230" y="140" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="270" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="340" y="140" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="380" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="450" y="140" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="490" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="560" y="140" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="160" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="230" y="190" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="270" y="210" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="340" y="190" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="380" y="210" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="450" y="190" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="490" y="210" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<rect x="560" y="190" width="80" height="32" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="600" y="210" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">W</text>
<line x1="312" y1="56" x2="336" y2="56" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="422" y1="56" x2="446" y2="56" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="532" y1="56" x2="556" y2="56" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="312" y1="106" x2="336" y2="106" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="422" y1="106" x2="446" y2="106" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="532" y1="106" x2="556" y2="106" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="312" y1="156" x2="336" y2="156" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="422" y1="156" x2="446" y2="156" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="532" y1="156" x2="556" y2="156" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="312" y1="206" x2="336" y2="206" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="422" y1="206" x2="446" y2="206" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="532" y1="206" x2="556" y2="206" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="270" y1="72" x2="270" y2="86" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="380" y1="72" x2="380" y2="86" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="490" y1="72" x2="490" y2="86" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="600" y1="72" x2="600" y2="86" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="270" y1="122" x2="270" y2="136" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="380" y1="122" x2="380" y2="136" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="490" y1="122" x2="490" y2="136" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="600" y1="122" x2="600" y2="136" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="270" y1="172" x2="270" y2="186" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="380" y1="172" x2="380" y2="186" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="490" y1="172" x2="490" y2="186" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="600" y1="172" x2="600" y2="186" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="270" y1="222" x2="270" y2="232" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="380" y1="222" x2="380" y2="232" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="490" y1="222" x2="490" y2="232" stroke="var(--sub)" marker-end="url(#wa1)"/>
<line x1="600" y1="222" x2="600" y2="232" stroke="var(--sub)" marker-end="url(#wa1)"/>
<text x="700" y="200" text-anchor="middle" font-size="10" fill="var(--sub)">부분합은</text>
<text x="700" y="214" text-anchor="middle" font-size="10" fill="var(--sub)">아래로 흐름 ↓</text>
<rect x="230" y="236" width="410" height="28" rx="4" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="435" y="254" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">누적기 — 열마다 완성된 부분합 수집</text>
<rect x="16" y="272" width="768" height="26" rx="4" fill="var(--accent-soft)"/>
<text x="400" y="289" text-anchor="middle" font-size="11" fill="var(--fg)">가중치는 제자리, 데이터만 이웃 레지스터로 흐른다 — SRAM 재읽기 최소화 (TPU MXU·Gemmini가 이 구조)</text>
</svg>
<figcaption class="figcap">그림 — 가중치 고정 시스톨릭 어레이(4×4로 축약): 입력이 옆으로, 부분합이 아래로 흐르는 공간 구조</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **메모리 월과 가속기가 만나는 정중앙.**
  - **가속기 설계의 실질** — 로컬 버퍼 크기·타일링·데이터플로 선택으로 오프칩 접근을 줄이는 문제.
  - **두 축은 같은 문제의 양끝** — "메모리/PIM 축"과 "DSA/가속기 축"은 별개가 아니다.
  - **접점** — PIM은 연산을 메모리 쪽으로, 가속기는 데이터를 연산 곁 SRAM으로 → 두 트랙의 접점이 정확히 여기.
- **Roofline이 공용어.** 연산강도(연산량/바이트)가 낮으면 어떤 가속기든 대역폭 바운드로 떨어진다. 가속기 스펙은 peak FLOPS가 아니라 "FLOPS 대 대역폭 비"로 읽어야 하고, 계열 지형 표의 메모리 전략 열이 사실상 그 답이다.
- **prefill/decode 이질성이 칩 설계로 내려오는 중.** LLM 추론의 prefill은 컴퓨트 바운드, 자기회귀 decode는 대역폭·용량 바운드 — 서빙 계층의 머신 분리(Splitwise·DistServe, `_Papers/maps/03_NPU.md` 계보 2)로 시작된 분화가 칩으로 내려왔다. Ironwood는 TPU 계보 최초의 추론 우선 설계이고, Groq·Cerebras의 SRAM 상주는 decode 대역폭 문제의 하드웨어 극단 해법이며, RNGD는 저전력 추론 전용을 표방한다.
- **DSA 방법론의 시험장.**
  - **TPUv1** — 결정론적 실행이 99번째 백분위 응답시간 목표에 캐시·비순차 실행보다 유리함을 논증 → DSA 설계 원칙이 상용 규모로 검증된 첫 사례.
  - **Gemmini** — 반대편에서 가속기를 SoC 자원 경합·OS·프로그래밍 스택 전체 맥락에서 평가해야 한다는 풀스택 관점.

## 계열 지형
세대 나열보다 "어느 실행 모델 × 어느 메모리 전략"의 조합으로 읽는 것이 유용하다. 수치는 로컬 1차 자료(논문·화이트페이퍼·핫칩스 발표)와 아래 웹 1차 자료에서 확인된 것만.

| 계열 | 실행 모델 | 메모리 전략 | 한 줄 |
|---|---|---|---|
| Google TPU v1 (2015 배치·ISCA 2017) | 시스톨릭(가중치 고정) | 온칩 28 MiB(통합 버퍼 24 MiB) + DDR3 | 256×256 8비트 MAC·92 TOPS, 추론 전용 — 데이터센터 상용 NPU 개막 |
| Google TPU v4 (2020 배치·ISCA 2023) | 시스톨릭 + SparseCore(임베딩용 데이터플로 보조 프로세서) | HBM | OCS(광회선 스위치)로 4,096칩 토폴로지 재구성 슈퍼컴, v3 대비 2.1배 |
| Google TPU Ironwood (7세대, 2025) | 시스톨릭 | HBM3E 192 GB | TPU 최초의 추론 우선 설계, 9,216칩 pod — prefill/decode 시대의 응답 |
| Intel Gaudi 3 (2024·HC 2024) | 벡터+텐서 혼합(MME 8 + TPC 64) | HBM2e 128 GB·3.7 TB/s + 온칩 SRAM 96 MB | 24×200 GbE RoCE 내장 — 이더넷 하나로 스케일업·아웃 통합 |
| Cerebras WSE-3 (HC 2024) | 공간 데이터플로(웨이퍼스케일 메시) | 온칩 SRAM 44 GB — 웨이퍼가 곧 메모리 | 90만 코어·4조 트랜지스터, 오프칩 제거의 극단 |
| Groq LPU/TSP (HC34 2022) | 공간 데이터플로(컴파일러 정적 스케줄) | 온칩 SRAM 약 230 MB, 외부 DRAM 없음 | 사이클 단위 결정론 실행 — 지연 편차 자체를 제거 |
| Tenstorrent Blackhole (HC 2024) | 벡터+텐서 혼합(Tensix 코어 140개) | GDDR6 32 GB | RISC-V 코어 기반 + 이더넷(10×400 GbE) 스케일아웃 |
| FuriosaAI RNGD (ISCA 2024·HC 2024) | 텐서 수축(TCP — 행렬곱을 일반화한 원시연산) | HBM3 48 GB·1.5 TB/s | 150–200 W 저전력 추론 전용, 2026-01 양산 |
| Gemmini (UC Berkeley, 오픈소스) | 시스톨릭/벡터 템플릿 제너레이터 | 스크래치패드 + 누적기 SRAM | 풀스택 오픈소스 — RISC-V SoC(Chipyard)에 통합해 시스템 효과까지 평가 |

<figure>
<svg viewBox="0 0 800 296" role="img" aria-label="실행 모델 3갈래 대비 — 시스톨릭·공간 데이터플로·벡터+텐서 혼합">
<rect x="16" y="32" width="246" height="42" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="139" y="49" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">시스톨릭 어레이</text>
<text x="139" y="65" text-anchor="middle" font-size="10" fill="var(--sub)">TPU MXU · Gemmini</text>
<rect x="277" y="32" width="246" height="42" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="49" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">공간 데이터플로</text>
<text x="400" y="65" text-anchor="middle" font-size="10" fill="var(--sub)">Eyeriss · CGRA·RDU · Groq</text>
<rect x="538" y="32" width="246" height="42" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="661" y="49" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">벡터+텐서 혼합</text>
<text x="661" y="65" text-anchor="middle" font-size="10" fill="var(--sub)">GPU(SIMT+텐서코어) · Gaudi</text>
<rect x="16" y="84" width="246" height="96" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="139" y="108" text-anchor="middle" font-size="10" fill="var(--sub)">고정 격자에 데이터를 흘려보냄</text>
<text x="139" y="128" text-anchor="middle" font-size="10" fill="var(--sub)">제어 최소 — 구조가 곧 스케줄</text>
<text x="139" y="148" text-anchor="middle" font-size="10" fill="var(--sub)">조밀 행렬곱에 최적</text>
<rect x="277" y="84" width="246" height="96" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="108" text-anchor="middle" font-size="10" fill="var(--sub)">PE마다 로컬 저장·유연한 매핑</text>
<text x="400" y="128" text-anchor="middle" font-size="10" fill="var(--sub)">컴파일러가 배치·경로 결정</text>
<text x="400" y="148" text-anchor="middle" font-size="10" fill="var(--sub)">재구성 가능 — 불규칙성 흡수</text>
<rect x="538" y="84" width="246" height="96" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="661" y="108" text-anchor="middle" font-size="10" fill="var(--sub)">범용 벡터 유닛 + 행렬 엔진</text>
<text x="661" y="128" text-anchor="middle" font-size="10" fill="var(--sub)">프로그래머블 — 새 모델 흡수</text>
<text x="661" y="148" text-anchor="middle" font-size="10" fill="var(--sub)">Gaudi 3 = MME 8 + TPC 64 분업</text>
<rect x="16" y="188" width="246" height="56" rx="6" fill="var(--accent-soft)"/>
<text x="139" y="210" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">재사용: 가중치 고정(WS)</text>
<text x="139" y="228" text-anchor="middle" font-size="10" fill="var(--sub)">W는 격자 상주, 입력·부분합만 이동</text>
<rect x="277" y="188" width="246" height="56" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="210" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">재사용: row-stationary 등</text>
<text x="400" y="228" text-anchor="middle" font-size="10" fill="var(--sub)">필터 행을 PE에 고정, RF 수준 재사용</text>
<rect x="538" y="188" width="246" height="56" rx="6" fill="var(--accent-soft)"/>
<text x="661" y="210" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">재사용: 타일링·블로킹</text>
<text x="661" y="228" text-anchor="middle" font-size="10" fill="var(--sub)">타일을 SRAM·레지스터에 상주 반복</text>
<rect x="16" y="256" width="768" height="30" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="275" text-anchor="middle" font-size="11" fill="var(--fg)">공통 목표 — 오프칩(HBM) 접근 1회당 온칩 재사용 극대화: 실행 모델 = 재사용을 하드웨어 어디에 박는가의 선택</text>
</svg>
<figcaption class="figcap">그림 — 실행 모델 세 갈래와 각자의 데이터 재사용 전략: 셋 다 같은 데이터 이동 문제의 다른 답</figcaption>
</figure>

## 현재 전선 (2026)
- **추론 전용 칩 세대의 개막.** 학습용으로 설계하고 추론을 겸하던 시대에서, 추론 우선 설계가 독립하는 국면 — Ironwood(TPU 7세대, 2025 공개)가 대표, FuriosaAI RNGD는 2026-01 양산 진입. prefill/decode 이질성·에너지 효율이 설계 변수의 중심으로.
- **학계 최전선 = LLM 추론 × 메모리 계층.** HPCA 2025 최우수논문 DynamoLLM(추론 클러스터 에너지), ISCA 2026 최우수논문 Patterns Behind Chaos(MoE 추론 데이터 이동 예측), PIM 세션에 배치된 PIMphony(장문맥 추론) — 가속기 축과 메모리 축이 프로그램 편성 수준에서 합류(`연구지형_2024-2026_Claude.md` 검증 항목).
- **"몇 칩을 어떻게 묶나"가 계열 정체성.** TPU의 OCS 재구성 토폴로지, Gaudi·Tenstorrent의 이더넷 표준 채택, Ironwood의 9,216칩 pod — 칩 단독 스펙보다 스케일업 패브릭이 경쟁 축(같은 폴더 `스케일업_패브릭.md`).
- **조밀 가정의 균열.** MoE·희소성이 시스톨릭의 조밀 행렬곱 가정을 흔든다 — 불규칙 데이터 이동을 흡수하는 공간 데이터플로·TCP류의 반격 논거이자, SparseCore처럼 조밀 격자 곁에 희소 전용 유닛을 붙이는 절충의 배경.
- **매핑의 도구화.** Timeloop·Accelergy·Sparseloop 같은 매핑 탐색 도구와 Gemmini류 제너레이터로 "데이터플로 선택"이 수작업 설계에서 탐색 문제로 변환되는 중(`_Papers/maps/03_NPU.md` 계보 3 공통 기반).

## 계보·논문 연결
- 관계 지도: `_Papers/maps/03_NPU.md`
  - **계보 1 "DNN 전용 가속기 고전"** — Kung(1982) 시스톨릭 → DianNao(2014) → Eyeriss(2016) → TPUv1(2017) → 상용 백가쟁명. 이 문서의 계열 지형 표가 그 계보의 현재 단면.
  - **계보 2(LLM 서빙)** — "왜 중요한가"의 prefill/decode 축.
  - **계보 3(희소·양자화)** — "현재 전선"의 조밀 가정 균열과 직결.
- 도메인 큐 `_Papers/domains/03_NPU.md`(157편): Kung 1982·DianNao·Eyeriss·TPUv1/v4i/v4·Furiosa TCP ISCA·SN40L·Groq/Dojo/Cerebras 핫칩스 발표 등 이 문서 전 계열의 원논문이 큐에 수집돼 있다.
- 연구 레이더 `연구지형_2024-2026_Claude.md`: **동향 1(LLM 추론 가속 = 최대 화두)·동향 2(LLM × 메모리/스토리지 계층 교차점)**가 이 문서의 좌표 — AI 가속기는 그 교차점의 "연산 쪽 절반"이고, 나머지 절반이 `HBM.md`·PIM이다.
- 핫칩스 수집: `_Papers/_HotChips/` — NPU 분류 발표 22편(WSE1–3, Groq TSP, Dojo, TPUv2v3·v4, Gaudi3, Furiosa TCP, Blackhole, MTIA, SambaNova RDU, NorthPole 등)이 상용 백가쟁명 추적의 원본.

## 1차 자료
### 로컬 수집본
경로는 이 문서(`Notes/Wiki/`) 기준 상대경로.
- `../../_ChipStandards/_whitepapers/Accelerators/Google_TPUv1_InDatacenter-ISCA2017.pdf` — TPUv1 원논문. 시스톨릭 MXU·결정론 실행 논거·92 TOPS/28 MiB 수치의 원전.
- `../../_ChipStandards/_whitepapers/Accelerators/Google_TPUv4_Optical-Reconfigurable-ISCA2023.pdf` — TPUv4 OCS 슈퍼컴 논문. SparseCore·4,096칩·v3 대비 2.1배의 출처.
- `../../_ChipStandards/_whitepapers/Accelerators/Google_EdgeTPU_CNN-Evaluation.pdf` — ※파일명과 달리 실제 내용은 Edge TPU 평가 논문("An Evaluation of Edge TPU Accelerators for CNNs"). 엣지 TPU 계열 참고용 — 파일명 정정 대상.
- `../../_ChipStandards/_whitepapers/Accelerators/Intel_Gaudi3_whitepaper.pdf` — Gaudi 3 기술백서. MME/TPC 개수·HBM2e 128 GB·SRAM 96 MB·RoCE 수치의 출처.
- `../../_ChipStandards/_whitepapers/Accelerators/Intel_Gaudi3_cluster.pdf` — Gaudi 3 클러스터 레퍼런스 설계. 이더넷 패브릭 기반 스케일아웃 구성.
- `../../_ChipStandards/_whitepapers/Accelerators/Gemmini_DSA-Generator.pdf` — 풀스택 오픈소스 가속기 제너레이터 논문(UC Berkeley).
- `../../_ChipStandards/_whitepapers/Accelerators/Sze_Efficient-Processing-of-DNNs-Tutorial-Survey.pdf` — 데이터플로 분류(WS/OS/NLR/RS)와 Eyeriss 상세의 교과서 격 서베이.
- 핫칩스 상용 발표 원본(위 표의 근거): `../../_Papers/pdfs/2022_Groq_Groq_Software-defined_Scale-out.pdf` · `../../_Papers/pdfs/2024_Lie_Wafer-Scale_AI_GPU.pdf` · `../../_Papers/pdfs/2024_Vasiljevic_Blackhole_TT-Metalium_Standalone.pdf` · `../../_Papers/pdfs/2024_Paik_RNGD.pdf` · `../../_Papers/pdfs/2024_Kaplan_Intel_Gaudi_3.pdf` · `../../_Papers/pdfs/2023_Jouppi_Machine_Learning_Supercomputer.pdf`

### 웹 1차 자료 (2026-07 확인)
- Ironwood 공식 발표: https://blog.google/innovation-and-ai/infrastructure-and-cloud/google-cloud/ironwood-tpu-age-of-inference/ — 7세대·추론 우선·9,216칩 pod 확인.
- Cerebras WSE-3 발표: https://www.cerebras.ai/press-release/cerebras-announces-third-generation-wafer-scale-engine — 4조 트랜지스터·90만 코어·44 GB 온칩 확인.
- Groq LPU 아키텍처: https://groq.com/lpu-architecture — SRAM 전용·컴파일러 정적 스케줄 확인.
- Tenstorrent HC2024 슬라이드: https://hc2024.hotchips.org/assets/program/conference/day1/88_HC2024.Tenstorrent.Jasmina.Davor.v7.pdf — Tensix 140코어·이더넷 스케일아웃 확인.
- Furiosa HC2024 슬라이드: https://hc2024.hotchips.org/assets/program/conference/day1/83_HC2024.Furiosa.JunePaik.Final.pdf — TCP 원시연산·HBM3 48 GB 확인.
