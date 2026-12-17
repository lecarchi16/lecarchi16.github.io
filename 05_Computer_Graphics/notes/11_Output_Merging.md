---
title: Output Merger — 출력 병합
source: Marschner & Shirley, Fundamentals of Computer Graphics (5th ed) 개념 범위 — 장 번호 미대조.
type: note
note: Claude 초안. 검수 필요 — 교재 원문 대조 안 됨.
---

# 11. 출력 병합 (Output Merging) — Output Merger

## 개요

10-2단원까지 각 프래그먼트(픽셀 후보)의 색이 계산되고 나면, 그 프래그먼트가 실제로 화면에 그려질지, 이미 그려진 다른 프래그먼트와 어떻게 섞일지를 결정하는 파이프라인의 마지막 고정 배선 단계다. 실제로는 더 앞단에 Scissor Test가 있고, 그 뒤에 Depth-Stencil Test → Blending 순으로 진행된다.

## Framebuffer와 더블 버퍼링

- Framebuffer는 색(그리고 깊이·스텐실)을 담는 메모리 블록으로, 파이프라인의 "캔버스"다.
- Front buffer(현재 화면에 표시 중, 다 그려지기 전까지는 안 바뀜) / Back buffer(GPU가 다음 프레임을 그리는 곳) 구조의 더블 버퍼링을 쓴다 — 싱글 버퍼였다면 그리는 도중의 미완성 프레임이 그대로 화면에 노출되는 아티팩트가 생긴다. Back buffer가 다 그려지면 두 버퍼를 swap한다.
- Render target은 파이프라인 출력이 쓰이는 버퍼를 통칭한다 — back buffer가 기본 render target이지만, 화면에 바로 안 띄우는 오프스크린 텍스처를 render target으로 써서 멀티패스 렌더링(후처리 등)에 쓰기도 한다.

## Scissor Test

- 화면의 지정된 사각형 바깥 픽셀을 깊이·블렌딩까지 가기도 전에 통째로 버리는 테스트(위치만 보고 판정, 색은 안 본다) — D3D12에서는 항상 켜져 있고 안 쓰면 풀스크린 사각형으로 취급한다.
- 쓰임새: 성능 최적화(관심 영역 밖은 아예 건너뜀), UI(스크롤 가능한 영역 제한), 특수효과(스포트라이트로 비추는 부분만 노출, 스플릿 스크린).

## Z-buffer (깊이 버퍼)를 이용한 가시성 해결

