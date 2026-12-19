---
title: 오토마타부터 시작하는 계산이론과 프로그래밍 언어
source: 대화 정리 (2026-10-05) — Claude 초안. 개념 출처는 표준 교재(Sipser 3판 1–5장, Hopcroft·Motwani·Ullman 3판) 일반 내용. 강의자료 미사용.
related: ["[[02_Formal_Language_Two_Roles]]", "[[19_Semantics_Flow]]"]
domain: [theory, programming-languages, compilers]
status: draft-claude
---

# 오토마타부터 시작하는 계산이론과 프로그래밍 언어

**한 줄**: 오토마타는 글자를 하나씩 읽으며 상태만 바꾸는 가장 단순한 계산 기계이고, 기억장치를 붙일수록 센 기계가 되며, 그 단계가 그대로 컴파일러 앞단 구조와 정적 분석의 한계가 된다.

## 0. 이 노트에서 잡을 것

- **오토마타가 무엇인가**: 기계 하나를 직접 손으로 돌려 본다.
- **기계의 사다리**: 기억장치가 없으면 유한 오토마타, 스택을 붙이면 푸시다운 오토마타, 테이프를 붙이면 튜링 기계.
- **프로그래밍 언어와 만나는 곳**: 렉서·파서는 사다리의 아래 두 칸이고, 정적 분석이 완벽할 수 없는 이유는 맨 위 칸의 한계다.

## 1. 오토마타란: 상태만 기억하는 기계

**정의를 말로 하면**

- 입력 문자열을 **왼쪽부터 한 글자씩** 읽는다.
- 기억하는 것은 **지금 어느 상태인가** 하나뿐이다.
- 지금 상태와 방금 읽은 글자로 **다음 상태가 정해진다**. 이 규칙을 전이(transition)라 한다.
- 다 읽었을 때 **수락 상태**에 있으면 "예", 아니면 "아니오".

**일상 예**: 지하철 개찰구. 상태는 잠김·열림 두 개뿐이고, "카드 찍기"를 읽으면 열림으로, "통과"를 읽으면 잠김으로 간다. 과거에 몇 명이 지나갔는지는 기억하지 않는다.

### 직접 돌려 보기: "1이 짝수 개인가?"

알파벳은 {0, 1}. 1의 개수가 짝수인 문자열만 "예"라고 하는 기계다.

<figure><svg viewBox="0 0 520 200" style="max-width:600px" role="img" aria-label="짝·홀 두 상태를 가진 유한 오토마타. 0은 제자리, 1은 반대 상태로 이동">
<defs><marker id="ahA" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--fg)"/></marker></defs>
<line x1="70" y1="112" x2="130" y2="112" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#ahA)"/>
<text x="70" y="100" font-size="13" fill="var(--sub)">시작</text>
<circle cx="170" cy="112" r="36" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/>
<circle cx="170" cy="112" r="29" fill="none" stroke="var(--accent)" stroke-width="1.5"/>
<text x="170" y="118" text-anchor="middle" font-size="16" font-weight="600" fill="var(--fg)">짝</text>
<circle cx="350" cy="112" r="36" fill="var(--card)" stroke="var(--accent)" stroke-width="2"/>
<text x="350" y="118" text-anchor="middle" font-size="16" font-weight="600" fill="var(--fg)">홀</text>
<path d="M200,92 Q260,52 320,92" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#ahA)"/>
<text x="260" y="62" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">1</text>
<path d="M320,132 Q260,172 200,132" fill="none" stroke="var(--fg)" stroke-width="1.5" marker-end="url(#ahA)"/>
<text x="260" y="176" text-anchor="middle" font-size="15" font-weight="600" fill="var(--fg)">1</text>
<path d="M156,79 C136,28 204,28 184,79" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#ahA)"/>
<text x="170" y="30" text-anchor="middle" font-size="15" fill="var(--sub)">0</text>
<path d="M336,79 C316,28 384,28 364,79" fill="none" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#ahA)"/>
<text x="350" y="30" text-anchor="middle" font-size="15" fill="var(--sub)">0</text>
<text x="416" y="108" font-size="12" fill="var(--sub)">겹원 = 수락 상태</text>
</svg><figcaption>0을 읽으면 제자리, 1을 읽으면 반대편으로 건너간다.</figcaption></figure>

