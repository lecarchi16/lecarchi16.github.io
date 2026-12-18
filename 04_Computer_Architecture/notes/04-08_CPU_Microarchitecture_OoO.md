---
id: 04-08_CPU_Microarchitecture_OoO
title: CPU 마이크로아키텍처 — 비순차(OoO) 실행 엔진
type: concept
domain: [processor]
status: draft
---

# CPU 마이크로아키텍처 — 비순차(OoO) 실행 엔진
프로그램은 순차로 쓰였지만 하드웨어는 순서를 무시한다: 분기예측으로 명령 공급을 끊기지 않게 하고(인오더 프런트엔드), 리네이밍·스케줄러로 데이터가 준비된 순서대로 실행한 뒤(비순차 백엔드), ROB로 다시 프로그램 순서로 커밋해 겉모습을 복원하는 현대 고성능 CPU의 실행 구조.

## 무엇인가
- **ISA의 약속** — 명령이 한 줄씩 순서대로 실행되는 것처럼 보이는 **순차 의미론**.
- **문제** — 실제 명령 스트림에는 독립 명령이 섞여 있고 캐시 미스 한 번에 수백 사이클이 비므로, 순서를 지키며 기다리는 코어는 자원을 놀린다.
- **비순차 실행의 답** — **겉(페치·커밋)은 프로그램 순서, 속(실행)은 데이터 준비 순서.** 이 이중성을 위해 코어는 세 구역으로 나뉜다.

- **프런트엔드 (인오더)** — 명령 공급기.
  - **파이프라인** — **분기예측기**(방향 예측 + BTB의 목표 주소 예측)가 다음 페치 주소를 투기적으로 결정 → **페치**가 I-캐시에서 명령을 끌어옴 → **디코드**가 내부 형식으로 변환.
  - **x86 부담** — 가변 길이 명령을 μop로 쪼개는 단계가 추가로 무겁다(μop 캐시·디코드 클러스터가 이 비용의 우회로).
  - **왜 결정적** — 예측이 틀리면 그 뒤에서 실행된 모든 것이 버려진다 → 파이프라인이 깊고 넓을수록 예측 정확도가 곧 성능.
- **백엔드 (비순차)** — 실행 본체.
  - **리네이밍** — 아키텍처 레지스터를 물리 레지스터로 재사상해 가짜 의존성(WAR·WAW) 제거.
  - **스케줄러**(예약 스테이션) — 피연산자가 준비된 명령부터 순서 무시로 **실행 포트**(정수 ALU·분기·FP/SIMD·로드/스토어 AGU)에 발행.
  - **ROB**(리오더 버퍼) — 모든 결과가 모여 프로그램 순서로만 커밋 → 정밀 예외·투기 복구가 여기서 성립. ROB 크기 = 코어가 한 번에 내다보는 명령 윈도.
- **메모리 서브시스템** — **LSQ**(로드/스토어 큐)가 메모리 의존성을 관리.
  - **동작** — 스토어는 커밋 전까지 버퍼 대기, 로드는 앞선 스토어와의 주소 충돌 검사(store-to-load 포워딩), 그 아래 L1D–L2–L3 캐시 계층·프리페처.
  - **MLP** — OoO 윈도가 깊을수록 동시에 띄울 수 있는 미스 수가 늘어 메모리 지연을 겹쳐 숨긴다.

