---
id: 09-01_Interconnection_Networks
title: 인터커넥션 네트워크 — 토폴로지 · 라우팅
type: concept
domain: [fundamentals]
status: draft
related: ["04-04_Parallelism_ILP_TLP_DLP", "11-05_Datacenter_Architecture", "09-06_Scale_Up_Fabric"]
source: ["COD RISC-V 2e §6.9~6.10", "CA:AQA Appendix F (Interconnection Networks)", "Study/CS/Computer_Architecture/_Books/Computer Architecture - A Quantitative Approach/Computer Architecture_ A Quantitative Approach 6th Edition.pdf"]
---

# 인터커넥션 네트워크 — 토폴로지 · 라우팅

> AI 초안, 사람 검증 전. 개념 설명과 예시는 보강했으며, 추가 원문 대조·실측 항목은 마지막 TODO에 구분했다.

## 토폴로지에서 보는 비용

토폴로지는 연결의 모양, 라우팅은 경로 선택, 흐름 제어는 다음 buffer로 언제 보낼지의 규칙이다. 같은 모양도 라우팅·buffer·중재 방식에 따라 성능이 달라진다. *CA:AQA 6e Appendix F* (PDF p.949)

| 구조 | 장점 | 주된 비용 |
|---|---|---|
| 공유 버스 | 단순한 연결·broadcast | 공유 대역폭·전기 부하 |
| 링 | 낮은 노드 차수 | 먼 노드의 hop·공유 구간 |
| 2D mesh | 규칙적 물리 배치 | 지름·중앙 혼잡 |
| torus | wrap-around로 hop 감소 | 긴 연결·순환 의존 |
| crossbar | 입력–출력 직접 연결 | 포트 수에 따른 교차점 증가 |
| hypercube | 적은 hop | 노드 증가에 따른 차수 증가 |
| fat-tree | 상위 링크 용량 확장 | 스위치·배선·구성 비용 |

<figure>
<svg viewBox="0 0 760 180" role="img" aria-label="링·2D mesh·torus·crossbar 네 토폴로지의 연결 모양 비교">
<text x="60" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">링</text>
<g fill="var(--accent)" stroke="var(--accent-soft)">
  <circle cx="60" cy="40" r="8"/><circle cx="90" cy="60" r="8"/><circle cx="90" cy="95" r="8"/><circle cx="60" cy="115" r="8"/><circle cx="30" cy="95" r="8"/><circle cx="30" cy="60" r="8"/>
</g>
<path d="M60 40 L90 60 L90 95 L60 115 L30 95 L30 60 Z" fill="none" stroke="var(--sub)" stroke-width="1.2"/>
<text x="230" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">2D mesh</text>
<g fill="var(--mem)" stroke="var(--mem)">
  <circle cx="180" cy="40" r="7"/><circle cx="230" cy="40" r="7"/><circle cx="280" cy="40" r="7"/>
  <circle cx="180" cy="80" r="7"/><circle cx="230" cy="80" r="7"/><circle cx="280" cy="80" r="7"/>
  <circle cx="180" cy="120" r="7"/><circle cx="230" cy="120" r="7"/><circle cx="280" cy="120" r="7"/>
</g>
<path d="M180 40H280 M180 80H280 M180 120H280 M180 40V120 M230 40V120 M280 40V120" stroke="var(--sub)" stroke-width="1.1" fill="none"/>
<text x="420" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">torus (wrap-around 추가)</text>
<g fill="var(--mem)" stroke="var(--mem)">
  <circle cx="370" cy="40" r="7"/><circle cx="420" cy="40" r="7"/><circle cx="470" cy="40" r="7"/>
  <circle cx="370" cy="80" r="7"/><circle cx="420" cy="80" r="7"/><circle cx="470" cy="80" r="7"/>
  <circle cx="370" cy="120" r="7"/><circle cx="420" cy="120" r="7"/><circle cx="470" cy="120" r="7"/>
