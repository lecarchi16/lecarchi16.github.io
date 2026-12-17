---
id: 10-04_FP4_KV_Cache
title: FP4 KV 캐시 — 4비트 KV 저장과 attention 계산
type: technology
domain: [ai-accel, memory]
status: draft
related: [03_AI_저정밀_수치포맷, 10_AI_LLM_서빙, 02_GPU_아키텍처, 04_HBM]
---

# FP4 KV 캐시 — 4비트 KV 저장과 attention 계산
> KV cache를 FP4로 저장하고 attention까지 4비트로 계산하려는 흐름. 메모리 용량과 decode 대역폭을 절반 이하로 줄이는 대신, 4비트 경로의 kernel 발행 비용과 정확도가 새 병목이 된다
> 🤖 자동 초안 (2026-12-07) — 다음 사람 검토 시 다듬을 것

## 무엇인가

- 포맷 배경은 [[10-03_Low_Precision_Formats]]에 있다. 여기서는 FP4를 가중치가 아니라 KV 저장과 attention 입력에 쓰는 경우만 다룬다.
- 저장만 4비트로 내리면 attention 때마다 역양자화가 필요하다. 그래서 논문들은 저장과 계산을 함께 4비트로 묶는 쪽으로 움직였다.
- 쟁점은 세 가지다.
	- kernel 비용: 4비트 경로가 오히려 FP8보다 느린 경우가 있다. vLLM의 4비트 경로 kernel은 Hopper 바이트당 발행 예산의 2–6배를 쓰고 로드·디코드·행렬곱을 직렬화한다(Fast 4-bit KV-Cache Decoding 초록).
	- 정확도: 양자화 오차가 소수의 dominant key 방향에 몰리고, retrieval head의 score margin이 좁아 4비트 잡음에 승자 key가 뒤집힌다(ZenMargin 초록).
	- 하드웨어 범위: FP4 연산을 네이티브로 가진 Blackwell 계열과 FP8까지만 있는 Hopper가 다른 해법을 요구한다.

## 관련 딥다이브 논문 (날짜 순)

| 대상 | 논문 | 한 줄 |
|---|---|---|
| MLA 캐시 | AscMLA (2611.26106) | 공유 latent 캐시를 역양자화 없이 FP4 페이로드 그대로 처리, FP8 대비 캐시 메모리 38.2% 절감 |
| MLA 캐시 | NVFP4-MLA (2611.18972) | KV 저장과 attention 계산을 모두 FP4로 내림, BF16 MLA 대비 3.20배·3.05배 압축하고 9개 벤치마크 평균 정확도 동일 |
| Hopper kernel | Fast 4-bit KV-Cache Decoding on Hopper (2611.30027) | 느린 원인을 발행 예산으로 규명, H200에서 XQA·FlashAttention-4 FP8 중 빠른 쪽보다 1.12–1.49배 |
| FP8 GPU | Dovetail (2612.04377) | FP8 attention과 FP4 KV 저장을 함께 지원, H100에서 FlashAttention-3(FP8 KV) 대비 decode attention 최대 1.69배 |
| 정확도 | ZenMargin (2611.39144) | FP16 백업 없이 4비트 attention, RTX 5090에서 867–967 TFLOPS |

## 계보·논문 연결

- 03_NPU 지도 계보 3(양자화 축)에 Dovetail이 붙고, 04_Memory 지도 계보 3의 KV 압축 흐름과 이어진다.
- 같은 주에 나온 MXFP8 causal attention 논문은 공유 scale이 미래 token 정보를 새게 한다는 점을 다룬다. 블록 공유 scale이 정확도를 좌우한다는 점에서 이 노트의 정확도 쟁점과 겹친다.
- [[10-05_LLM_Serving]]의 decode 병목은 KV 읽기 대역폭이므로, 비트 수를 줄이는 이 방식은 [[05-06_HBM]] 용량·대역폭 압박에 대한 알고리즘 쪽 답이다.
- NVFP4는 NVIDIA 포맷이고 업계 채택 신호는 확인하지 못했다.
