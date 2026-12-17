---
id: 14-04_Layout_Masks
title: 레이아웃과 마스크 — 게이트가 실리콘 평면도가 되는 법
type: concept
domain: [fabrication]
status: draft
---

# 레이아웃과 마스크 — 게이트가 실리콘 평면도가 되는 법
> `14-03_CMOS_Gates.md`의 회로도가 실제로 어떤 도형이 되는지. 평면도(위에서 본 것)와 단면도(옆에서 자른 것)의 차이, 6장의 마스크, λ 설계 규칙, 그리고 실제 원서 도판.

**앞서 본 NAND2·NOR2의 "직렬·병렬"도 이 레이아웃 안에서 그대로 도형이 된다**: 직렬 트랜지스터(NAND의 NMOS, NOR의 PMOS)는 확산 띠 하나 위에 폴리 게이트 여러 개가 나란히 늘어서고, 병렬 트랜지스터는 각 폴리 게이트가 독립적으로 확산 띠 양끝의 같은 공급 레일·출력 노드에 물린다. 아래는 회로가 가장 단순한 인버터로 그 대응 관계를 먼저 보여준다.

**평면도(layout)와 단면도(cross-section)는 같은 트랜지스터를 다른 방향에서 본 것이다.** 단면도는 웨이퍼를 옆에서 잘라 층을 보는 것이고, **레이아웃은 위에서 내려다본 평면도**: 각 마스크(층)가 그려야 할 도형을 겹쳐 놓은 것이다. 아래 그림은 CMOS 인버터 하나를 실제 레이아웃 관례(Weste·Harris *CMOS VLSI Design* 4판 §1.5.4 "확산선(line of diffusion)" 스타일)대로 그린 평면도다. 회로도의 PMOS·NMOS가 각각 실제로 어떤 모양의 도형이 되는지 보여준다.

<figure>
<svg viewBox="0 0 180 224" role="img" aria-label="CMOS 인버터 실제 레이아웃 평면도 (Weste·Harris 그림 1.41 비례)" style="max-width:320px;display:block;margin:0 auto">
<defs>
<pattern id="metalHatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
<rect width="6" height="6" fill="var(--bg)"/>
<line x1="0" y1="0" x2="0" y2="6" stroke="var(--accent)" stroke-width="2"/>
</pattern>
<pattern id="polyHatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
<rect width="6" height="6" fill="var(--bg)"/>
<line x1="0" y1="0" x2="0" y2="6" stroke="var(--fg)" stroke-width="2"/>
</pattern>
</defs>
<rect x="12" y="40" width="120" height="46" fill="none" stroke="var(--sub)" stroke-dasharray="3 2"/>
<text x="136" y="64" font-size="7" fill="var(--sub)">N-well</text>
<path d="M8,30 L148,30 L148,46 L48,46 L48,62 L32,62 L32,46 L8,46 Z" fill="url(#metalHatch)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="100" y="42" font-size="11" font-weight="700" fill="var(--accent)">VDD</text>
<rect x="14" y="34" width="8" height="8" fill="var(--fg)"/>
<rect x="28" y="62" width="92" height="16" fill="var(--accent)" fill-opacity="0.32"/>
<rect x="36" y="58" width="8" height="8" fill="var(--fg)"/>
<rect x="104" y="58" width="8" height="8" fill="var(--fg)"/>
<text x="8" y="106" font-size="7" fill="var(--sub)">≈12λ 간격</text>
<rect x="28" y="126" width="92" height="16" fill="var(--sub)" fill-opacity="0.4"/>
<rect x="104" y="122" width="8" height="8" fill="var(--fg)"/>
<rect x="36" y="138" width="8" height="8" fill="var(--fg)"/>
<path d="M8,158 L32,158 L32,142 L48,142 L48,158 L148,158 L148,174 L8,174 Z" fill="url(#metalHatch)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="100" y="170" font-size="11" font-weight="700" fill="var(--accent)">GND</text>
<rect x="14" y="162" width="8" height="8" fill="var(--fg)"/>
<rect x="72" y="46" width="8" height="96" fill="url(#polyHatch)" stroke="var(--fg)" stroke-width="1"/>
<text x="76" y="18" text-anchor="middle" font-size="11" font-weight="700" fill="var(--fg)">A</text>
<text x="76" y="189" text-anchor="middle" font-size="7" fill="var(--sub)">게이트(폴리)</text>
<rect x="104" y="66" width="8" height="56" fill="url(#metalHatch)" stroke="var(--accent)" stroke-width="1.2"/>
<text x="118" y="88" font-size="11" font-weight="700" fill="var(--fg)">Y</text>
<text x="118" y="99" font-size="7" fill="var(--sub)">(출력)</text>
<text x="8" y="206" font-size="7" fill="var(--sub)">빗금 = Metal1·Poly   색띠 = 확산   ■ = 컨택</text>
<text x="8" y="218" font-size="7" fill="var(--sub)">위 띠=pMOS(n-well 안) · 아래 띠=nMOS</text>
</svg>
</figure>

