# 빌드 툴체인 (전처리→컴파일→링크 · GCC/MSVC · Make/CMake · 라이브러리)

> 날짜 2026-06-21 · 출처: C++/OpenGL 데스크톱 실습 환경을 파다 나온 기초정리(대화). 초안 Claude, 검수 필요.
> 컴파일러가 "소스→IR→기계어"라면, 이 노트는 그 컴파일러를 **둘러싼 빌드 과정 전체**(전처리·링크·라이브러리·빌드자동화).
> 짝: 언어 실행모델은 [[topic_execution_models_Claude]](컴파일 vs 인터프리터).

핵심 질문: **"텍스트 소스가 어떻게 실행파일이 되는가", 거기 누가 끼는가.**

---

## 1. 빌드 4단계
```
main.cpp (텍스트 소스)
   │ ① 전처리 preprocessor  #include·#define 펼치기, 주석 제거
   ▼ .i
   │ ② 컴파일 compiler       C++ → 어셈블리. 문법체크·최적화   ← "컴파일러 본체"는 여기
   ▼ .s
   │ ③ 어셈블 assembler      어셈블리 → 기계어
   ▼ .o/.obj  (기계어 "조각", 미완성)
   │ ④ 링크 linker           여러 .o + 라이브러리 연결, 주소 확정
   ▼
실행파일 .exe/a.out ✅
```
**왜 나뉘나**: ①~③은 **파일마다 따로**. 한 파일만 고치면 그 `.o`만 다시 → 증분 빌드(빠름). = 분리 컴파일.
- **컴파일 에러** = ②(문법: 세미콜론·타입).
- **링크 에러** = ④(`undefined reference`: 선언만 하고 구현/라이브러리 안 붙임).
  둘 구분이 디버깅의 절반.

> 컴파일러 수업(Dragon book)의 lexing→parsing→타입검사→IR→코드생성은 전부 위 **② 안**의 세부단계.
> 이 노트는 그 바깥(①③④ + 빌드도구)을 본다.

---

## 2. 컴파일러: GCC / Clang / MSVC
②③④를 수행. 역할 같고 만든 곳·무대 다름.

| 컴파일러 | 명령 | 만든 곳 | 무대 |
|---|---|---|---|
| **GCC** | `gcc`/`g++` | GNU | Linux 표준 |
| **Clang** | `clang++` | LLVM·Apple | Mac, 요즘 대세 |
| **MSVC** | `cl.exe` | Microsoft | Windows/Visual Studio |
| MinGW | `gcc` | GCC의 Win 이식 | Win에서 GCC 쓸 때 |

`g++ main.cpp -o main` 한 줄 = ①~④ 한 방에. (COSE312 컴파일러는 GCC/리눅스 계열)

---

## 3. 라이브러리 = 남이 만든 기계어 부품 (④에서 붙음)
| | 정적 static | 동적 dynamic |
|---|---|---|
| 확장자 | `.lib`(win)/`.a`(linux) | `.dll`(win)/`.so`(linux) |
| 시점 | 빌드 때 **실행파일에 박힘** | 실행 때 **따로 불러옴** |
| 크기/배포 | 큼 / exe 하나면 끝 | 작음(공유) / **dll 같이 배포** |

- import lib: Windows에서 `.lib`(링크용)+`.dll`(실행용)이 둘 다 있는 건 정상.
  `.lib`이 "그 함수 dll에 있다"를 ④에 알려주는 안내서. 실행 땐 `.dll`이 exe 옆에 있어야 함(없으면 `dll not found`).

---

## 4. 빌드 자동화 — Make → CMake
- **Make / Makefile**: 컴파일·링크 명령을 적어두고 `make` 한 줄. 바뀐 파일만 다시. = 빌드 비서.
- **CMake (메타빌드)**: 환경마다 빌드설정이 다른 문제를 해결. `CMakeLists.txt` 하나로 →
  ```
                ┌ Windows → Visual Studio .sln (→ MSVC)
  CMakeLists.txt ┼ Linux   → Makefile          (→ GCC)
                └ Mac     → Xcode              (→ Clang)
  ```
  **CMake는 컴파일을 직접 안 한다** — 컴파일러에 넘길 빌드파일을 생성할 뿐(build generator).

전체 계층:
```
CMake → Make/VS솔루션 → GCC/MSVC → .exe+.dll
(생성)   (지휘)          (컴파일)    (결과)
```

---

## 5. IDE vs 컴파일러 (헷갈림 주의)
- **Visual Studio = IDE**: 에디터+디버거+빌드버튼+**MSVC**를 묶은 것. 실제 컴파일은 안의 MSVC(cl.exe).
- **IDE(껍데기) ≠ 컴파일러(일꾼)**. VS Code는 이름과 달리 에디터 — 컴파일러 따로 필요.

---

## 6. C++ 표준 vs ABI (왜 호환되고, 왜 x64 강제)
- **소스 호환**: 모두 같은 C++ 표준 문법(C++11/17/20…) 구현 → 같은 `.cpp`가 양쪽서 컴파일.
- **ABI 비호환**: 컴파일 결과 내부규약(이름 맹글링·구조체 배치)이 컴파일러·비트수마다 다름.
  → MSVC `.lib`와 GCC 오브젝트 섞어 링크하면 깨짐. → 라이브러리는 "내 컴파일러·내 비트수(x64)" 빌드를 써야.
  (예: 동봉 freeglut가 64비트라 x64로 컴파일 강제)

---

## 7. 응용 예 — C++/OpenGL 데스크톱 실습의 빌드 흐름
```
스켈레톤(main.cpp + CMakeLists.txt + freeglut/ + glew/)
 ① cmake -S . -B build -G "Visual Studio 17 2022" -A x64
 ▼ build/에 .sln 생성(경로·x64 자동)
 ② Visual Studio(MSVC)로 빌드
 ▼ main.exe + freeglut.dll·glew32.dll(옆에 둠)
 ③ 실행 → 3D 뷰어
```
준비물: Visual Studio 2022(C++ 데스크톱 워크로드) + CMake. (freeglut/glew=동봉, OpenGL=드라이버 제공)

---

## 용어 사전
| 용어 | 한 줄 |
|---|---|
| 툴체인 | 소스→실행파일 도구 묶음 |
| 전처리기 | #include·#define 펼치는 1단계 |
| 오브젝트(.o/.obj) | 파일별 기계어 조각(미완성) |
| 링커 | 조각+라이브러리 합쳐 실행파일 완성 |
| 정적/동적 라이브러리 | 박힘(.lib/.a) / 따로 부름(.dll/.so) |
| Make / CMake | 빌드 자동화 / 환경별 빌드파일 생성 |
| IDE | 에디터+디버거+컴파일러 묶음 |
| ABI | 컴파일된 바이너리 내부규약(컴파일러마다 다름) |

---

**막힌점·다음확인**:
- [ ] 실제 C++ 스켈레톤 `cmake … -A x64` → `.sln` 빌드 직접 해보기
- [ ] dll 빼보며 동적링크 체감 / 정적빌드와 비교
- [ ] (심화) 이름 맹글링이 ABI를 어떻게 깨는지 예시
- [ ] 이 ②단계 내부 = COSE312 컴파일러 수업 내용과 연결지어 정리