<figure>
<svg viewBox="0 0 800 440" role="img" aria-label="CPU 칩 안의 코어 포함 구조와, 코어 하나의 리네임·ROB 동작 확대">
<defs><marker id="wcs0" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<!-- 왼쪽: 칩 전체 -->
<rect x="16" y="28" width="404" height="400" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="28" y="48" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">CPU 칩</text>
<rect x="28" y="60" width="24" height="252" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="40" y="186" text-anchor="middle" font-size="10" fill="var(--fg)" transform="rotate(-90 40 186)">코어 N</text>
<text x="64" y="190" text-anchor="middle" font-size="12" fill="var(--sub)">⋯</text>
<rect x="76" y="60" width="24" height="252" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="88" y="186" text-anchor="middle" font-size="10" fill="var(--fg)" transform="rotate(-90 88 186)">코어 2</text>
<rect x="106" y="60" width="24" height="252" rx="4" fill="var(--card)" stroke="var(--line-2)"/>
<text x="118" y="186" text-anchor="middle" font-size="10" fill="var(--fg)" transform="rotate(-90 118 186)">코어 1</text>
<rect x="140" y="60" width="268" height="252" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<rect x="140" y="60" width="268" height="22" rx="6" fill="var(--accent-soft)"/>
<text x="274" y="75" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">코어 0</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="150" y="90" width="248" height="22" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="274" y="105">프런트엔드 — 분기예측 · L1I · 디코드 · μop 캐시</text>
  <rect x="150" y="117" width="248" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="274" y="132">리네임 / 할당 (RAT · ROB 항목 배정)</text>
  <rect x="150" y="144" width="248" height="22" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="274" y="159">스케줄러 (예약 스테이션)</text>
  <rect x="150" y="171" width="248" height="22" rx="4" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="274" y="186">실행 포트 — ALU · FP/SIMD · 분기 · AGU</text>
  <rect x="150" y="198" width="248" height="22" rx="4" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="274" y="213">ROB — 프로그램 순서로 커밋</text>
  <rect x="150" y="225" width="248" height="22" rx="4" fill="var(--inset)" stroke="var(--line-2)"/><text x="274" y="240">LSQ (로드/스토어 큐)</text>
  <rect x="150" y="252" width="248" height="22" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="274" y="267">L1 데이터 캐시</text>
  <rect x="150" y="279" width="248" height="22" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="274" y="294">L2 캐시 (코어 전용)</text>
  <rect x="28" y="322" width="380" height="24" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="218" y="338">코어 간 연결망 (링 · 메시)</text>
  <rect x="28" y="354" width="380" height="24" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="218" y="370">공유 L3 캐시 (LLC, 코어마다 슬라이스 하나)</text>
  <rect x="28" y="386" width="222" height="30" rx="4" fill="var(--mem)" fill-opacity="0.35" stroke="var(--mem)"/><text x="139" y="405">메모리 컨트롤러 → DRAM</text>
  <rect x="258" y="386" width="150" height="30" rx="4" fill="var(--card)" stroke="var(--line-2)"/><text x="333" y="405">PCIe · I/O</text>
</g>
<!-- 확대 표시 -->
<path d="M398 117 L440 28" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<path d="M398 220 L440 428" fill="none" stroke="var(--accent)" stroke-dasharray="4 3"/>
<!-- 오른쪽: 리네임과 ROB -->
<rect x="440" y="28" width="344" height="400" rx="8" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="452" y="48" font-size="10" letter-spacing="1.5" font-weight="700" fill="var(--sub)">확대 — 리네임과 ROB</text>
<rect x="456" y="60" width="312" height="74" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="468" y="77" font-size="10" font-weight="700" fill="var(--fg)">명령 (프로그램 순서)</text>
<text x="468" y="95" font-size="10" fill="var(--fg)">I1: r1 ← r2 + r3</text>
<text x="468" y="111" font-size="10" fill="var(--fg)">I2: r4 ← load [r1]</text><text x="620" y="111" font-size="9" fill="var(--sub)">캐시 미스</text>
<text x="468" y="127" font-size="10" fill="var(--fg)">I3: r1 ← r5 × 2</text><text x="620" y="127" font-size="9" fill="var(--sub)">r1을 다시 씀 (WAW)</text>
<rect x="456" y="146" width="148" height="118" rx="5" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="468" y="163" font-size="10" font-weight="700" fill="var(--fg)">RAT (아키텍처 → 물리)</text>
<g font-size="10" fill="var(--fg)">
  <text x="468" y="183">r1 → p9</text><text x="530" y="183" font-size="9" fill="var(--sub)">p1 → p7 → p9</text>
  <text x="468" y="199">r2 → p2</text>
  <text x="468" y="215">r3 → p3</text>
  <text x="468" y="231">r4 → p8</text>
  <text x="468" y="247">r5 → p5</text>
