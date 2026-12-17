---
id: 14-06_EDA_Synthesis_PnR
title: EDA 자동화 — 셀 하나에서 칩 전체로
type: concept
domain: [fabrication]
status: draft
---

# EDA 자동화 — 셀 하나에서 칩 전체로
> `14-03_CMOS_Gates.md`·`14-04_Layout_Masks.md`에서 손으로 그린 게이트·레이아웃 하나가 실제 칩이 되려면 이게 수백만~수십억 번 반복돼야 한다. 이 스케일 전환을 사람이 아니라 EDA 툴이 어떻게 자동으로 하는지, 그리고 완성된 칩을 어떻게 검사(테스트)하는지.

## 검증 — 넷리스트가 되기 전에
RTL을 게이트로 바꾸기(합성) 전에, 그 RTL이 스펙대로 동작하는지부터 확인해야 한다.
- **시뮬레이션**: 테스트벤치가 입력 벡터를 흘려보내며 코드 커버리지(모든 라인·분기가 한 번은 실행됐는지)와 기능 커버리지(의도한 시나리오가 전부 검증됐는지)를 채워간다.
- **포멀 검증**: 예컨대 "이 FIFO는 절대 오버플로되지 않는다" 같은 속성을 입력 벡터를 일일이 돌려보지 않고 상태공간 전체에 대해 수학적으로 증명한다.
- 설계 인력의 절반 이상이 검증에 투입되는 경우가 흔하다. RTL 한 줄 쓰는 것보다 그게 맞는지 확인하는 게 훨씬 오래 걸리기 때문이다.

## 논리 합성 — 넷리스트 = 표준 셀 인스턴스 목록
`14-03_CMOS_Gates.md`에서 본 것처럼, RTL의 연산자 하나하나가 게이트 하나씩으로 매핑된다. 인버터·NAND·NOR·플립플롭 등 수백 종류가 미리 그려져 라이브러리로 존재하고(전부 `14-04_Layout_Masks.md`에서 본 것과 같은 "4개 수평 띠 + 높이 N트랙" 규격), Synopsys Design Compiler·Fusion Compiler 같은 합성 툴이 RTL 로직을 이 셀들의 조합으로 매핑한다. SDC(Synopsys Design Constraints) 파일로 목표 클럭 주기·입출력 지연 같은 제약을 걸면, 툴이 그 제약을 만족하는 한도 안에서 어떤 셀(고속 vs 저전력 버전)을 쓸지 고른다.

## DFT — 테스트를 위한 설계
합성 단계에서 일반 플립플롭을 스캔 플립플롭으로 바꿔 직렬로 이어(스캔체인), 칩 내부 상태를 외부에서 밀어넣고 읽어낼 수 있게 만든다. 이게 없으면 완성된 칩의 내부 회로를 조립 후 검사할 방법이 없다. `14-05_Wafer_Fabrication.md`의 "웨이퍼 테스트"·출하 전 최종테스트가 실제로 가능한 것도 이 단계에서 테스트 회로를 미리 심어두기 때문이다.

## 배치(Placement) — 자동 타일링
Cadence Innovus·Synopsys Fusion Compiler 같은 P&R 툴이 셀 인스턴스 전부를 타이밍·혼잡도·전력 제약에 맞춰 칩 위에 자동 배치한다. 순서는 플로어플랜(코어·캐시·I/O 같은 큰 블록의 상대 위치를 먼저 정하는 단계로, 여기서 잘못하면 뒤에 배선 혼잡이 생긴다) → 셀 배치 → 클럭트리 합성(CTS, 클럭이 모든 플립플롭에 거의 동시에 도착하도록 H-트리 등으로 균형 배선해 스큐 최소화) → 라우팅 순이다. 모든 표준 셀이 같은 높이라 옆으로 이어 붙이면 VDD·GND 레일이 저절로 이어진다는 게 바로 이 자동 배치가 성립하는 전제다.

## 라우팅(Routing) — 사람이 손댈 수 없는 규모
배치된 셀들 사이를 M1 위 상위 금속층으로 연결한다. 미로 찾기(maze routing) 계열 알고리즘이 수백만 개의 배선을 서로 안 겹치게, 타이밍 제약 안에 들어오도록 자동으로 깐다. 이후 STA(정적 타이밍 분석)로 모든 경로의 지연을 계산해 목표 클럭을 만족하는지 셋업·홀드 타이밍을 서명(sign-off)한다. `14-03_CMOS_Gates.md`에서 본 임계 경로 계산이 바로 여기서 수백만 개 경로에 대해 실제로 수행되는 것이다.

## 그래서 실제 칩은 이렇게 보인다
트랜지스터 → 셀(`14-04_Layout_Masks.md`에서 본 인버터 하나) → 셀이 옆으로 이어진 행(row) → 행이 위아래로 쌓인 블록. 아래는 실제로 이렇게 만들어진 MIPS 프로세서 레지스터 파일의 진짜 P&R 결과물이다(Weste·Harris *CMOS VLSI Design* 4판 그림 1.67). "Bitslice 0"부터 "Bitslice 7"까지가 전부 같은 셀 행이 반복된 것이고, 좌우 끝의 점박이 세로줄이 지금까지 본 VDD·GND 레일이다.

<figure>
<img src="/static/notes_img/fig1_67_mips_regfile.jpg" alt="MIPS 레지스터 파일 실제 P&R 레이아웃 — 비트슬라이스 행 반복 구조" style="width:100%;max-width:700px;display:block;margin:0 auto;border:1px solid var(--line-2);border-radius:6px"/>
<figcaption class="figcap">그림 — 8비트 레지스터 파일의 실제 배치·배선 결과(Harvey Mudd College 학생 프로젝트, Weste·Harris 4판 수록). 좌우 세로 줄무늬가 VDD·GND 레일, 가운데 8개 가로 띠가 각 비트슬라이스(=인버터 같은 표준 셀들이 한 줄로 이어붙은 행), 위쪽 사각 박스가 레지스터 파일 디코더 블록이다.</figcaption>
</figure>

## 참고 자료
- `14-03_CMOS_Gates.md` — RTL 연산자가 게이트로 매핑되는 구체적 예시, 임계 경로·클럭 개념.
- `14-04_Layout_Masks.md` — 여기서 배치되는 "표준 셀" 하나하나가 어떤 도형인지.
- `14-05_Wafer_Fabrication.md` — DFT로 심어둔 스캔체인이 실제로 쓰이는 웨이퍼 테스트 단계.
- `14-01_Design_To_Product.md` — 검증→합성→DFT→P&R이 전체 파이프라인에서 어디인지.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/14_설계방법론과도구.md` — RTL~P&R EDA 플로우 전체.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/15_시험디버깅검증.md` — 웨이퍼·최종 테스트 방법론.
