---
id: 07-01_GPU_Architecture
title: GPU 아키텍처
type: concept
domain: [processor]
status: draft
related: [HBM]
---

# GPU 아키텍처
수만 개 스레드를 워프 단위 SIMT로 묶어 실행하고, 한 워프가 메모리를 기다리는 동안 다른 워프로 즉시 전환해 지연을 동시성으로 숨기는 **처리량 기계**. LLM 학습·추론의 기본 기판이다.

## 무엇인가
**SIMT(Single Instruction, Multiple Threads).**
- **묶음 단위** — 스레드 32개(NVIDIA 워프, AMD는 wavefront 64 또는 RDNA Wave32)를 한 묶음으로 잡고, 워프 전체가 같은 명령을 록스텝으로 실행.
- **SIMD와의 차이** — 프로그래머에게 벡터 레인이 아니라 **독립 스레드**로 보인다 — 스레드마다 분기 허용.
- **발산(divergence)** — 워프 안에서 분기가 갈리면 하드웨어가 마스크를 걸어 양쪽 경로를 직렬 실행. 발산 = SIMT의 대표 세금이고, 이를 줄이려는 연구 축이 따로 있다(계보 3).

**SM/CU 구조.** NVIDIA의 실행 단위는 SM(Streaming Multiprocessor), AMD는 CU(RDNA는 CU 2개를 묶은 WGP)다. SM 하나의 뼈대:
- **워프 스케줄러** — 상주 워프 풀에서 매 사이클 "준비된" 워프를 골라 명령을 발행한다. 워프 전환에 컨텍스트 스위치 비용이 없다.
- **레지스터 파일** — 전환이 공짜인 이유. 상주 워프 전원의 레지스터를 거대한 레지스터 파일에 **상시 보관**한다(캐시·제어 로직 대신 여기에 트랜지스터를 쓴다).
- **실행 유닛 팬아웃** — CUDA 코어(FP32·INT ALU), **텐서코어**(행렬 MMA 전용 유닛, Volta부터), SFU(초월함수), LSU(로드/스토어). 유닛별 설계는 [[07-05_CUDA_Core_Design]]과 [[07-06_Tensor_Core_Design]].
- **셰어드 메모리 / L1** — SM 안의 소프트웨어 관리 SRAM. 블록 내 스레드 협력(타일링)의 무대이고, 텐서코어에 데이터를 먹이는 스테이징 버퍼다.

<figure>
<svg viewBox="0 0 800 440" role="img" aria-label="GPU 칩 안의 SM과 서브코어 포함 구조, 그리고 서브코어 하나의 피연산자 공급 경로 확대">
<defs><marker id="wg0" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<!-- 왼쪽: 칩 전체 -->
<rect x="16" y="28" width="404" height="400" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="28" y="48" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">GPU 칩</text>
<rect x="28" y="60" width="24" height="290" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="40" y="205" text-anchor="middle" font-size="10" fill="var(--fg)" transform="rotate(-90 40 205)">SM N</text>
<text x="64" y="209" text-anchor="middle" font-size="12" fill="var(--sub)">⋯</text>
<rect x="76" y="60" width="24" height="290" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="88" y="205" text-anchor="middle" font-size="10" fill="var(--fg)" transform="rotate(-90 88 205)">SM 2</text>
<rect x="106" y="60" width="24" height="290" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="118" y="205" text-anchor="middle" font-size="10" fill="var(--fg)" transform="rotate(-90 118 205)">SM 1</text>
<rect x="140" y="60" width="268" height="290" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<rect x="140" y="60" width="268" height="22" rx="6" fill="var(--accent-soft)"/>
<text x="274" y="75" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">SM 0 (Streaming Multiprocessor)</text>
<rect x="148" y="88" width="252" height="182" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="274" y="103" text-anchor="middle" font-size="10" fill="var(--sub)">서브코어 0 (처리 블록)</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="158" y="110" width="232" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="274" y="125">L0 명령 캐시</text>
  <rect x="158" y="136" width="232" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="274" y="151">워프 스케줄러 + 디스패치</text>
  <rect x="158" y="162" width="232" height="22" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="274" y="177">레지스터 파일</text>
  <rect x="158" y="188" width="232" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="274" y="203">오퍼랜드 컬렉터</text>
  <rect x="158" y="214" width="232" height="22" rx="4" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="274" y="229">실행 유닛 (CUDA 코어 · 텐서코어 · SFU)</text>
  <rect x="158" y="240" width="232" height="22" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="274" y="255">로드/스토어 유닛</text>
  <rect x="148" y="278" width="252" height="22" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="274" y="293">L1 데이터 캐시 / 셰어드 메모리</text>
  <rect x="148" y="308" width="80" height="34" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="188" y="329">서브코어 1</text>
  <rect x="234" y="308" width="80" height="34" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="274" y="329">서브코어 2</text>
  <rect x="320" y="308" width="80" height="34" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="360" y="329">서브코어 3</text>
  <rect x="28" y="362" width="380" height="24" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="218" y="378">공유 L2 캐시 (모든 SM이 공유)</text>
  <rect x="28" y="394" width="380" height="24" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/><text x="218" y="410">글로벌 메모리 (HBM / GDDR)</text>