- **회로도의 PMOS 한 개가 여기선 하나의 p-확산(pdiff) 띠와 그걸 가로지르는 폴리 게이트로 나타난다.** 확산 띠는 게이트 왼쪽(소스, VDD 탭에 컨택으로 연결)과 오른쪽(드레인, 출력 Y에 컨택으로 연결)으로 나뉜다. NMOS도 같은 폴리 게이트를 공유하며 n-확산 띠에 똑같이 나타난다. 이것이 "인버터 = PMOS+NMOS 상보 쌍"이 실리콘에서 정확히 어떤 도형인지를 보여준다.
- **N-well**: pMOS는 n형 몸체가 필요하므로 그 자리만 기판에 n-well을 따로 확산시킨다. 점선 경계가 n-well이고, MOSIS 설계 규칙 기준 pMOS를 6λ만큼 여유 있게 감싸야 한다.
- **Well Tap / Substrate Tap**: n-well은 VDD에, p-기판은 GND에 반드시 묶어야 한다(안 그러면 접합부가 순방향 바이어스돼 오동작). 그래서 VDD·GND 레일에 트랜지스터용 컨택과는 별도로 "탭" 컨택을 하나씩 더 박아 well·기판 전위를 고정한다.
- **왜 4개의 수평 띠인가**: 이 방식은 표준 셀 자동 배치 도구가 쓰는 "확산선(line of diffusion)" 스타일이다: 셀 아래부터 GND 금속 / n-확산 / p-확산 / VDD 금속, 이 네 개의 수평 띠로 고정하고 폴리만 수직으로 세운다. 그래서 수만~수십억 개의 셀을 옆으로 이어 붙이면 VDD·GND가 자동으로 이어진다.
- **입력 A**: 그림의 폴리 기둥이 곧 입력이다. 상단·하단·좌측 어디서든 폴리 자체로 다음 셀·상위 배선과 연결할 수 있다(현대 표준 셀은 보통 metal1-폴리 컨택을 따로 둔다).

## 6장의 마스크
**이 도형이 실제로는 6장의 마스크로 나뉘어 찍힌다**: n-well, 폴리실리콘, n+ 확산, p+ 확산, 컨택, 금속. 파운드리는 이 6장을 한 장씩 따로 노광·식각해서 겹쳐 쌓는다(구체적인 노광·식각 순서는 `14-05_Wafer_Fabrication.md` 참조). 아래는 같은 인버터를 실제로 6장의 마스크로 분해한 원서 도판이다. (b)~(g)가 각 마스크 한 장씩이고, (a)가 그걸 전부 겹친 최종 결과(방금 본 것과 좌우만 바뀐 같은 도형)다.