</g>
<rect x="616" y="146" width="152" height="54" rx="5" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/>
<text x="628" y="163" font-size="10" font-weight="700" fill="var(--fg)">프리 리스트</text>
<text x="628" y="185" font-size="10" fill="var(--fg)">p10 · p11 · p12 …</text>
<text x="616" y="224" font-size="9" fill="var(--sub)">같은 r1이어도 I1 → p7, I3 → p9</text>
<text x="616" y="240" font-size="9" fill="var(--sub)">WAW 의존성이 사라진다</text>
<rect x="456" y="276" width="312" height="104" rx="5" fill="var(--card)" stroke="var(--line-2)"/>
<text x="468" y="293" font-size="10" font-weight="700" fill="var(--fg)">ROB (오래된 것 → 최신)</text>
<g font-size="10" text-anchor="middle" fill="var(--fg)">
  <rect x="464" y="302" width="96" height="44" rx="4" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="512" y="320">I1 · p7</text><text x="512" y="336" font-size="9">완료 ✓</text>
  <rect x="566" y="302" width="96" height="44" rx="4" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="614" y="320">I2 · p8</text><text x="614" y="336" font-size="9">미스 대기</text>
  <rect x="668" y="302" width="92" height="44" rx="4" fill="var(--cmp)" fill-opacity="0.3" stroke="var(--cmp)"/><text x="714" y="320">I3 · p9</text><text x="714" y="336" font-size="9">완료 ✓</text>
</g>
<text x="512" y="366" text-anchor="middle" font-size="9" fill="var(--sub)">head — 커밋 위치</text>
<text x="714" y="366" text-anchor="middle" font-size="9" fill="var(--sub)">tail — 새 항목</text>
<text x="456" y="400" font-size="9.5" fill="var(--sub)">I1은 커밋하면서 이전 r1의 p1을 프리 리스트에 돌려준다.</text>
<text x="456" y="416" font-size="9.5" fill="var(--sub)">I3은 끝났어도 I2가 커밋될 때까지 기다린다 — 겉보기 순서 유지.</text>
</svg>
<figcaption class="figcap">그림 — CPU 칩 → 코어 → 코어 안 블록으로 들어가는 포함 구조. 오른쪽은 리네임이 같은 아키텍처 레지스터를 서로 다른 물리 레지스터로 나눠 WAW를 없애고, ROB가 완료 순서와 상관없이 프로그램 순서로만 커밋하는 모습</figcaption>
</figure>

**x86 대 ARM·RISC-V 지형.**
- **프런트엔드에서 갈림** — x86은 가변 길이 디코드가 병목이라 μop 캐시·클러스터 디코드(Zen 5의 2×4)로 우회, 고정 길이인 ARM은 디코더를 그냥 넓힌다(Cortex-X925 10-wide 디코드).
- **메모리 모델** — x86은 TSO라 LSQ가 강한 순서를 지켜야 하고, ARM·RISC-V(RVWMO)는 약한 모델이라 재배열 여지가 크다.
- **백엔드는 수렴** — 리네임–스케줄러–ROB 골격은 세 진영이 사실상 수렴 → 성능을 가르는 것은 ISA가 아니라 마이크로아키텍처.
- **RISC-V의 고유 가치** — 성능이 아니라 **RTL이 열려 있다는 것**: BOOM·XiangShan은 이 문서의 모든 블록을 소스로 읽고 고칠 수 있는 실물.