</g>
<!-- 확대 표시 -->
<path d="M390 162 L440 28" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<path d="M390 210 L440 428" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<!-- 오른쪽: 서브코어 하나의 피연산자 공급 경로 -->
<rect x="440" y="28" width="344" height="400" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="452" y="48" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">확대 — 피연산자 공급 경로</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="456" y="64" width="110" height="34" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="511" y="85">명령 디코드</text>
  <rect x="456" y="114" width="110" height="34" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="511" y="129">스코어보드</text><text x="511" y="142" font-size="9" fill="var(--sub)">의존성 검사</text>
  <rect x="456" y="164" width="110" height="34" rx="5" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="511" y="185">워프 스케줄러</text>
  <rect x="620" y="64" width="148" height="34" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="694" y="85">뱅크 중재기</text>
  <rect x="620" y="114" width="70" height="84" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="655" y="152">레지스터</text><text x="655" y="166">뱅크 0</text>
  <rect x="698" y="114" width="70" height="84" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="733" y="152">레지스터</text><text x="733" y="166">뱅크 1</text>
  <rect x="620" y="214" width="148" height="28" rx="5" fill="var(--card)" stroke="var(--line-2)"/><text x="694" y="232">크로스바</text>
  <rect x="456" y="258" width="312" height="78" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
  <text x="612" y="275" font-weight="700">컬렉터 유닛 — 워프별로 피연산자를 모은다</text>
  <rect x="468" y="284" width="288" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/><text x="612" y="298" font-size="9.5">워프 0 · add · r2 ✓ r3 ✓ → 발행 가능</text>
  <rect x="468" y="308" width="288" height="20" rx="3" fill="var(--inset)" stroke="var(--line-2)"/><text x="612" y="322" font-size="9.5" fill="var(--sub)">워프 1 · mad · r5 ✓ r6 ✓ r7 대기</text>
  <rect x="456" y="352" width="312" height="30" rx="5" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="612" y="371">SIMD 실행 유닛</text>
</g>
<path d="M511 98 V110" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M511 148 V160" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M566 181 H596 V81 H616" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<text x="581" y="210" text-anchor="middle" font-size="9" fill="var(--sub)">읽기 요청</text>
<path d="M655 98 V110" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M733 98 V110" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M655 198 V210" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M733 198 V210" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M694 242 V254" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M511 198 V254" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<text x="518" y="232" font-size="9" fill="var(--sub)">발행할 워프</text>
<path d="M612 336 V348" fill="none" stroke="var(--sub)" marker-end="url(#wg0)"/>
<path d="M768 367 H776 V156 H772" fill="none" stroke="var(--sub)" stroke-dasharray="4 3" marker-end="url(#wg0)"/>
<text x="612" y="404" text-anchor="middle" font-size="9" fill="var(--sub)">실행 결과는 점선을 따라 레지스터 뱅크로 되돌려 쓴다</text>
</svg>
<figcaption class="figcap">그림 — GPU 칩 → SM → 서브코어(처리 블록)로 들어가는 포함 구조. 오른쪽은 서브코어 하나에서 워프 스케줄러가 고른 명령의 피연산자를 레지스터 뱅크에서 모아 실행 유닛에 넣는 경로(GPGPU-Sim 모델 기준)</figcaption>
</figure>

