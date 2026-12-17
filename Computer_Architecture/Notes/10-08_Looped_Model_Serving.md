---
id: 10-08_Looped_Model_Serving
title: Looped·재귀 깊이 모델 서빙 — Looped Transformer Serving
type: technology
domain: [ai-accel]
status: draft
related: [10_AI_LLM_서빙, 03_AI_트랜스포머, 03_AI_저정밀_수치포맷, 11_Edge_온디바이스추론]
---

# Looped·재귀 깊이 모델 서빙 — Looped Transformer Serving
> 같은 층 묶음을 여러 번 되풀이 적용해 깊이를 얻는 모델(looped·recurrent-depth)을 서빙할 때, 토큰마다 순차 pass가 T번 필요해 decode와 KV 캐시 읽기가 병목이 된다. 자기추측 디코딩, 루프 간 KV 공유·압축이 주된 해법이다.
> 🤖 자동 초안 (2026-11-30) — 다음 사람 검토 시 다듬을 것

## 무엇인가

- looped LM은 토큰당 T번의 순차 pass가 필요하다(PackLoop 초록의 서술). 같은 가중치를 루프마다 다시 쓰므로 가중치 크기는 그대로인데 토큰당 계산과 KV 읽기 횟수가 루프 수에 비례해 늘어난다.
- 서로 다른 루프의 토큰을 한 스텝에 묶으면 KV 캐시를 최대 R배(R은 루프 수) 읽게 되어 장문맥에서 메모리 트래픽이 커진다(LoopCache 초록). 그래서 서빙 최적화의 중심이 연산량이 아니라 **스텝당 KV 읽기량**이다.
- 해법은 세 갈래로 나뉜다.
	- 자기추측 디코딩: 중간 루프에서 초안을 만들고 무손실로 검증한다. 단일 요청에서는 2–10배를 회복하지만 동시 요청에서는 이득이 사라진다는 점이 PackLoop의 출발점이다.
	- KV 공유·순환: 고정점에서 루프 간 KV를 공유하거나(Looping Deeper), 루프별 KV 캐시를 순환 회전시켜 스텝당 트래픽을 한 루프 분량으로 제한한다(LoopCache).
	- KV 압축: looped MoE의 먼 prefix KV를 2비트급으로 줄여 unified memory 장비에서 장문맥을 돌린다.
- 위 서술 밖의 일반 설명(학습 방식, 루프 수 선택 기준 등)은 아직 이 노트에 채우지 않았다. 검토 시 1차 자료로 보강할 것.

## 관련 딥다이브 논문 (주제별, 날짜 순)

| 논점 | 논문 | 한 줄 |
|---|---|---|
| KV 공유 구조 | Looping Deeper Without Growing the KV Cache: Recurrent Depth for Causal Encoder-Decoders (2611.13378) | 희소 인코더 층에만 재귀를 두고 고정점에서 라운드 간 KV 캐시를 무손실 공유 |
| 장문맥 자기추측 | LoopCache (2611.24301) | 루프별 KV를 순환 회전해 스텝당 트래픽을 한 루프로 제한, WFD 대비 평균 10.25배 |
| KV 압축 | One Million Tokens in 20GB: 2-Bit SRFT KV-Cache Compression for Looped MoE Inference on Apple Silicon (2611.29092) | 먼 prefix KV를 유효 2.0625bit로 압축, 32GB Mac mini에서 1M 토큰 |
| 동시 요청 | PackLoop (2611.30205) | 이미 읽는 row 안에서만 투기해 164개 부하 중 161개에서 기존 스케줄보다 빠름 |
| 다중 토큰 예측 | Looped Models are Fast Multi-Token Predictors (2611.33896) | 최대 7.5배 무손실 디코딩 |
| 고정점 warm start | FlyingStart (2611.34492) | 디코딩 layer를 14–19% 감소 |
| 파이프라인 병렬 | A Pipeline-Parallel System for Depth-Recurrent Models (2611.30581) | 깊이 재귀 모델용 파이프라인 병렬 시스템 |
| 비전 | DyLoMo-DiT (2611.30844) | CV 쪽 looped·recurrent-depth 논문 |

각 논문의 다이제스트 항목은 `_Papers/digests/`의 해당 주차 파일에서 찾는다. 위 표의 한 줄은 제목과 초록에 있는 내용만 적었고 본문 분석은 하지 않았다.

## 계보·논문 연결

- KV 읽기 축: LoopCache와 PackLoop은 둘 다 looped 모델의 KV 읽기 비용을 줄이는데, 전자는 한 요청 안의 루프 간 트래픽을, 후자는 동시 요청 사이의 row 배치를 다룬다. [[10-05_LLM_Serving]]의 decode 대역폭 병목과 같은 문제다.
- 압축 축: 2비트 SRFT KV는 [[10-03_Low_Precision_Formats]]의 저비트 KV 흐름과 이어진다.
- 업계: Z.ai가 GLM-5.4(11-23)를 기존 층을 반복 적용하는 첫 looped 플래그십으로 소개했다고 집계 매체가 전한다. Thinking Machines Inkling 2 Mini도 looped transformer로 서술된다. 둘 다 공식 발표는 확인되지 않았다.