<figure>
<svg viewBox="0 0 800 300" role="img" aria-label="비순차 실행 파이프라인 공간 배치">
<defs><marker id="wcp1" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="36" width="132" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="82" y="52" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">분기예측</text>
<text x="82" y="67" text-anchor="middle" font-size="10" fill="var(--sub)">BTB·방향 예측</text>
<path d="M82 76 V84" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="16" y="88" width="132" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="82" y="104" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">페치</text>
<text x="82" y="119" text-anchor="middle" font-size="10" fill="var(--sub)">I-캐시·페치 큐</text>
<path d="M82 128 V136" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="16" y="140" width="132" height="40" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="82" y="156" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">디코드</text>
<text x="82" y="171" text-anchor="middle" font-size="10" fill="var(--sub)">x86은 μop로 변환</text>
<path d="M148 160 H184" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="188" y="132" width="116" height="56" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="246" y="155" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">리네임</text>
<text x="246" y="171" text-anchor="middle" font-size="10" fill="var(--sub)">가짜 의존성 제거</text>
<path d="M304 160 H324" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="328" y="124" width="124" height="72" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="390" y="148" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">스케줄러</text>
<text x="390" y="164" text-anchor="middle" font-size="10" fill="var(--sub)">준비된 명령부터</text>
<text x="390" y="179" text-anchor="middle" font-size="10" fill="var(--sub)">순서 무시 발행</text>
<path d="M452 160 C 468 160, 474 64, 490 64" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<path d="M452 160 C 468 160, 474 104, 490 104" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<path d="M452 160 C 468 160, 474 144, 490 144" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<path d="M452 160 C 468 160, 474 184, 490 184" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="490" y="48" width="132" height="32" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="556" y="68" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">정수 ALU</text>
<rect x="490" y="88" width="132" height="32" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="556" y="108" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">FP·SIMD</text>
<rect x="490" y="128" width="132" height="32" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="556" y="148" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">분기 유닛</text>
<rect x="490" y="168" width="132" height="32" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="556" y="188" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">로드/스토어 AGU</text>
<path d="M622 64 H660" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<path d="M622 104 H660" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<path d="M622 144 H660" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<path d="M622 184 H660" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="664" y="48" width="120" height="152" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="724" y="105" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">ROB</text>
<text x="724" y="123" text-anchor="middle" font-size="10" fill="var(--sub)">결과 대기·정렬</text>
<text x="724" y="139" text-anchor="middle" font-size="10" fill="var(--sub)">프로그램 순서로</text>
<text x="724" y="154" text-anchor="middle" font-size="10" fill="var(--sub)">커밋 (인오더)</text>
<path d="M556 128 C 556 20, 200 12, 84 34" fill="none" stroke="var(--accent)" stroke-dasharray="4 3" marker-end="url(#wcp1)"/>
<text x="230" y="44" font-size="10" fill="var(--sub)">오예측 → 프런트엔드 플러시·재조향</text>
<path d="M556 200 V216" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="490" y="220" width="132" height="48" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="556" y="240" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">LSQ</text>
<text x="556" y="256" text-anchor="middle" font-size="10" fill="var(--sub)">로드/스토어 큐</text>
<text x="363" y="213" text-anchor="middle" font-size="9" fill="var(--sub)">캐시 계층 — 미스는 바깥으로</text>
<path d="M490 244 H454" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="334" y="226" width="120" height="36" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="394" y="248" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">L1 D-캐시</text>
<path d="M334 244 H308" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="214" y="226" width="90" height="36" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="259" y="248" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">L2</text>
<path d="M214 244 H188" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<rect x="104" y="226" width="80" height="36" rx="5" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="144" y="248" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">L3</text>
<path d="M104 244 H56" fill="none" stroke="var(--sub)" marker-end="url(#wcp1)"/>
<text x="16" y="247" font-size="10" fill="var(--sub)">DRAM</text>
<rect x="16" y="274" width="768" height="26" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="291" text-anchor="middle" font-size="11" fill="var(--fg)">겉은 프로그램 순서(페치·커밋), 속은 데이터 준비 순서(실행) — 그 사이를 리네임·스케줄러·ROB·LSQ가 중개</text>
</svg>
<figcaption class="figcap">그림 — OoO 파이프라인 공간 배치: 인오더 프런트엔드 → 리네임 → 스케줄러의 실행 포트 팬아웃 → ROB 인오더 커밋. AGU 아래 LSQ와 캐시 계층이 메모리 쪽 절반</figcaption>
</figure>