- 화면의 각 픽셀마다, 지금까지 그 픽셀에 그려진 프래그먼트 중 카메라에 가장 가까운 깊이값(z)을 별도의 버퍼(z-buffer/depth buffer)에 저장해 둔다.
- 새 프래그먼트가 들어오면 그 깊이를 z-buffer의 저장값과 비교한다 — 더 가까우면 색·깊이를 갱신하고, 더 멀면(이미 가려진 경우) 버린다(depth test).
- 이 방식 덕분에 그리는 순서(draw order)와 무관하게 가려짐이 올바르게 처리된다 — 화가 알고리즘(painter's algorithm, 멀리서 가까운 순으로 정렬해 그리기)처럼 정렬이 필요 없다. 단, 반투명 오브젝트는 이 단순 비교로는 안 되고 아래 블렌딩이 추가로 필요하다.

## Stencil Test

- 스텐실 버퍼에 저장된 값과 기준값(reference)을 비교 함수(EQUAL 등)로 비교해, 통과한 픽셀만 남긴다 — depth test와 비슷한 구조지만 "깊이가 아니라 임의로 찍어둔 마스크 값"으로 판정한다.
- 쓰임새 예: 화면 특정 영역(점수판·UI 박스 등)에만 스텐실 1을 찍어 두고, 그 영역에만 다른 내용을 그리거나 반대로 메인 장면에서 그 영역만 가리는 마스킹.

## Alpha Blending (알파 블렌딩)

- 불투명한 프래그먼트는 깊이 테스트만 통과하면 기존 색을 완전히 덮어쓰면 되지만, 반투명(alpha<1) 프래그먼트는 기존 색과 섞어야(blend) 한다.
- 블렌딩 공식 일반형: $c = f_{src}\,c_{src} \mathbin{\blacksquare} f_{dst}\,c_{dst}$(c_src=픽셀 셰이더 출력, c_dst=render target에 이미 있던 색, f_src/f_dst=블렌드 팩터, ▪=블렌드 연산). 블렌드 연산(Blend Op)은 ADD/SUBTRACT/REV_SUBTRACT/MIN/MAX 중 고를 수 있고, 팩터는 ZERO/ONE/SRC_ALPHA/INV_SRC_ALPHA/DEST_COLOR 등 다양한 조합이 가능하다(D3D12_BLEND_OP·D3D12_BLEND 열거형).
- 표준 알파 블렌딩(= source-over)은 `f_src=SRC_ALPHA, f_dst=INV_SRC_ALPHA, Op=ADD`로 설정한 특수 케이스다: $\text{결과색} = \text{source\_color} \times \alpha + \text{dest\_color} \times (1 - \alpha)$.
- 이 블렌드 설정은 Pipeline State Object(PSO, 셰이더·블렌드·래스터라이저 상태 등을 묶어 둔 객체) 안에 미리 구워 두고, 렌더링 시점에 필요한 PSO로 통째로 스위칭한다 — 매 drawcall마다 블렌드 설정을 하나씩 바꾸는 게 아니다.
- 반투명 오브젝트는 z-buffer만으로 올바른 결과가 안 나온다 — 모든 불투명 오브젝트를 먼저 그리고, 반투명은 뒤에서 앞 순서(back-to-front)로 정렬해 그려야 색이 올바르게 섞인다(순서를 바꾸면 겹친 색이 달라진다). 반투명 오브젝트는 보통 깊이값을 쓰지 않는다(depth write 끔).

## 순서 무관 투명도(Order-Independent Transparency, OIT)

- Back-to-front 정렬은 서로 꼬여 있거나 순환적으로 겹치는(intersecting/cyclic) 폴리곤에는 애초에 "올바른 순서"가 존재하지 않아 실패한다 — 이걸 정렬 없이 올바르게 처리하려는 기법군이 OIT다.
- Depth Peeling(대표적 고전 기법): 일반 깊이 테스트는 픽셀당 가장 가까운 표면(0번째 레이어) 하나만 남긴다 — depth peeling은 여러 패스를 돌며 "한 꺼풀씩 벗겨내"(peel) n번째로 가까운 표면을 차례로 뽑아낸다.
	- 각 패스는 깊이 테스트를 2개 쓴다: 이전 패스까지 뽑아낸 깊이보다 "더 가까운"(이미 나온) 표면을 걸러내는 테스트 하나(이전 레이어를 텍스처로 읽어 비교)와, 지금 레이어 안에서 표준 깊이 버퍼링을 하는 테스트 하나 — 두 깊이 버퍼를 패스마다 서로 바꿔가며(ping-pong) 쓴다.
	- 레이어마다 색을 따로 저장해 뒀다가, 마지막에 뒤에서 앞 순서로 합성(composite)해 최종 반투명 색을 만든다.
	- 레이어 수(패스 수)를 늘릴수록 정확도가 올라가지만 비용도 그만큼 는다 — 1패스보다 여러 패스가 겹친 반투명 디테일을 훨씬 정확히 드러낸다.

## Fog (안개)

- 거리에 따라 물체의 색을 안개색(보통 배경색)과 점점 더 섞어, 먼 물체일수록 흐릿하게 보이게 하는 효과.
- 거리-안개 농도 함수로 linear(거리에 비례), exponential, exponential-squared 등을 쓰며, 결과적으로 alpha blending과 같은 선형 보간 공식을 안개색과의 혼합에 적용하는 것과 같다.
- 실용적으로는 먼 물체의 디테일 부족이나 far plane 클리핑의 경계가 눈에 띄는 것을 자연스럽게 가리는 용도로도 쓰인다.

## 핵심 정리

- 출력 병합은 Scissor Test → Depth-Stencil Test → Blending 순으로 진행되며, 최종적으로 더블 버퍼링된 framebuffer에 색을 써넣는다.
- Z-buffer는 픽셀마다 가장 가까운 깊이를 저장해, 그리는 순서와 무관하게 가려짐을 올바르게 처리하는 표준 기법이다. Stencil test는 깊이가 아니라 임의 마스크 값으로 픽셀을 거른다.
- 반투명 오브젝트는 깊이 테스트만으로 부족해 alpha blending(일반 블렌드 공식의 특수 케이스)이 필요하며, 이때는 그리는 순서(뒤→앞)가 다시 중요해진다 — 순서 자체가 애매한 경우(교차·순환 겹침)는 Depth Peeling 같은 순서 무관 투명도(OIT) 기법으로 푼다.
- Fog는 거리 기반으로 색을 배경색과 섞어 먼 물체를 흐릿하게 하는, alpha blending과 같은 수학적 구조를 쓰는 효과다.
- 이 단원은 10-2단원까지 계산된 "프래그먼트 후보 색"을 최종적으로 화면에 확정하는 역할을 한다.