입력 `1011`을 넣어 보면:

| 읽은 글자 | (시작) | 1 | 0 | 1 | 1 |
|---|---|---|---|---|---|
| 상태 | 짝 | 홀 | 홀 | 짝 | 홀 |

끝 상태가 **홀**이라 거절한다. 실제로 1이 세 개다.

**여기서 핵심**

- 이 기계는 "1을 지금까지 몇 개 봤나"를 세지 않는다. **짝/홀이라는 요약만** 들고 다닌다.
- 상태가 유한 개라서 **유한 오토마타(FA)** 라 부른다. 다음 상태가 하나로 정해지면 DFA, 여러 갈래를 동시에 허용하면 NFA다. 둘의 힘은 같다.

**용어 세 개**

- **알파벳 Σ**: 쓸 수 있는 글자 집합. 여기선 {0, 1}.
- **언어**: 문자열들의 집합. "1이 짝수 개인 문자열 전부"가 하나의 언어다.
- **기계가 언어를 인식한다**: 그 집합에 속한 문자열에만 "예"라고 한다는 뜻.

## 2. 유한 오토마타로는 못 하는 것: 괄호 짝 맞추기

`(()())`처럼 괄호 짝이 맞는지 검사하려면 **여는 괄호가 몇 개 쌓였는지** 알아야 한다.

- 그런데 여는 괄호는 100개, 10000개도 올 수 있다. 개수에 상한이 없다.
- 상태가 k개뿐인 기계는 여는 괄호 k+1개를 읽는 동안 **같은 상태를 두 번** 밟게 된다(비둘기집).
- 그러면 서로 다른 개수를 구분하지 못해 틀린 답을 낸다.
- 이걸 엄밀하게 증명하는 도구가 **펌핑 보조정리**다.

**해결: 스택 하나를 붙인다 → 푸시다운 오토마타(PDA)**

- 여는 괄호를 읽으면 push, 닫는 괄호를 읽으면 pop.
- pop할 게 없거나, 끝났는데 스택이 안 비었으면 거절.

