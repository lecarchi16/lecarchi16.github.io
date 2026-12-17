---
id: 14-05_Wafer_Fabrication
title: 웨이퍼 제조 공정 — 마스크가 실제 실리콘이 되는 법
type: concept
domain: [fabrication]
status: draft
---

# 웨이퍼 제조 공정 — 마스크가 실제 실리콘이 되는 법
> `14-04_Layout_Masks.md`에서 만든 6장의 마스크가 파운드리에서 실제로 어떤 순서로 웨이퍼에 새겨지는지, 그리고 그 위로 배선이 어떻게 쌓이는지.

## 전체 흐름
<figure>
<svg viewBox="0 0 810 100" role="img" aria-label="웨이퍼 제조 파이프라인">
<defs>
  <marker id="pf3" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 0 L8 4 L0 8 z" fill="var(--sub)"/>
  </marker>
</defs>
<rect x="10"  y="14" width="118" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="69"  y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">웨이퍼 준비</text>
<text x="69"  y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">잉곳 슬라이싱·연마</text>
<path d="M134 41 L148 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="152" y="14" width="130" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="217" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">포토리소그래피</text>
<text x="217" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">EUV·DUV 노광</text>
<path d="M288 41 L302 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="306" y="14" width="90" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="351" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">식각</text>
<text x="351" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">Etch, 패턴 제거</text>
<path d="M402 41 L416 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="420" y="14" width="128" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="484" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">이온주입·증착</text>
<text x="484" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">도핑, CVD·ALD</text>
<path d="M554 41 L568 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="572" y="14" width="128" height="54" rx="6" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="636" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--accent)">FEOL·BEOL</text>
<text x="636" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">트랜지스터·배선 적층</text>
<path d="M706 41 L720 41" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#pf3)"/>
<rect x="724" y="14" width="76" height="54" rx="6" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="762" y="36" text-anchor="middle" font-size="10.5" font-weight="700" fill="var(--fg)">웨이퍼 테스트</text>
<text x="762" y="54" text-anchor="middle" font-size="8.5" fill="var(--sub)">프로브·비닝</text>
</svg>
</figure>

- **웨이퍼 준비**: 실리콘 잉곳(단결정 기둥)을 얇게 슬라이싱하고 표면을 원자 단위로 연마(CMP)해 웨이퍼를 만든다.
- **포토리소그래피**: 감광액을 바른 웨이퍼에 마스크(레티클) 패턴을 빛(DUV 193nm 또는 EUV 13.5nm)으로 전사. 노광 장비가 한 번에 찍을 수 있는 면적(레티클 한계 ≈ 858 mm²)이 단일 다이 크기의 물리적 상한이다. 찍으려는 선폭이 빛의 파장보다 작아지면 한 번에 못 찍어 같은 레이어를 여러 번 나눠 찍는 멀티패터닝을 써야 하는데, 파장이 짧은 EUV는 이 반복 횟수를 줄여주는 대신 노광 장비 한 대 가격이 조 단위(ASML EUV 장비 대당 약 2000억 원)에 달한다. 최선단 파운드리가 소수에게만 몰리는 이유 중 하나다.
- **식각(Etch)**: 감광되지 않은 부분을 플라즈마(건식) 또는 화학 용액(습식)으로 깎아내 마스크 패턴을 실제 물질 구조로 옮긴다. 건식 식각은 수직 방향으로만 깎이는 이방성(anisotropic) 성질 덕분에 미세 패턴의 수직벽을 그대로 유지할 수 있어 최신 공정의 주력이다.
- **이온주입·증착**: 이온주입(도핑)으로 특정 영역의 전기적 성질(문턱전압 등)을 바꾸고, 증착(CVD·ALD)으로 게이트 산화막·절연층 같은 박막을 쌓는다.
- **FEOL → BEOL 반복**: 노광·식각·주입·증착 사이클이 레이어마다 반복돼 트랜지스터를 형성(FEOL, Front-End-of-Line)하고, 그 위에 구리 배선을 다마신(damascene) 공정으로 10겹 이상 적층(BEOL, Back-End-of-Line)한다. 최신 로직 공정은 이 사이클을 80~100단계 마스크 공정으로 거친다.
- **웨이퍼 테스트**: 프로브 카드로 웨이퍼 위 다이 하나하나를 찔러 기능·속도를 검사하고 등급을 매긴다(비닝, binning). 같은 다이 설계에서 나온 칩이라도 실측 클럭 상한·누설전류가 다 달라서, 상위 등급은 고성능 제품으로, 하위 등급은 클럭을 낮추거나 일부 코어를 비활성화해 저가 제품으로 판다(같은 다이가 상위·하위 모델로 갈리는 게 대표적인 비닝 사례). `14-06_EDA_Synthesis_PnR.md`의 DFT 단계에서 심어둔 스캔체인이 바로 이 검사를 가능하게 하는 통로다.