## 왜 중요한가 — 아키텍처 관점
- **모든 가속기 시스템의 호스트.** GPU·NPU가 아무리 빨라도 커널 런치·데이터 준비·직렬 구간은 CPU 몫이고, Amdahl 법칙대로 가속기가 빨라질수록 남는 직렬 구간 = CPU가 시스템 상한을 결정한다. 가속기 아키텍트에게 CPU는 "경쟁 상대"가 아니라 반드시 이해해야 하는 기준 부품.
- **메모리 월을 숨기는 기법들의 본진.** OoO 윈도 깊이(=동시 아웃스탠딩 미스 수, MLP), 하드웨어 프리페처, 미스 중 선행 실행(Runahead 계보) — 전부 "CPU가 메모리 지연을 은닉하는 법"이라는 한 질문의 답들이다.
- **성능 분석의 기준 좌표계.** IPC, 인텔 Top-down 분석(프런트엔드 바운드 / 오예측 / 백엔드 바운드 / 리타이어링)이 전부 이 문서의 블록 구분 위에 정의된다 — 병목이 어느 구역인지 말할 수 있어야 최적화든 가속기 오프로드 판단이든 시작된다.
- **gem5 실험(Plan A)과 직결.**
  - **모델** — gem5 O3CPU가 이 구조를 그대로 모델링(Fetch–Decode–Rename–IEW–Commit 스테이지).
  - **손잡이** — ROB 깊이·발행 폭·예측기 종류가 전부 설정 파라미터 → 본문 개념 하나하나가 실험 손잡이.

## 세대·버전 — 대표 마이크로아키텍처
폭·ROB는 벤더 공개 문서 기준(미공개는 —).

| 계열 | 마이크로아키텍처 (연도) | 폭 | ROB | 핵심 변화 |
|---|---|---|---|---|
| Intel | P6 / Pentium Pro (1995) | 3-wide 디코드 | 40 | 인텔 최초 OoO 상용화 — x86을 μop로 변환해 리네임+RS+ROB 골격으로 실행. 이후 모든 인텔 코어의 원형 |
| Intel | Skylake (2015) | 4-wide | 224 | μop 캐시 중심 프런트엔드의 성숙판. 파생판이 수년간 클라이언트·서버 주력을 지킨 장수 기준점 |
| Intel | Golden Cove (2021) | 6-wide 디코드 | 512 | Alder Lake P코어 — 디코드·윈도 대확폭, P+E 하이브리드 시대 개막 |
| Intel | Panther Lake (2025 발표) | — | — | Intel 18A 공정 첫 클라이언트, Cougar Cove P코어 + Darkmont E코어 (로컬: Intel PantherLake TechTour2025) |
| AMD | Zen 1 (2017) | 4-wide 디코드 | 192 | 불도저 계열 폐기 후 백지 재설계 — μop 캐시·SMT 도입, 이후 Zen 릴레이(Zen2 칩렛화)의 출발점 |
| AMD | Zen 5 (2024) | 8-wide 디스패치 | 448 | 듀얼 디코드 클러스터(2×4)로 x86 디코드 병목 우회, 풀 512비트 AVX-512 데이터패스 (로컬: AMD Zen5 SOG 58455) |
| 오픈 | BOOM → SonicBOOM (2015 → 2020) | — | — | 버클리 Chisel 기반 오픈소스 OoO의 학술 표준. BOOMv2(2017)는 물리설계 교훈, SonicBOOM은 성능 대폭 개선판 |
| 오픈 | CVA6 / Ariane (2019) | — | — | ETH의 64비트 인오더 6단 코어 — OoO의 비용·이득을 재는 대조군 |
| 오픈 | XiangShan (2021 공개) | — | — | 중국과학원 ICT의 고성능 지향 오픈소스 RISC-V — 애자일 개발 방법론, 난후·쿤밍후로 세대 갱신 |