**왜 처리량 기계인가.**
- **CPU의 선택** — 스레드 하나의 지연을 줄이는 데(캐시·분기예측·비순차 실행) 실리콘을 쓴다.
- **GPU의 선택** — 같은 실리콘을 ALU·레지스터에 쓴 뒤 지연은 그냥 **감춘다**: 메모리 수백 사이클을 기다리는 워프 위로 다른 워프 수십 개가 계속 발행.
- **전제 조건** — 대역폭 × 지연만큼의 동시성(Little's law)을 스레드 수로 채우는 설계 → GPU 성능의 전제는 "충분히 많은 독립 병렬 작업".

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="SM 내부 구조 — 워프 스케줄러에서 실행 유닛 팬아웃과 메모리 계층">
<defs><marker id="wg1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="40" y="22" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">SM 내부 (AMD는 CU/WGP)</text>
<rect x="40" y="32" width="480" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="280" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">워프 스케줄러 + 디스패치</text>
<text x="280" y="70" text-anchor="middle" font-size="10" fill="var(--sub)">상주 워프 풀에서 준비된 워프 선택 · 매 사이클 전환</text>
<rect x="550" y="32" width="230" height="104" rx="6" fill="var(--accent-soft)"/>
<text x="665" y="56" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">처리량 기계의 핵심</text>
<text x="665" y="76" text-anchor="middle" font-size="10" fill="var(--sub)">워프가 메모리를 기다리면</text>
<text x="665" y="92" text-anchor="middle" font-size="10" fill="var(--sub)">다른 워프로 즉시 발행 —</text>
<text x="665" y="108" text-anchor="middle" font-size="10" fill="var(--sub)">지연을 동시성으로 숨긴다</text>
<path d="M280 80 V100" fill="none" stroke="var(--sub)" marker-end="url(#wg1)"/>
<rect x="40" y="104" width="480" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="280" y="122" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">레지스터 파일 (대용량)</text>
<text x="280" y="137" text-anchor="middle" font-size="10" fill="var(--sub)">상주 워프 전원의 컨텍스트 상시 보관 — 전환 비용 0의 물리적 근거</text>
<path d="M115 144 V172" fill="none" stroke="var(--sub)" marker-end="url(#wg1)"/>
<path d="M295 144 V172" fill="none" stroke="var(--sub)" marker-end="url(#wg1)"/>
<path d="M460 144 V172" fill="none" stroke="var(--sub)" marker-end="url(#wg1)"/>
<rect x="40" y="176" width="150" height="52" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="115" y="197" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">CUDA 코어</text>
<text x="115" y="214" text-anchor="middle" font-size="10" fill="var(--sub)">FP32 · INT ALU</text>
<rect x="210" y="176" width="170" height="52" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="295" y="197" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">텐서코어</text>
<text x="295" y="214" text-anchor="middle" font-size="10" fill="var(--sub)">행렬 MMA (Volta부터)</text>
<rect x="400" y="176" width="120" height="52" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="460" y="197" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">LSU</text>
<text x="460" y="214" text-anchor="middle" font-size="10" fill="var(--sub)">로드 / 스토어</text>
<path d="M460 228 V248" fill="none" stroke="var(--sub)" marker-end="url(#wg1)"/>
<rect x="40" y="252" width="480" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="280" y="270" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">셰어드 메모리 / L1</text>
<text x="280" y="285" text-anchor="middle" font-size="10" fill="var(--sub)">SM 내부 SRAM — 타일링 · 텐서코어 스테이징</text>
<path d="M520 272 H556" fill="none" stroke="var(--sub)" marker-end="url(#wg1)"/>
<rect x="560" y="252" width="220" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="670" y="270" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">L2 캐시 → HBM</text>
<text x="670" y="285" text-anchor="middle" font-size="10" fill="var(--sub)">SM 밖 · 전체 SM 공유 계층</text>
</svg>
<figcaption class="figcap">그림 — SM 내부: 워프 스케줄러가 레지스터 파일 위의 상주 워프들을 CUDA 코어·텐서코어·LSU로 팬아웃하고, LSU 아래로 셰어드 메모리–L2–HBM 계층이 이어진다</figcaption>
</figure>

## 왜 중요한가
- **LLM의 기본 기판.**
  - **학습** — 대규모 행렬곱 = 컴퓨트 바운드 → 텐서코어가 담당.
  - **추론 디코딩** — 매 토큰 파라미터·KV 캐시를 다시 읽는 대역폭 바운드 → HBM이 상한([[05-06_HBM|HBM]]의 "LLM 추론의 지배 변수"와 동전의 양면).
  - **세대 읽는 법** — "텐서코어가 얼마나 빨라졌고, 그걸 먹일 메모리 파이프가 얼마나 넓어졌나".
- **텐서코어의 등장(Volta, 2017).** 스칼라 FMA를 쌓는 대신 작은 행렬곱 자체를 하드와이어링한 전용 유닛 — GPU 안에 들어온 "행렬 가속기"다. 이후 NVIDIA 세대 경쟁의 본선은 CUDA 코어가 아니라 텐서코어의 정밀도·처리량·공급 경로가 됐다.
- **저정밀 진화(FP16 → TF32·BF16 → FP8 → FP4).**
  - **효과** — 비트를 반으로 줄이면 같은 실리콘에서 행렬 처리량 배증·메모리 사용 절반.
  - **동인** — 딥러닝이 낮은 정밀도를 견딘다는 사실이 확인될 때마다 아키텍처가 한 단계씩 내려갔다 → 수치 포맷이 아키텍처 설계 변수가 된 것.
  - **대가** — 스케일링(손실 스케일, 마이크로텐서 스케일링)이 붙는 보정 장치.
- **메모리 계층과 HBM 접점.**
  - **계층** — 레지스터 → 셰어드/L1 → L2 → HBM.
  - **병목 이동** — 텐서코어가 빨라질수록 병목은 데이터 공급으로. Hopper의 TMA(전역↔셰어드 비동기 블록 전송) 같은 전용 복사 엔진이 그 응답.
  - **PIM 트랙과의 접점** — GPU는 HBM의 최대 고객이자 PIM이 덜어 주려는 부하(대역폭 바운드 커널)의 원천 → 두 트랙이 정확히 여기서 만난다.
- **가속기 설계의 기준선.** NPU·전용 가속기 논문의 비교 대상은 거의 항상 동세대 GPU다. GPU가 매 세대 전용 유닛(텐서코어·TMA)을 흡수하며 "범용 대 전용" 경계 자체를 옮기고 있어서, 가속기 트랙은 GPU를 모르면 시작이 안 된다.

## 세대·버전
NVIDIA — Fermi부터 Ada까지는 로컬 화이트페이퍼(§1차 자료) 기준, Hopper·Blackwell은 웹 확인 수치.

| 세대 | 연도 | 대표 칩 | 핵심 도입 |
|---|---|---|---|
| Fermi | 2010 | GF100 | GPGPU 골격 완성 — 진짜 캐시 계층(L1/L2)·ECC·통합 주소 공간 |
| Kepler | 2012 | GK110 | SMX(SM당 코어 192), 동적 병렬성(GPU가 커널 스스로 발행), Hyper-Q |
| Pascal | 2016 | GP100 | HBM2 채택, NVLink(첫 전용 GPU 인터커넥트), FP16 2배속 |
| Volta | 2017 | GV100 | **텐서코어 1세대**(FP16 MMA), 독립 스레드 스케줄링(워프 내 스레드별 PC) |
| Turing | 2018 | TU102 | RT 코어(레이트레이싱 하드웨어), 텐서코어 INT8/INT4, GDDR6 |
| Ampere | 2020 | GA100 / GA102 | TF32·BF16(코드 수정 없는 가속), 2:4 구조적 희소성, MIG(GPU 분할), 비동기 복사 |
| Ada | 2022 | AD102 | FP8 텐서코어(4세대), SER(셰이더 실행 재정렬), 대형 L2 — 그래픽스 쪽 라인 |
| Hopper | 2022 | GH100 (H100) | FP8 트랜스포머 엔진(FP8/FP16 동적 혼합), TMA, 스레드블록 클러스터, SXM5 기준 SM 132·HBM3 3 TB/s |
| Blackwell | 2024 | B200 (다이 2개) | 듀얼 다이를 10 TB/s 다이 간 인터커넥트로 결합, 2세대 트랜스포머 엔진 **FP4**(마이크로텐서 스케일링), 5세대 텐서코어, HBM3E 192 GB·8 TB/s |

AMD — 2019–2020년에 컴퓨트(CDNA)와 게이밍(RDNA)으로 분리. CDNA 계열은 로컬 ISA 레퍼런스·화이트페이퍼(§1차 자료) 보유.

| 계열 | 연도 | 대표 제품 | 핵심 |
|---|---|---|---|
| CDNA 1 | 2020 | MI100 | 컴퓨트 전용 분기 시작, Matrix Core(행렬 유닛) 도입 |
| CDNA 2 | 2021 | MI200 | 듀얼 다이 MCM 패키징(NVIDIA보다 3년 선행), FP64 강화 — HPC 지향 |
| CDNA 3 | 2023 | MI300 | 3D 칩렛(연산 다이를 IO 다이 위에 적층), MI300A = CPU+GPU 통합 APU, HBM3 |
| CDNA 4 | 2025 | MI350X / MI355X | FP4·FP6 지원, HBM3E 288 GB — 추론 용량·가성비 공략 |
| RDNA 1 | 2019 | Navi 10 | 게이밍 분기, Wave32(wavefront 64→32), WGP 구조·ISA 재설계 |
| RDNA 2 | 2020 | Navi 21 | 하드웨어 레이 교차 가속(Ray Accelerator), Infinity Cache |
| RDNA 3 | 2022 | Navi 31 | 칩렛(GCD+MCD 분리), VOPD 듀얼 이슈, WMMA(행렬 명령) |
| RDNA 3.5 | 2024 | Strix 계열 APU | RDNA 3 개량, APU 통합 지향 |

<figure>
<svg viewBox="0 0 800 220" role="img" aria-label="텐서코어 정밀도 진화 릴레이 — Volta FP16에서 Blackwell FP4까지">
<defs><marker id="wg2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<text x="30" y="24" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">텐서코어 · 학습/추론 주력 포맷의 릴레이</text>
<rect x="30" y="40" width="160" height="56" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="110" y="61" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Volta · 2017</text>
<text x="110" y="77" text-anchor="middle" font-size="10" fill="var(--sub)">FP16 MMA</text>
<text x="110" y="90" text-anchor="middle" font-size="10" fill="var(--sub)">텐서코어 등장</text>
<path d="M190 68 H221" fill="none" stroke="var(--sub)" marker-end="url(#wg2)"/>
<rect x="225" y="40" width="160" height="56" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="305" y="61" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Ampere · 2020</text>
<text x="305" y="77" text-anchor="middle" font-size="10" fill="var(--sub)">TF32 · BF16</text>
<text x="305" y="90" text-anchor="middle" font-size="10" fill="var(--sub)">코드 수정 없는 가속</text>
<path d="M385 68 H416" fill="none" stroke="var(--sub)" marker-end="url(#wg2)"/>
<rect x="420" y="40" width="160" height="56" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="500" y="61" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Hopper · 2022</text>
<text x="500" y="77" text-anchor="middle" font-size="10" fill="var(--sub)">FP8 + TMA</text>
<text x="500" y="90" text-anchor="middle" font-size="10" fill="var(--sub)">정밀도와 공급을 동시에</text>
<path d="M580 68 H611" fill="none" stroke="var(--sub)" marker-end="url(#wg2)"/>
<rect x="615" y="40" width="160" height="56" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="695" y="61" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Blackwell · 2024</text>
<text x="695" y="77" text-anchor="middle" font-size="10" fill="var(--sub)">FP4</text>
<text x="695" y="90" text-anchor="middle" font-size="10" fill="var(--sub)">마이크로텐서 스케일링</text>
<text x="30" y="130" font-size="10" fill="var(--sub)">곁가지 — Turing(2018): INT8·INT4 추론 정수 경로 · Ada(2022): 그래픽스 라인에 FP8 도입 · AMD CDNA4(2025): FP4·FP6 합류</text>
<rect x="30" y="152" width="745" height="44" rx="6" fill="var(--accent-soft)"/>
<text x="402" y="171" text-anchor="middle" font-size="11" fill="var(--fg)">비트 반감 = 같은 실리콘에서 행렬 처리량 배증 + 메모리 사용 절반</text>
<text x="402" y="187" text-anchor="middle" font-size="11" fill="var(--fg)">수치 포맷이 아키텍처 설계 변수가 됐고, 스케일링 기법이 그 대가를 치른다</text>
</svg>
<figcaption class="figcap">그림 — 정밀도 릴레이: Volta FP16 → Ampere TF32·BF16 → Hopper FP8·TMA(전환점) → Blackwell FP4. 아래는 정수·그래픽스 곁가지</figcaption>
</figure>

## 현재 전선 (2026)
- **저정밀의 바닥 탐색.** FP4가 마이크로텐서 스케일링을 업고 추론 상용 구간에 진입, AMD도 CDNA 4로 FP4·FP6에 합류. 다음 질문 = "학습까지 FP8 아래로 내려가는가" + "블록 스케일링 포맷의 표준화".
- **레티클 한계 → 멀티 다이.** Blackwell의 듀얼 다이 결합, AMD의 3D 칩렛(CDNA 3부터 선행) — 단일 다이 스케일링이 끝나 패키징이 GPU 스케일링의 주역이 됐다. [[05-06_HBM|HBM]]의 2.5D 인터포저와 같은 흐름의 로직 쪽 절반.
- **설계 단위의 상승: 칩 → 랙.** NVLink/NVSwitch로 GPU 수십 개를 하나의 메모리 풀처럼 묶는 랙 스케일 시스템(GB200 NVL72 계열)이 표준 구도로 — GPU 아키텍처 경쟁이 스케일업 패브릭 경쟁과 분리 불가능해졌다.
- **메모리 공급이 실질 스펙.** 세대 교체의 체감 성능이 "HBM 몇 스택·몇 TB/s"로 읽히는 국면은 심화 — HBM4 세대의 커스텀 베이스 다이 전쟁은 [[05-06_HBM|HBM]] §현재 전선 참조.
- **역공학·개방 연구의 병행.** 벤더 화이트페이퍼가 마케팅화될수록 마이크로벤치 실측(Jia, Luo)의 가치가 오르고, RTL까지 여는 오픈 GPGPU(Vortex)가 연구용 대안으로 성장 — 아래 계보 참조.

## 계보·논문 연결
  - **계보 1 "공개 발표 축 ↔ 역공학 실측 축"**: 위 세대 표의 공식 서사(Tesla/Lindholm 2008 SIMT 원전 → 핫칩스 Turing·A100·Hopper·Blackwell·GB10)와, 그것을 마이크로벤치로 검증하는 실측 축(Wong 2010 → Jia 2018 Volta 해부 → Luo 2024 Hopper 실측)의 병주. 화이트페이퍼를 읽을 때 반대편 축으로 교차 검증하는 구조.
  - **계보 2 "시뮬레이터"**: GPGPU-Sim(2009) → 텐서코어 모델링(Raihan 2019) → Accel-Sim(2020) → Vortex(2021, RISC-V 오픈 GPGPU) — 실측 축이 보정 입력으로 합류.
  - **계보 3 "워프·발산 관리"**: §무엇인가의 발산 문제를 다루는 축 — DWF(2007) → LargeWarps(2011) → CCWS(2012), 그래픽스 다리로 Aila(2009).

## 1차 자료

### NVIDIA 화이트페이퍼 8종 (Fermi–Ada)
- NVIDIA Fermi whitepaper — GPGPU 골격의 원전: 캐시 계층·ECC·통합 주소 공간.
- NVIDIA Kepler GK110 whitepaper — SMX·동적 병렬성·Hyper-Q.
- NVIDIA Pascal P100 whitepaper — HBM2·NVLink 도입 원전, FP16 2배속.
- NVIDIA Volta V100 whitepaper — **텐서코어 1세대 원전** + 독립 스레드 스케줄링.
- NVIDIA Turing whitepaper — RT 코어·INT8/INT4 텐서코어·GDDR6.
- NVIDIA Ampere A100 whitepaper — TF32·구조적 희소성·MIG — 현대 데이터센터 GPU의 골격.
- NVIDIA Ampere GA102 whitepaper — 같은 세대 게이밍 라인(2×FP32·GDDR6X) — A100과의 분화 비교용.
- NVIDIA AdaLovelace whitepaper — FP8 텐서코어·SER.

### AMD ISA 레퍼런스 7종
- AMD CDNA2 MI200 ISA — MI200(듀얼 다이 MCM) 명령어 셋.
- AMD CDNA3 MI300 ISA — MI300(3D 칩렛·APU) 명령어 셋.
- AMD CDNA4 ISA — CDNA 4(FP4·FP6 세대) 명령어 셋.
- AMD RDNA1 ISA — RDNA 분기 원점: Wave32·WGP 재설계.
- AMD RDNA2 ISA — 레이 교차 명령 추가 세대.
- AMD RDNA3 ISA — VOPD 듀얼 이슈·WMMA 행렬 명령.
- AMD RDNA3.5 ISA — RDNA 3 개량판(APU 지향).

### AMD 화이트페이퍼·제품 자료
- AMD CDNA4 whitepaper — CDNA 4 아키텍처 화이트페이퍼(FP4·FP6·HBM3E 근거 문서).
- AMD MI350X GPU — MI350X 제품 자료.
- AMD MI350X platform — MI350X 플랫폼(노드 구성) 자료.
- AMD MI355X GPU — MI355X 데이터시트(HBM3E 288 GB 근거 문서).