## 실제로 웨이퍼가 이렇게 만들어진다 — n-well 형성 8단계
말로 설명한 "노광→식각→주입" 사이클이 실제로 웨이퍼 단면에서 어떻게 일어나는지, n-well 하나를 만드는 과정을 실제 원서 도판으로 그대로 따라가 본다.

<figure>
<img src="/static/notes_img/fig1_36_nwell_formation.jpg" alt="n-well 형성 8단계 웨이퍼 단면 — 산화막 성장부터 도판트 주입까지" style="width:100%;max-width:520px;display:block;margin:0 auto;border:1px solid var(--line-2);border-radius:6px"/>
<figcaption class="figcap">그림 — n-well 형성 중 웨이퍼 단면(Weste·Harris 4판 그림 1.36). (a) 순수 p형 기판 → (b) 전체 산화(SiO₂ 성장) → (c) 감광제 도포 → (d) n-well 마스크로 노광, 감광제 일부 연화 → (e) 연화된 감광제 제거해 산화막 노출 → (f) HF로 산화막 식각 → (g) 도판트 주입(확산 또는 이온주입)으로 n-well 형성, 남은 산화막이 다른 영역을 보호 → (h) 산화막까지 제거한 순수 웨이퍼.</figcaption>
</figure>

- **(a)→(b) 산화**: 900~1200°C 로에서 Si와 O₂를 반응시켜 웨이퍼 표면 전체에 SiO₂(산화막)를 얇게 성장시킨다. 이 산화막이 다음 단계의 "마스킹 재료"가 된다.
- **(c)→(e) 감광·노광·현상**: 감광제(포토레지스트)를 스핀 도포하고, n-well 마스크를 통해 빛을 쬐면 빛이 닿은 부분만 연화된다. 연화된 부분을 씻어내면 그 아래 산화막이 드러난다. 이게 `14-04_Layout_Masks.md`에서 본 마스크 도형이 웨이퍼 위 실제 좌표로 옮겨지는 순간이다.
- **(f) 산화막 식각**: 노출된 산화막을 불산(HF)으로 깎아낸다. 감광제로 덮인 부분은 그대로 남는다.
- **(g) 도판트 주입**: 이온주입 또는 확산으로 5족 원소(인 등)를 주입해 그 영역만 p형에서 n형으로 바꾼다. 산화막이 남아있는 곳은 도판트가 못 들어간다. 그래서 "마스크"라는 이름이 붙었다.
- **(h) 세정**: 남은 산화막을 마저 제거하면 원하는 자리에만 n-well이 박힌 순수 웨이퍼가 남는다. 이 사이클(산화→감광→노광→식각→주입→세정)이 폴리실리콘·n+확산·p+확산·컨택·금속까지 나머지 5장의 마스크에 대해 반복된다.

## 전체 수직 스택 — 트랜지스터부터 최상단 배선까지
`14-04_Layout_Masks.md`의 인버터 레이아웃이 "위에서 본 평면도"였다면, 이번엔 같은 칩을 옆에서 잘라 본 단면도다. 인버터 하나가 아니라 그 위로 쌓이는 모든 층(FEOL 트랜지스터부터 최상단 배선까지)을 함께 본다.

