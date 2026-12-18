# 컴퓨터 시스템

**https://lecarchi16.github.io**

튜링 기계에서 출발해 프로그래밍 언어와 컴파일러를 거쳐 컴퓨터 아키텍처까지 내려가는 흐름으로 정리한 개념 노트입니다.

## 분야

| | 분야 | 노트 | 바로가기 |
|---|---|---:|---|
| 01 | 계산 이론 | 3 | [오토마타 → 튜링 기계 → 정지 문제 · 오토마타와 회로](https://lecarchi16.github.io/01_Theory_of_Computation/index.html) |
| 02 | 프로그래밍 언어 | 20 | [문법·의미론·타입 시스템](https://lecarchi16.github.io/02_Programming_Languages/index.html) |
| 03 | 컴파일러 | 2 | [컴파일러의 흐름·빌드 툴체인](https://lecarchi16.github.io/03_Compilers/index.html) |
| 04 | 컴퓨터 아키텍처 | 102 | [디지털 논리부터 AI 가속기·메모리·인터커넥트까지](https://lecarchi16.github.io/#04_Computer_Architecture) |
| 05 | 그래픽스 | 39 | [렌더링 파이프라인부터 레이트레이싱까지](https://lecarchi16.github.io/05_Computer_Graphics/index.html) |

컴퓨터 아키텍처 노트는 16개 단원으로 나뉩니다. 디지털 논리·ISA·파이프라인·캐시 같은 기초에서 시작해 CPU·GPU 마이크로아키텍처, AI 가속기와 LLM 서빙, HBM·CXL 같은 메모리·인터커넥트, 칩 설계·제조 공정까지 이어집니다.

## 저장소 구성

- `01_Theory_of_Computation/` ~ `05_Computer_Graphics/` — 노트 원본(md). Obsidian에서 그대로 열어 씁니다.
- `docs/` — md에서 만든 사이트(정적 HTML). GitHub Pages가 이 폴더를 배포합니다.
- `build.py` — md를 `docs/`의 HTML로 바꾸는 스크립트. 저장소 안 파일만 읽는다(`pip install flask pyyaml`).
- `templates.html` — 페이지 틀(머리·아키텍처 노트·분야·분야 노트·첫 화면). `units.json` — 아키텍처 단원 순서와 이름. `static/vendor` — marked·KaTeX·mermaid.
- `static/site.css`·`static/site.js` — 모든 페이지가 같이 쓰는 스타일과 렌더 스크립트. 모양을 고칠 땐 여기 한 곳만 고친다(주소 뒤 해시가 바뀌어 캐시도 건너뛴다).