<figure>
<img src="/static/notes_img/fig1_35_mask_set.jpg" alt="인버터를 구성하는 6장의 마스크 — n-well·폴리·n+확산·p+확산·컨택·금속" style="width:100%;max-width:420px;display:block;margin:0 auto;border:1px solid var(--line-2);border-radius:6px"/>
<figcaption class="figcap">그림 — 인버터 마스크 세트(Weste·Harris 4판 그림 1.35). (a) 6장을 전부 겹친 평면도, (b) n-well, (c) 폴리실리콘, (d) n+ 확산, (e) p+ 확산, (f) 컨택, (g) 금속. 파운드리 관점에선 "인버터 하나"가 아니라 이 6장의 독립된 마스크 파일이다.</figcaption>
</figure>

## 설계 규칙과 셀 면적 — 요점만
레이아웃 치수는 공정이 찍어낼 수 있는 최소 폭·간격(설계 규칙)을 지켜야 하고, 이를 공정에 상관없이 표현하는 단위가 **λ**다. "몇 nm 공정"이라는 말도 결국 이 최소 치수(폴리 폭 = 트랜지스터 최소 길이)를 가리킨다. 전체 레이아웃을 매번 다 그리기는 오래 걸려서, 설계자는 축척 없이 빠르게 스케치하는 **막대 다이어그램(stick diagram)**으로 셀 크기부터 어림잡는다. 핵심은 "면적을 사실상 결정하는 건 트랜지스터가 아니라 배선"이라는 점이다. 그래서 표준 셀 라이브러리를 아예 "몇 트랙 셀"이라고 부른다(트랙 수를 줄이면 셀이 낮아져 밀도는 오르지만 트랜지스터 구동력은 같이 줄어드는 트레이드오프). 정확한 λ 규칙 수치와 트랙 계산 예제는 Weste·Harris 4판 §1.5.3·§1.5.5 참조.

## 게이트가 여러 개로 늘어나면
지금까지는 인버터(트랜지스터 2개)만 봤는데, `14-03_CMOS_Gates.md`에서 본 3입력 NAND(트랜지스터 6개)를 실제로 레이아웃하면 아래처럼 된다. 입력 A·B·C 세 개의 폴리 게이트가 나란히 서고, PMOS 세 개는 각자 VDD에, NMOS 세 개는 직렬로 이어져 하나만 GND에 물린다(NAND니까 풀다운이 직렬이라는 걸 도형에서도 확인할 수 있다). 치수는 앞 절 "설계 규칙과 셀 면적"에서 본 수치 그대로 폭 32λ·높이 40λ다.

<figure>
<img src="/static/notes_img/fig1_42_nand3_layout.jpg" alt="3입력 NAND 게이트 실제 레이아웃 — 32λ x 40λ" style="width:100%;max-width:340px;display:block;margin:0 auto;border:1px solid var(--line-2);border-radius:6px"/>
<figcaption class="figcap">그림 — 3입력 NAND 게이트 레이아웃(Weste·Harris 4판 그림 1.42). PMOS A·B·C가 병렬로 VDD~Y 사이에, NMOS A·B·C가 직렬로 Y~GND 사이에 놓인 게 보인다. NAND의 "풀업 병렬·풀다운 직렬"이 실리콘 도형으로 그대로 드러난 예다.</figcaption>
</figure>

## 참고 자료
- `14-03_CMOS_Gates.md` — 여기 나온 인버터·NAND 회로 자체.
- `14-05_Wafer_Fabrication.md` — 이 6장의 마스크가 실제로 웨이퍼 위에서 노광·식각되는 과정.
- `14-06_EDA_Synthesis_PnR.md` — 이런 셀 수십억 개가 자동으로 배치·배선되는 법.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/01_서론.md` §1.5(CMOS Fabrication and Layout) — 이 노트의 직접 근거. §1.5.1 인버터 단면도, §1.5.2 6마스크 제조공정, §1.5.3 λ 설계규칙, §1.5.4 게이트 레이아웃, §1.5.5 막대 다이어그램. 그림 1.34·1.35·1.41·1.42·1.43이 원본.