<figure>
<svg viewBox="0 0 700 340" role="img" aria-label="FEOL부터 BEOL 최상단까지 수직 층 구조">
<rect x="150" y="290" width="400" height="30" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="350" y="309" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">실리콘 기판 (Substrate)</text>
<rect x="150" y="255" width="400" height="30" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="350" y="274" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">FEOL — 트랜지스터 (웰·확산·게이트)</text>
<rect x="180" y="235" width="340" height="16" fill="var(--fg)" fill-opacity="0.5"/>
<text x="350" y="247" text-anchor="middle" font-size="9" fill="var(--bg)">CA — 컨택</text>
<rect x="200" y="205" width="300" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="350" y="222" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">M1 — 로컬 배선 (피치 가장 좁음)</text>
<rect x="220" y="175" width="260" height="26" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="350" y="192" text-anchor="middle" font-size="9" fill="var(--sub)">M2 ⋯ M(n-1) — 중간 배선, 반복 적층 (보통 10겹 이상)</text>
<rect x="120" y="140" width="460" height="28" fill="var(--inset)" stroke="var(--line-2)"/>
<text x="350" y="158" text-anchor="middle" font-size="10" font-weight="700" fill="var(--fg)">M_top — 전력 분배망 (가장 굵고 성김)</text>
<rect x="90" y="105" width="520" height="28" fill="var(--accent-soft)" stroke="var(--accent)"/>
<text x="350" y="123" text-anchor="middle" font-size="10" font-weight="700" fill="var(--accent)">범프(Bump) / UBM — 패키지와 연결</text>
<path d="M355 105 L355 55" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 2" marker-end="url(#pfup)"/>
<text x="365" y="70" font-size="9" fill="var(--sub)">위로 갈수록 배선 굵고 성김</text>
<path d="M345 320 L345 340" stroke="var(--sub)" stroke-width="1.5" stroke-dasharray="3 2" marker-end="url(#pfdn)"/>
<text x="240" y="335" font-size="9" fill="var(--sub)">아래로 갈수록 촘촘하고 미세</text>
<defs>
  <marker id="pfup" viewBox="0 0 8 8" refX="4" refY="0" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 8 L4 0 L8 8 z" fill="var(--sub)"/>
  </marker>
  <marker id="pfdn" viewBox="0 0 8 8" refX="4" refY="8" markerWidth="6" markerHeight="6" orient="auto">
    <path d="M0 0 L4 8 L8 0 z" fill="var(--sub)"/>
  </marker>
</defs>
</svg>
</figure>

- **FEOL(Front-End-of-Line)**: 트랜지스터 자체(웰·확산·게이트)를 만드는 아래쪽 공정. 앞서 본 n-well 형성이 바로 이 층의 첫 단계.
- **BEOL(Back-End-of-Line)**: 그 위로 컨택 → M1 → M2 → … → 최상단 전력망까지, 트랜지스터들을 원하는 논리로 연결하는 배선 층. 최신 로직 공정은 10~20겹의 금속층을 쌓는다.
- **아래로 갈수록 좁고 촘촘, 위로 갈수록 굵고 성김**: M1은 셀 내부의 짧은 연결이라 트랜지스터 핀치만큼 미세해야 하고, 최상단은 칩 전체에 전류를 실어 날라야 하므로 저항을 줄이려고 굵게 만든다. 피라미드 모양의 이유.
- 최상단 범프에서 `14-01_Design_To_Product.md`의 "③ 패키징" 단계(본딩·범프)로 이어진다.

## 참고 자료
- `14-04_Layout_Masks.md` — 여기서 찍히는 6장의 마스크가 어떤 도형인지.
- `14-01_Design_To_Product.md` — 이 제조 단계가 전체 파이프라인 어디에 들어가는지.
- `14-06_EDA_Synthesis_PnR.md` — 웨이퍼 테스트를 가능하게 하는 DFT·스캔체인.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/01_서론.md` §1.5.2 — n-well 형성을 포함한 6마스크 제조 공정 원문.
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/03_CMOS공정기술.md` §3.2 — 웰·STI·게이트산화막·소스드레인·컨택/금속화의 실제 산업 공정 순서(위 8단계를 산업 공정 수준으로 확장한 버전).
- `_Books/CMOS VLSI Design A Circuits and Systems Perspective, 4th Edition/번역_KR/06_상호연결.md` — 금속 배선층(BEOL) 구조와 기생 성분.