</g>
<path d="M370 40H470 M370 80H470 M370 120H470 M370 40V120 M420 40V120 M470 40V120" stroke="var(--sub)" stroke-width="1.1" fill="none"/>
<path d="M370 40 C 350 40 350 120 370 120" stroke="var(--accent)" stroke-width="1.3" stroke-dasharray="3 3" fill="none"/>
<path d="M470 40 C 490 40 490 120 470 120" stroke="var(--accent)" stroke-width="1.3" stroke-dasharray="3 3" fill="none"/>
<text x="650" y="20" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">crossbar</text>
<g fill="var(--cmp)" stroke="var(--cmp)">
  <circle cx="610" cy="40" r="6"/><circle cx="610" cy="65" r="6"/><circle cx="610" cy="90" r="6"/><circle cx="610" cy="115" r="6"/>
  <circle cx="700" cy="40" r="6"/><circle cx="700" cy="65" r="6"/><circle cx="700" cy="90" r="6"/><circle cx="700" cy="115" r="6"/>
</g>
<g stroke="var(--line-2)" stroke-width="0.6">
<path d="M610 40 L700 40 M610 40 L700 65 M610 40 L700 90 M610 40 L700 115"/>
<path d="M610 65 L700 40 M610 65 L700 65 M610 65 L700 90 M610 65 L700 115"/>
<path d="M610 90 L700 40 M610 90 L700 65 M610 90 L700 90 M610 90 L700 115"/>
<path d="M610 115 L700 40 M610 115 L700 65 M610 115 L700 90 M610 115 L700 115"/>
</g>
</svg>
<figcaption class="figcap">그림 — 링(hop 수가 큼)·2D mesh(규칙적, 중앙 혼잡)·torus(점선 wrap-around로 hop 절반)·crossbar(모든 입출력 직접 연결, 교차점이 포트수의 제곱으로 증가)</figcaption>
</figure>

$k\times k$ mesh의 지름은 $2(k-1)$ hop이다. 같은 크기의 양방향 torus는 최단경로에서 $2\lfloor k/2\rfloor$다. $2^d$노드 hypercube의 차수와 지름은 $d$다. crossbar의 교차점은 대략 포트 수의 제곱으로 증가한다. 이 값들은 동질 링크·정의된 연결을 가정한 구조적 값이다.

## 지연·대역폭·혼잡

대략적인 지연은 주입 대기+라우터/링크 통과+직렬화+혼잡 대기다. 낮은 hop 수만으로 낮은 부하·높은 부하 성능을 모두 설명하지 못한다. bisection bandwidth는 네트워크를 같은 크기의 두 부분으로 가르는 절단의 용량이며, 단방향/양방향 계산 기준을 명시해야 한다. 노드당 주입 대역폭과도 다르다.

예를 들어 mesh의 중앙을 가로지르는 트래픽은 중앙 링크에 집중된다. 같은 링크 속도라도 이웃끼리 통신하는 작업과 전역 all-to-all의 처리율은 다르다. [[04-04_Parallelism_ILP_TLP_DLP]]에서 늘린 병렬성이 통신 비용에 막히는 지점이다.

## 라우팅과 데드락

결정적 라우팅은 출발지·목적지에 고정 규칙을 적용한다. 2D mesh의 XY는 한 차원의 이동을 끝낸 뒤 다른 차원으로 간다. 적응적 라우팅은 혼잡 등을 보고 경로를 바꾼다. 경로를 늘리는 것만으로 데드락이 해결되지는 않는다.

wormhole 흐름 제어에서 packet이 여러 채널을 보유한 채 다음 채널을 기다리면 순환 대기가 생길 수 있다. 차원 순서 제한·virtual channel·escape 경로 등은 채널 의존 순환을 끊는 수단이다. torus의 wrap-around에는 추가 대책이 필요하다. 네트워크 데드락과 coherence 메시지의 프로토콜 데드락도 구분한다.

## NoC에서 랙까지

NoC는 코어·캐시·메모리 controller를 연결하며 배선·buffer·클럭 경계가 중요하다. 랙 간 네트워크는 케이블·광학·스위치 계층·장애 경로가 중요하다. [[09-06_Scale_Up_Fabric]]과 [[11-05_Datacenter_Architecture]]는 같은 원리를 다른 물리 규모에 적용한다.

## TODO(검증 필요)

- BookSim 등에서 uniform·transpose·hotspot 트래픽의 주입률–지연 곡선을 비교한다.
- fat-tree 사례의 oversubscription·링크 방향·장애 경로를 명시해 bisection bandwidth를 계산한다.