## 현재 전선 (2026)
- **폭의 경쟁과 디코드 우회.** 코어 폭이 세대마다 증가(위 표의 3→4→6→8 추세) — x86은 가변 길이 디코드가 걸림돌이라 μop 캐시·클러스터 디코드로 우회, ARM은 고정 길이 이점으로 디코더를 직접 넓힘(Cortex-X925 10-wide). "얼마나 넓히는 게 남는 장사인가"가 전력 제약 아래 다시 열린 질문.
- **하이브리드 코어의 보편화.** Alder Lake(2021)의 P+E 이후 인텔 클라이언트는 전부 하이브리드, AMD도 컴팩트 코어(Zen 4c·5c)로 밀도 축을 분리했다. 스케줄링(OS·스레드 디렉터)이 마이크로아키텍처 문제로 편입.
- **서버의 병목은 프런트엔드.** 데이터센터 워크로드의 거대 코드 풋프린트가 I-캐시·BTB를 넘치게 해, 명령 프리페치(Twig·PDIP)·대용량 최종단 예측기(LLBP) 연구가 활발.
- **투기 부채널의 상수화.** Spectre·Meltdown(2018 공개) 이후 투기 실행 자체가 보안 표면이 됐다. 예측기 격리·플러시·펜스 비용이 이제 신규 설계의 고정 제약.
- **오픈소스 고성능화.** XiangShan·SonicBOOM 덕에 OoO 코어를 RTL 수준에서 검증·개조하는 연구가 가능해졌다 — 시뮬레이터(gem5)와 실물 RTL의 이중 트랙이 학계 표준 방법론으로 정착 중.

<figure>
<svg viewBox="0 0 800 210" role="img" aria-label="분기예측 진화 릴레이">
<defs><marker id="wcp2" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/></marker></defs>
<rect x="16" y="36" width="136" height="46" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="84" y="55" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">Smith 2비트</text>
<text x="84" y="71" text-anchor="middle" font-size="10" fill="var(--sub)">1981 · 포화 카운터</text>
<path d="M152 59 H170" fill="none" stroke="var(--sub)" marker-end="url(#wcp2)"/>
<rect x="174" y="36" width="136" height="46" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="242" y="55" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">2레벨 적응형</text>
<text x="242" y="71" text-anchor="middle" font-size="10" fill="var(--sub)">Yeh-Patt 1991</text>
<path d="M310 59 H328" fill="none" stroke="var(--sub)" marker-end="url(#wcp2)"/>
<rect x="332" y="36" width="136" height="46" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="400" y="55" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">gshare</text>
<text x="400" y="71" text-anchor="middle" font-size="10" fill="var(--sub)">McFarling 1993</text>
<path d="M468 59 H486" fill="none" stroke="var(--sub)" marker-end="url(#wcp2)"/>
<rect x="490" y="36" width="136" height="46" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="558" y="55" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">퍼셉트론</text>
<text x="558" y="71" text-anchor="middle" font-size="10" fill="var(--sub)">Jiménez 2001</text>
<path d="M626 59 H644" fill="none" stroke="var(--sub)" marker-end="url(#wcp2)"/>
<rect x="648" y="36" width="136" height="46" rx="6" fill="var(--card)" stroke="var(--accent)" stroke-width="1.5"/>
<text x="716" y="55" text-anchor="middle" font-size="12" font-weight="700" fill="var(--fg)">TAGE</text>
<text x="716" y="71" text-anchor="middle" font-size="10" fill="var(--sub)">Seznec 2006</text>
<text x="84" y="102" text-anchor="middle" font-size="10" fill="var(--sub)">결과의 관성 기억</text>
<text x="242" y="102" text-anchor="middle" font-size="10" fill="var(--sub)">히스토리 패턴 학습</text>
<text x="400" y="102" text-anchor="middle" font-size="10" fill="var(--sub)">히스토리+PC 해시</text>
<text x="558" y="102" text-anchor="middle" font-size="10" fill="var(--sub)">긴 히스토리 가중 합</text>
<text x="716" y="102" text-anchor="middle" font-size="10" fill="var(--sub)">여러 히스토리 길이 병렬</text>
<text x="716" y="116" text-anchor="middle" font-size="10" fill="var(--sub)">태그 일치 최장 우선</text>
<rect x="16" y="138" width="768" height="56" rx="6" fill="var(--accent-soft)"/>
<text x="400" y="160" text-anchor="middle" font-size="11" fill="var(--fg)">실물 채택 — AMD가 Zen 2부터 TAGE 2차 예측기를 공개, 분기예측 챔피언십(CBP) 우승작도 TAGE-SC-L 계열</text>
</svg>
<figcaption class="figcap">그림 — 분기예측 진화 릴레이: 2비트 관성에서 히스토리 패턴·해시·신경망을 거쳐 가변 길이 히스토리의 TAGE로. 01_CPU 지도 계보 1의 압축판</figcaption>
</figure>

