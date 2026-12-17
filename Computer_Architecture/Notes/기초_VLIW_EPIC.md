---
id: 기초_VLIW_EPIC
title: VLIW · EPIC — 컴파일러가 병렬성을 미리 정하는 설계
type: concept
domain: [fundamentals]
status: draft
related: ["기초_병렬성_ILP_TLP_DLP", "00_CPU_마이크로아키텍처", "01_DSA_도메인특화아키텍처"]
source: ["CA:AQA Appendix H (Hardware and Software for VLIW and EPIC)", "Study/CS/Computer_Architecture/_Books/Computer Architecture - A Quantitative Approach/Computer Architecture_ A Quantitative Approach 6th Edition.pdf"]
---

# VLIW · EPIC — 컴파일러가 병렬성을 미리 정하는 설계

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 컴파일 시점에 정하는 ILP

VLIW는 여러 연산을 넓은 명령어의 slot에 배치하고, 어떤 연산을 함께 issue할지 컴파일러가 미리 정하는 방식이다. 컴파일러는 데이터 의존성과 기능 유닛·지연 제약을 지켜야 한다. 독립 연산이 부족하면 slot이 비거나 NOP가 늘어난다. *CA:AQA 6e Appendix H* (PDF p.1103)

예를 들어 독립적인 `a=b+c`와 `d=e*f`는 다른 기능 유닛에 함께 배치할 수 있지만, `g=a+1`은 a가 준비된 뒤 실행해야 한다. 컴파일러는 loop unrolling·software pipelining으로 반복 사이의 독립 연산을 찾아 묶는다. 레지스터 압박·코드 크기·prologue/epilogue 비용이 뒤따른다.

<figure>
<svg viewBox="0 0 760 210" role="img" aria-label="VLIW의 컴파일 시점 고정 번들과 OoO의 실행 시점 동적 스케줄링 비교">
<text x="20" y="20" font-size="12" font-weight="700" fill="var(--fg)">VLIW — 컴파일러가 번들을 미리 고정</text>
<rect x="20" y="30" width="700" height="50" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="32" y="40" width="160" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="112" y="59">slot0: a=b+c</text>
  <rect x="200" y="40" width="160" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/><text x="280" y="59">slot1: d=e*f</text>
  <rect x="368" y="40" width="160" height="30" fill="var(--sub)" fill-opacity="0.15" stroke="var(--sub)" stroke-dasharray="3 3"/><text x="448" y="59">slot2: NOP</text>
  <rect x="536" y="40" width="160" height="30" fill="var(--sub)" fill-opacity="0.15" stroke="var(--sub)" stroke-dasharray="3 3"/><text x="616" y="59">slot3: NOP</text>
</g>
<text x="370" y="92" text-anchor="middle" font-size="8.5" fill="var(--sub)">독립 연산이 2개뿐이면 나머지 slot은 비어서 NOP로 채워짐 — 런타임 스케줄러 없음</text>
<text x="20" y="128" font-size="12" font-weight="700" fill="var(--fg)">OoO — 실행 중 준비된 명령부터 포트에 동적 발행</text>
<rect x="20" y="138" width="700" height="50" fill="var(--inset)" stroke="var(--line-2)"/>
<g font-size="9.5" text-anchor="middle" fill="var(--fg)">
  <rect x="32" y="148" width="150" height="30" fill="var(--cmp)" fill-opacity="0.25" stroke="var(--cmp)"/><text x="107" y="167">예약스테이션</text>
  <rect x="200" y="148" width="130" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="265" y="167">포트0: a=b+c</text>
  <rect x="350" y="148" width="130" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="415" y="167">포트1: d=e*f</text>
  <rect x="500" y="148" width="130" height="30" fill="var(--mem)" fill-opacity="0.25" stroke="var(--mem)"/><text x="565" y="167">포트2: 다른 스레드/명령</text>
</g>
<text x="370" y="200" text-anchor="middle" font-size="8.5" fill="var(--sub)">빈 포트는 뒤에 있던 다른 독립 명령으로 채울 수 있음 — 하드웨어가 매 사이클 재판단</text>
</svg>
<figcaption class="figcap">그림 — VLIW는 빈 slot을 못 채우면 그대로 NOP(위), OoO는 뒤쪽 명령까지 당겨와 빈 포트를 채울 여지가 있다(아래)</figcaption>
</figure>

## OoO와의 비교

[[00_CPU_마이크로아키텍처]]의 OoO는 실행 중 readiness를 보고 issue 순서를 정한다. VLIW는 그 결정의 큰 부분을 컴파일러로 옮겨 복잡한 동적 스케줄러 비용을 줄인다. 다만 실제 VLIW에도 cache miss를 위한 stall·interlock 등 동적 제어는 존재할 수 있다. 모든 런타임 제어가 사라진다고 이해하면 안 된다.

정적 스케줄은 예측 가능한 loop에서 유리하다. 반면 pointer alias·불규칙한 cache miss·분기 결과가 실행 중에 결정되면 보수적인 배치나 보상 코드가 필요하다. trace scheduling은 자주 실행되는 경로를 넓게 묶고 다른 경로의 의미를 보상 코드로 유지한다.

## EPIC와 Itanium

EPIC는 명시적 병렬성에 predication·speculative load·rotating register 등 컴파일러 지원 기법을 결합했다. Itanium의 bundle template와 stop은 명령 그룹·의존성 경계를 표현한다. predicate로 분기를 줄여도 실행 자원·코드 크기 비용까지 없어지지는 않는다.

Itanium의 범용 시장 부진을 “매 세대 바이너리를 반드시 재컴파일해야 했기 때문” 하나로 설명할 수는 없다. 고전 VLIW의 구현 의존적 스케줄 문제를 줄이려는 ISA 장치가 있었고 기존 바이너리 실행과 최적 성능의 조건도 다르다. 런타임 불확실성을 정적으로 처리하는 부담, 컴파일러 난도, 코드 팽창, 기존 소프트웨어·x86-64 생태계와의 경쟁을 함께 봐야 한다. 인과별 기여율은 이 노트에서 확정하지 않는다.

## 남아 있는 설계 원리

DSP와 일부 가속기는 연산 지연·메모리 접근을 제어하기 쉬워 정적 스케줄의 이점을 활용한다. [[01_DSA_도메인특화아키텍처]]의 array 매핑·명시적 데이터 이동과 닮은 점이 있지만 모든 DSA가 VLIW ISA를 쓰는 것은 아니다. [[기초_병렬성_ILP_TLP_DLP]]에서는 이를 ILP를 노출하는 한 구현 방식으로 놓는다.

## TODO(검증 필요)

- Itanium bundle·stop·speculative load 예를 원문 명령열로 대조한다.
- 시장 실패 원인의 비중은 당시 성능 평가·컴파일러 자료·산업 기록을 추가 확인한 뒤 서술한다.