| 읽은 글자 | ( | ( | ) | ( | ) | ) |
|---|---|---|---|---|---|---|
| 스택 (위가 오른쪽) | ( | (( | ( | (( | ( | 비어 있음 → 수락 |

## 3. 스택으로도 모자라면: 튜링 기계

- $a^n b^n c^n$ (a, b, c가 같은 개수로 순서대로) 같은 언어는 스택 하나로 안 된다. a 개수를 b와 비교하느라 pop해 버리면 c와 비교할 정보가 사라진다.
- **튜링 기계(TM)**: 무한히 긴 테이프에 **읽고, 쓰고, 좌우로 움직일** 수 있는 기계.
- 유한 제어부 = CPU, 테이프 = 메모리라고 보면 지금 컴퓨터의 추상 모델이다.

<figure style="overflow-x:auto"><svg style="min-width:600px" viewBox="0 0 720 236" role="img" aria-label="유한 오토마타, 푸시다운 오토마타, 튜링 기계의 구조 비교. 같은 유한 제어부에 기억장치만 다르다">
<defs><marker id="ahB" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--sub)"/></marker></defs>
<rect x="50" y="30" width="140" height="48" rx="8" fill="var(--card)" stroke="var(--accent)" stroke-width="1.8"/>
<text x="120" y="52" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">상태</text>
<text x="120" y="69" text-anchor="middle" font-size="11" fill="var(--sub)">유한 개</text>
<text x="120" y="140" text-anchor="middle" font-size="13" fill="var(--sub)">추가 기억 없음</text>
<text x="120" y="204" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">유한 오토마타</text>
<text x="120" y="222" text-anchor="middle" font-size="12" fill="var(--sub)">정규언어</text>
<rect x="290" y="30" width="140" height="48" rx="8" fill="var(--card)" stroke="var(--accent)" stroke-width="1.8"/>
<text x="360" y="52" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">상태</text>
<text x="360" y="69" text-anchor="middle" font-size="11" fill="var(--sub)">유한 개</text>
<line x1="360" y1="78" x2="360" y2="102" stroke="var(--sub)" stroke-width="1.5" marker-start="url(#ahB)" marker-end="url(#ahB)"/>
<rect x="330" y="106" width="60" height="22" fill="var(--card)" stroke="var(--c-circ)" stroke-width="1.6"/>
<rect x="330" y="128" width="60" height="22" fill="var(--card)" stroke="var(--c-circ)" stroke-width="1.6"/>
<rect x="330" y="150" width="60" height="22" fill="var(--card)" stroke="var(--c-circ)" stroke-width="1.6"/>
<text x="360" y="122" text-anchor="middle" font-size="13" fill="var(--fg)">(</text>
<text x="360" y="144" text-anchor="middle" font-size="13" fill="var(--fg)">(</text>
<text x="360" y="166" text-anchor="middle" font-size="13" fill="var(--fg)">(</text>
<text x="400" y="132" font-size="12" font-weight="600" fill="var(--c-circ)">스택</text>
<text x="400" y="148" font-size="11" fill="var(--sub)">맨 위만 접근</text>
<text x="360" y="204" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">푸시다운 오토마타</text>
<text x="360" y="222" text-anchor="middle" font-size="12" fill="var(--sub)">문맥자유언어</text>
<rect x="530" y="30" width="140" height="48" rx="8" fill="var(--card)" stroke="var(--accent)" stroke-width="1.8"/>
<text x="600" y="52" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">상태</text>
<text x="600" y="69" text-anchor="middle" font-size="11" fill="var(--sub)">유한 개</text>
<line x1="600" y1="78" x2="600" y2="114" stroke="var(--sub)" stroke-width="1.5" marker-start="url(#ahB)" marker-end="url(#ahB)"/>
<rect x="530" y="118" width="28" height="28" fill="var(--card)" stroke="var(--c-circ)" stroke-width="1.6"/>
<rect x="558" y="118" width="28" height="28" fill="var(--card)" stroke="var(--c-circ)" stroke-width="1.6"/>
<rect x="586" y="118" width="28" height="28" fill="var(--card)" stroke="var(--c-circ)" stroke-width="2.6"/>
<rect x="614" y="118" width="28" height="28" fill="var(--card)" stroke="var(--c-circ)" stroke-width="1.6"/>
<rect x="642" y="118" width="28" height="28" fill="var(--card)" stroke="var(--c-circ)" stroke-width="1.6"/>
<text x="544" y="137" text-anchor="middle" font-size="13" fill="var(--fg)">a</text>
<text x="572" y="137" text-anchor="middle" font-size="13" fill="var(--fg)">b</text>
<text x="600" y="137" text-anchor="middle" font-size="13" fill="var(--fg)">X</text>
<text x="628" y="137" text-anchor="middle" font-size="13" fill="var(--fg)">c</text>
<text x="656" y="137" text-anchor="middle" font-size="13" fill="var(--sub)">␣</text>
<text x="690" y="137" text-anchor="middle" font-size="13" fill="var(--sub)">…</text>
<text x="600" y="168" text-anchor="middle" font-size="12" font-weight="600" fill="var(--c-circ)">테이프 · 읽기 쓰기 좌우 이동</text>
<text x="600" y="204" text-anchor="middle" font-size="14" font-weight="700" fill="var(--fg)">튜링 기계</text>
<text x="600" y="222" text-anchor="middle" font-size="12" fill="var(--sub)">계산 가능한 전부</text>
</svg><figcaption>세 기계 모두 제어부(빨강)는 같고, 붙은 기억장치(주황)만 다르다. 힘의 차이는 기억장치에서 나온다.</figcaption></figure>

**더 센 기계는 없다: Church–Turing 논제**

- 지금까지 제안된 계산 모델은 전부 튜링 기계와 같거나 약했다.
- Church의 **λ-계산**(함수만으로 계산을 적는 체계)도 튜링 기계와 정확히 같은 힘이다. 둘 다 1936년에 나왔다.
- 그래서 "알고리즘으로 풀 수 있다" = "튜링 기계로 풀 수 있다"로 정의한다.

## 4. 한 표로 정리

| 기계 | 붙은 기억 | 인식하는 언어 | 적는 법 | 실제로 쓰이는 곳 |
|---|---|---|---|---|
| 유한 오토마타 | 없음 | 정규언어 | 정규식 | 렉서, grep, 입력 형식 검사 |
| 푸시다운 오토마타 | 스택 1개 | 문맥자유언어 | 문맥자유문법 (BNF) | 파서 |
| 튜링 기계 | 무한 테이프 | 재귀열거 언어 | 제한 없는 문법 | 범용 프로그래밍 언어 자체 |

- **포함관계**: 정규 ⊂ 문맥자유 ⊂ 결정가능 ⊂ 재귀열거. 아래 기계로 되는 건 위 기계로도 된다.
- 문맥의존 언어(선형 제한 오토마타)는 표준 교재에서 짧게만 다루고 실무에서 거의 안 쓰여 뺐다.

## 5. 튜링 기계도 못 푸는 문제: 정지 문제

가장 센 기계에도 한계가 있다.

- **질문**: "프로그램 P에 입력 x를 주면 언젠가 멈추는가?"
- **결론**: 모든 P, x에 대해 항상 맞게 답하는 프로그램은 **존재하지 않는다**. 이걸 결정불가능(undecidable)이라 한다.

**증명 직관 (대각선 논법)**

그런 판정기 `halts`가 있다고 가정하고, 일부러 반대로 행동하는 프로그램을 만든다.

```python
def troll(P):
    if halts(P, P):   # P에 자기 자신을 넣으면 멈춘다고?
        while True:   # 그럼 나는 영원히 돈다
            pass
    else:
        return        # 안 멈춘다고? 그럼 나는 바로 멈춘다
```

`troll(troll)`은 멈출까?

- 멈춘다고 `halts`가 답하면, `troll`은 영원히 돈다.
- 안 멈춘다고 답하면, `troll`은 바로 멈춘다.
- 어느 쪽이든 `halts`가 틀린다. 따라서 `halts`는 처음부터 존재할 수 없다.

## 6. 프로그래밍 언어로 넘어가기

### 6.1 "언어"라는 말의 뜻이 다르다

- **계산이론**: 언어 = 문자열의 집합. 관심사는 "이 문자열이 집합에 속하나?".
- **프로그래밍 언어론**: 언어 = 문법(syntax) + 의미(semantics). 관심사는 "이 문자열이 무슨 계산을 뜻하나?".
- 계산이론은 PL의 **문법 절반**을 정확히 다루고, 의미 절반은 PL이 따로 체계를 세운다(operational·denotational semantics).

### 6.2 컴파일러 앞단 = 오토마타 사다리의 아래 두 칸

<figure style="overflow-x:auto"><svg style="min-width:600px" viewBox="0 0 720 132" role="img" aria-label="컴파일러 앞단 파이프라인. 렉서는 유한 오토마타, 파서는 스택 기계, 타입 검사와 분석은 결정불가능 영역이라 근사">
<defs><marker id="ahC" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="var(--sub)"/></marker></defs>
<rect x="8" y="30" width="136" height="60" rx="8" fill="var(--inset)" stroke="var(--line-2)" stroke-width="1.5"/>
<text x="76" y="56" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">소스 코드</text>
<text x="76" y="74" text-anchor="middle" font-size="11" fill="var(--sub)">글자의 나열</text>
<line x1="144" y1="60" x2="182" y2="60" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#ahC)"/>
<rect x="186" y="30" width="150" height="60" rx="8" fill="var(--card)" stroke="var(--c-plse)" stroke-width="1.8"/>
<text x="261" y="56" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">렉서</text>
<text x="261" y="74" text-anchor="middle" font-size="11" fill="var(--sub)">정규식 → DFA</text>
<line x1="336" y1="60" x2="374" y2="60" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#ahC)"/>
<rect x="378" y="30" width="150" height="60" rx="8" fill="var(--card)" stroke="var(--c-plse)" stroke-width="1.8"/>
<text x="453" y="56" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">파서</text>
<text x="453" y="74" text-anchor="middle" font-size="11" fill="var(--sub)">문맥자유문법 · 스택</text>
<line x1="528" y1="60" x2="566" y2="60" stroke="var(--sub)" stroke-width="1.5" marker-end="url(#ahC)"/>
<rect x="570" y="30" width="142" height="60" rx="8" fill="var(--card)" stroke="var(--accent)" stroke-width="1.8" stroke-dasharray="6 4"/>
<text x="641" y="56" text-anchor="middle" font-size="14" font-weight="600" fill="var(--fg)">타입 검사 · 분석</text>
<text x="641" y="74" text-anchor="middle" font-size="11" fill="var(--sub)">문법 밖 규칙 · 근사</text>
<text x="163" y="112" text-anchor="middle" font-size="11" fill="var(--sub)">글자</text>
<text x="355" y="112" text-anchor="middle" font-size="11" fill="var(--sub)">토큰</text>
<text x="547" y="112" text-anchor="middle" font-size="11" fill="var(--sub)">구문 트리</text>
</svg><figcaption>실선 두 칸은 오토마타로 정확히 풀리고, 점선 칸부터는 결정불가능성 때문에 근사가 들어간다.</figcaption></figure>

- **렉서**: `if`, 변수 이름, 숫자 같은 토큰 규칙을 정규식으로 적고, 도구가 정규식 → NFA → DFA로 바꿔 돌린다. ocamllex·flex가 이 변환을 자동으로 한다.
- **파서**: 괄호·중첩 블록·`if-else` 같은 구조는 짝 맞추기라 스택이 필요하다. LL·LR 파서는 스택을 쓰는 기계이고, menhir·yacc가 문법에서 파서를 만들어 준다.
- **문법으로 못 잡는 규칙**: "변수는 선언한 뒤에 써야 한다", "더하기 양쪽 타입이 맞아야 한다"는 문맥자유문법으로 표현할 수 없다. 그래서 파서 뒤에 **의미분석·타입 검사 단계가 따로** 있다. 컴파일러 단계 구분 자체가 기계 사다리의 경계를 따라 그어져 있다.

### 6.3 정지 문제가 정적 분석의 한계를 정한다

- 거의 모든 실용 언어는 튜링 기계와 같은 힘(튜링 완전)이다. 그래서 정지 문제가 그대로 따라온다.
- **Rice 정리**: 프로그램의 **동작**에 관한 자명하지 않은 성질은 전부 결정불가능하다.
	- "null을 역참조하는 실행이 있나?"
	- "배열 범위를 넘는 접근이 있나?"
	- "이 함수는 항상 종료하나?"
- 그래서 분석기는 다음 셋을 **동시에** 가질 수 없다.
	- **항상 끝난다**
	- **sound**: 진짜 버그를 하나도 놓치지 않는다
	- **complete**: 없는 버그를 경고하지 않는다(오탐 없음)
- 실용 분석기는 "항상 끝난다"를 지키고 sound·complete 중 하나를 양보한다.

**타입 시스템 = 결정가능한 보수적 근사**

```ocaml
if true then 1 else "a"   (* 실행하면 항상 1인데, 타입 검사기는 거절한다 *)
```

- 타입 검사기는 항상 끝나고, 통과한 프로그램에서 특정 오류가 안 난다는 것은 보장한다(sound).
- 그 대가로 실제로는 안전한 프로그램 일부를 거절한다(incomplete).
- **요약해석(abstract interpretation)** 은 이런 근사를 체계적으로 설계하는 이론이다.

### 6.4 일부러 힘을 줄인 언어들

결정불가능성을 피하려고 튜링 완전성을 포기하는 설계가 있다.

- **정규식**: 정규언어 안에 머물면 매칭이 입력 길이에 비례해 끝난다. 역참조(`\1`)를 넣는 순간 정규언어를 벗어나고 최악 시간이 폭발할 수 있다.
- **Coq·Agda·Lean**: 모든 함수가 종료해야 한다. 그 대신 프로그램을 증명으로 쓸 수 있다.
- **재귀 없는 SQL, eBPF**: 종료가 보장되거나 검증기가 분석할 수 있는 범위로 제한한다.

"표현력을 얼마나 줄 것인가"는 "무엇을 판정 가능하게 남길 것인가"와 맞바꾸는 선택이다.

### 6.5 λ-계산과 함수형 언어

- λ-계산은 "함수를 만들고, 함수에 값을 넣는다" 두 동작만으로 계산 전부를 적는다.
- Lisp·ML·OCaml·Haskell은 λ-계산에 이름·타입·자료구조를 얹은 언어다. 작은 언어의 인터프리터를 짜는 과제는 사실상 λ-계산을 구현하는 일이다.
- **Curry–Howard 대응**: 타입 = 명제, 프로그램 = 증명. Coq 같은 증명 보조기가 프로그래밍 언어 모양을 하고 있는 이유다.

## 7. 스스로 확인

<details><summary>유한 오토마타는 왜 괄호 짝을 못 맞추나?</summary>
상태가 k개면 여는 괄호를 k+1개 읽는 동안 같은 상태를 두 번 밟는다. 서로 다른 개수를 구분할 기억이 없어 어느 한쪽에서 틀린다.
</details>

<details><summary>렉서와 파서를 왜 따로 두나?</summary>
토큰 규칙은 정규언어라 DFA로 빠르게 끝나고, 중첩 구조는 문맥자유라 스택이 필요하다. 힘이 다른 두 문제를 각자 맞는 기계로 푼다.
</details>

<details><summary>"오탐 없고 놓치는 것도 없는 정적 분석기"를 만들 수 없는 이유는?</summary>
그런 분석기가 있으면 "이 지점까지 실행이 도달하나"를 정확히 판정할 수 있고, 프로그램 끝 지점에 적용하면 정지 문제를 푸는 셈이 된다. 정지 문제는 결정불가능하므로 모순이다.
</details>

<details><summary>타입 시스템은 sound와 complete 중 무엇을 택했나?</summary>
sound. 통과한 프로그램의 안전은 보장하고, 대신 안전한 프로그램 일부도 거절한다.
</details>

## 8. 컴퓨터 아키텍처 관점

- **유한 오토마타 = 하드웨어 제어기**: 캐시 일관성 프로토콜(MESI)·버스 중재기·파이프라인 제어는 전부 유한 상태기계로 설계하고 검증한다. 상태 수가 유한하니 모델 검사로 전수 확인할 수 있다.
- **튜링 기계의 테이프 = 메모리**: 실제 기계는 메모리가 유한하므로 엄밀히는 거대한 유한 오토마타다. 그래도 상태 수가 너무 커서 이론적으로는 튜링 기계로 다룬다.