## 계보·논문 연결
- 관련 논문: 본문 블록별 원전 — 리네이밍=Tomasulo(1967), ROB=Smith 정밀 인터럽트(1985), 상용 조립 실물=P6(1996)·Alpha 21264(1999), 예측기=Smith(1981)부터 TAGE(2006)·LLBP(2024)까지, 오픈 코어=BOOM·SonicBOOM·CVA6.

## 1차 자료
- **인텔 공식**
  - Intel SDM combined 325462 — 소프트웨어 개발자 매뉴얼 합본. ISA 계약(명령·레지스터·모드·시스템 프로그래밍)을 확인할 때 여는 문서.
  - Intel OptManual V1 rev050 — 최적화 매뉴얼 1권. 인텔 코어별 마이크로아키텍처 해설·코딩 권고 — 표의 인텔 행 내부 구조를 볼 때.
  - Intel OptManual V2 rev050 — 최적화 매뉴얼 2권. 명령별 레이턴시·처리량·포트 배치 수치를 찾을 때.
  - Intel ISA extensions rev060 — 미래 ISA 확장 선공개 레퍼런스. 아직 SDM에 없는 신규 확장 스펙 확인용.
  - Intel PantherLake TechTour2025 — Panther Lake 발표 슬라이드. 표의 Panther Lake 행 근거.
- **AMD 공식**
  - AMD64 APM combined 40332 — AMD64 아키텍처 프로그래머 매뉴얼 합본. AMD 쪽 ISA 계약 확인용.
  - AMD Zen5 SOG 58455 — Zen 5 소프트웨어 최적화 가이드. 표의 Zen 5 행(디코드 클러스터·포트 구성) 근거.
- **Agner Fog 실측 5종** (벤더가 공개 안 하는 내부 구조의 리버스엔지니어링 정본)
  - AgnerFog microarchitecture — 인텔·AMD 코어 내부 구조 실측 해설. 벤더 문서와 실물의 간극을 볼 때.
  - AgnerFog instruction tables — 코어별 명령 레이턴시·μop 분해 실측 표. 특정 명령의 실제 비용을 찾을 때.
  - AgnerFog optimizing assembly — 어셈블리 수준 최적화. 포트·의존성 감각을 코드에 적용할 때.
  - AgnerFog optimizing cpp — C++ 수준 최적화. 마이크로아키텍처 지식을 고수준 코드로 번역할 때.
  - AgnerFog calling conventions — ABI·호출 규약 정리. 컴파일러 출력·스택 프레임을 읽을 때.
- **RISC-V**
  - RISCV riscv-spec — RISC-V 비특권 ISA 스펙. BOOM·CVA6·XiangShan이 구현하는 계약 원문.
