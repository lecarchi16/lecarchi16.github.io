// 모든 페이지 공통: 마크다운·수식·다이어그램 렌더와 논문 카드
function protectMath(raw) {
  const store = [];
  const KEY = 'MB' + Math.random().toString(36).slice(2, 8);
  const put = (s) => { store.push(s); return KEY + (store.length - 1) + KEY; };
  const mathRe = /\$\$[\s\S]+?\$\$|\\\[[\s\S]+?\\\]|\\\([\s\S]+?\\\)|\$(?:\\.|[^$\\\n])+\$/g;
  const codeRe = /```[\s\S]*?```|`[^`\n]*`/g;
  let out = '', last = 0, m;
  while ((m = codeRe.exec(raw))) {
    out += raw.slice(last, m.index).replace(mathRe, put) + m[0];
    last = codeRe.lastIndex;
  }
  out += raw.slice(last).replace(mathRe, put);
  return { text: out, store, KEY };
}
function restoreMathNodes(el, store, KEY) {
  if (!store.length) return;
  const re = new RegExp(KEY + '(\\d+)' + KEY, 'g');
  const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
  const targets = [];
  let n;
  while ((n = walker.nextNode())) { if (n.nodeValue.indexOf(KEY) !== -1) targets.push(n); }
  targets.forEach(node => {
    const frag = document.createDocumentFragment();
    let last = 0, m;
    re.lastIndex = 0;
    while ((m = re.exec(node.nodeValue))) {
      frag.appendChild(document.createTextNode(node.nodeValue.slice(last, m.index)));
      frag.appendChild(document.createTextNode(store[+m[1]]));
      last = re.lastIndex;
    }
    frag.appendChild(document.createTextNode(node.nodeValue.slice(last)));
    node.parentNode.replaceChild(frag, node);
  });
}

const strip = t => t.replace(/^---[\s\S]*?---\n/, '');
const dark = matchMedia('(prefers-color-scheme: dark)').matches;
mermaid.initialize({ startOnLoad:false, theme: 'base', securityLevel:'loose',
  themeVariables: {
    fontFamily: "'Pretendard Variable',Pretendard,'Noto Sans KR','Malgun Gothic',sans-serif",
    fontSize: '13px',
    primaryColor: dark ? '#242830' : '#faf8f4',
    primaryTextColor: dark ? '#e8e5df' : '#221f1b',
    primaryBorderColor: dark ? '#3a3f48' : '#d8d2c6',
    lineColor: dark ? '#6b7280' : '#a29a8c',
    edgeLabelBackground: dark ? '#1b1e23' : '#fbfaf7',
    clusterBkg: 'transparent',
  },
  flowchart: { htmlLabels: true, useMaxWidth: true, nodeSpacing: 28, rankSpacing: 42, padding: 8, curve: 'basis' } });
// marked(CommonMark)는 닫는 **가 문장부호 뒤·CJK 앞이면 flanking 규칙상 안 닫힘 → 제로폭공백 삽입으로 복구
function cjkBold(s) { return s.replace(/([)\]}）】.,·:;!?])(\*\*?)(?=[가-힣])/g, '$1​$2'); }
/* GFM 취소선 끄기 — 강의노트에 ~ 가 범위(1~3)·근사·수식으로 자주 나오는데 마크다운이 이를
   취소선으로 렌더해 글이 지워진 것처럼 보인다. 이 사이트에서 취소선은 쓸 일이 없다. */
marked.use({ tokenizer: { del() { return false; } } });
/* marked 최신판은 heading id를 자동 생성 안 함(구버전 headerIds가 빠짐) — 허브 페이지에서
   섹션으로 바로 스크롤하는 앵커 링크(#세미나 등)가 필요해서 직접 붙인다. 중복 제목은 -2, -3… */
function slugifyHeadings(el) {
  const seen = {};
  el.querySelectorAll('h2, h3').forEach(h => {
    let base = h.textContent.trim().replace(/\s+/g, '-');
    seen[base] = (seen[base] || 0) + 1;
    h.id = seen[base] > 1 ? `${base}-${seen[base]}` : base;
  });
}
function hydrateWidgets(root) {
  root.querySelectorAll('[data-widget="kvcalc"]').forEach(widget => {
    if (widget.dataset.ready) return;
    widget.classList.add('wdg', 'aibox');
    widget.innerHTML = `
      <h3>KV 캐시 용량 계산기</h3>
      <label class="wrow"><span>모델 구조</span><select data-kv="model">
        <option value="mha">MHA 예시 · 32층 / 32 KV 헤드</option>
        <option value="gqa">GQA 예시 · 32층 / 8 KV 헤드</option>
        <option value="large">큰 GQA 예시 · 80층 / 8 KV 헤드</option>
        <option value="custom">직접 입력</option>
      </select></label>
      <div class="kvfields">
        <label><span>층수</span><input data-kv="layers" type="number" min="1" max="1024" step="1" value="32" required></label>
        <label><span>KV 헤드 수</span><input data-kv="heads" type="number" min="1" max="1024" step="1" value="32" required></label>
        <label><span>헤드 차원</span><input data-kv="dim" type="number" min="1" max="4096" step="1" value="128" required></label>
        <label><span>시퀀스 길이 · 토큰</span><input data-kv="tokens" type="number" min="1" max="10000000" step="1" value="4096" required></label>
        <label><span>배치 크기</span><input data-kv="batch" type="number" min="1" max="1000000" step="1" value="1" required></label>
        <label><span>메모리 용량 · GiB</span><input data-kv="memory" type="number" min="0.125" max="1048576" step="any" value="80" required></label>
      </div>
      <label class="wrow"><span>KV 정밀도</span><select data-kv="bytes">
        <option value="2">FP16 / BF16 · 2바이트</option>
        <option value="1">8-bit · 1바이트 (이론값)</option>
        <option value="0.5">4-bit · 0.5바이트 (이론값)</option>
      </select></label>
      <div class="wout" aria-live="polite">
        <div data-kv="result"><b class="kvresult" data-kv="total"></b>
          <div class="estnote" data-kv="per-token"></div>
          <div class="libbar"><i data-kv="bar"></i></div>
          <div data-kv="ratio"></div>
        </div>
        <div class="kverror" data-kv="error"></div>
      </div>
      <p class="estnote" style="margin-top:12px">2(K·V) × 층수 × KV 헤드 수 × 헤드 차원 × 토큰 수 × 배치 × 원소 바이트</p>
      <p class="estnote">요청마다 같은 시퀀스 길이를 가정한 KV 용량 추정입니다. 모델 가중치·활성값·양자화 메타데이터·단편화는 제외합니다. 1 GiB = 2³⁰바이트.</p>`;
    const get = key => widget.querySelector('[data-kv="' + key + '"]');
    const fields = ['layers', 'heads', 'dim', 'tokens', 'batch', 'memory'];
    function update() {
      const valid = fields.every(key => get(key).validity.valid && Number.isFinite(get(key).valueAsNumber));
      const values = Object.fromEntries(fields.map(key => [key, get(key).valueAsNumber]));
      const perToken = 2 * values.layers * values.heads * values.dim * Number(get('bytes').value);
      const bytes = perToken * values.tokens * values.batch;
      const safe = Number.isFinite(bytes) && bytes <= Number.MAX_SAFE_INTEGER;
      get('result').hidden = !valid || !safe;
      get('error').textContent = !valid ? '입력값을 확인하세요. 모든 항목에 범위 안의 양수를 입력하세요.' : !safe ? '계산 범위를 초과했습니다. 입력값을 줄여주세요.' : '';
      if (!valid || !safe) return;
      const gib = bytes / (2 ** 30);
      const percent = gib / values.memory * 100;
      get('total').textContent = gib.toLocaleString('ko-KR', {minimumFractionDigits:2, maximumFractionDigits:6}) + ' GiB';
      get('per-token').textContent = '요청당 토큰 1개: ' + (perToken / 1024).toLocaleString('ko-KR', {maximumFractionDigits:3}) + ' KiB';
      get('bar').style.width = Math.min(percent, 100) + '%';
      get('ratio').textContent = '입력한 메모리의 ' + percent.toLocaleString('ko-KR', {maximumFractionDigits:2}) + '%' + (percent > 100 ? ' · 용량 초과' : ' · KV 캐시만 계산');
    }
    widget.addEventListener('input', event => {
      if (['layers', 'heads', 'dim'].includes(event.target.dataset.kv)) get('model').value = 'custom';
      update();
    });
    widget.addEventListener('change', event => {
      if (event.target === get('model') && event.target.value !== 'custom') {
        const presets = {mha:[32,32,128], gqa:[32,8,128], large:[80,8,128]};
        ['layers', 'heads', 'dim'].forEach((key, i) => { get(key).value = presets[event.target.value][i]; });
      }
      update();
    });
    widget.dataset.ready = 'true';
    update();
  });
  root.querySelectorAll('[data-widget="transform2d"]').forEach(widget => {
    if (widget.dataset.ready) return;
    widget.classList.add('wdg', 'aibox');
    widget.innerHTML = `
      <h3>S·R·T 변환 실습 — 점에 S → R → T 순서로 적용</h3>
      <label class="wrow"><span>Scale Sx</span><input data-t="sx" type="range" min="0.2" max="2.5" step="0.05" value="1"><b data-t="sx-v"></b></label>
      <label class="wrow"><span>Scale Sy</span><input data-t="sy" type="range" min="0.2" max="2.5" step="0.05" value="1"><b data-t="sy-v"></b></label>
      <label class="wrow"><span>Rotation θ</span><input data-t="rot" type="range" min="-180" max="180" step="1" value="0"><b data-t="rot-v"></b></label>
      <label class="wrow"><span>Translate Tx</span><input data-t="tx" type="range" min="-2" max="2" step="0.05" value="0"><b data-t="tx-v"></b></label>
      <label class="wrow"><span>Translate Ty</span><input data-t="ty" type="range" min="-2" max="2" step="0.05" value="0"><b data-t="ty-v"></b></label>
      <svg data-t="svg" viewBox="0 0 320 320" style="margin-top:10px"></svg>
      <div class="wout"><div data-t="matrix" style="font-family:monospace;white-space:pre;font-size:13px;color:var(--sub)"></div></div>
      <p class="estnote" style="margin-top:10px">점선 사각형=원본(단위 정사각형), 실선 사각형=변환 결과. 작은 점은 사각형의 (0.5,0.5) 꼭짓점 — 회전 방향을 보려고 표시했다. M = T·R·S를 그대로 곱한 값이다(오른쪽부터 적용: 점에 먼저 S, 그다음 R, 마지막 T).</p>`;
    const get = key => widget.querySelector('[data-t="' + key + '"]');
    const PX = 40; // 1 수학 단위 = 40px, origin은 svg 중앙(160,160)
    const toScreen = (x, y) => [160 + x * PX, 160 - y * PX]; // svg는 y축이 아래로 가니 뒤집는다
    const mul = (a, b) => { // 3x3 행렬곱
      const r = [[0,0,0],[0,0,0],[0,0,0]];
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 3; k++) r[i][j] += a[i][k] * b[k][j];
      return r;
    };
    const apply = (m, x, y) => { const w = m[2][0]*x + m[2][1]*y + m[2][2]; return [(m[0][0]*x+m[0][1]*y+m[0][2])/w, (m[1][0]*x+m[1][1]*y+m[1][2])/w]; };
    function update() {
      const sx = get('sx').valueAsNumber, sy = get('sy').valueAsNumber, deg = get('rot').valueAsNumber;
      const tx = get('tx').valueAsNumber, ty = get('ty').valueAsNumber, rad = deg * Math.PI / 180;
      get('sx-v').textContent = sx.toFixed(2); get('sy-v').textContent = sy.toFixed(2);
      get('rot-v').textContent = deg.toFixed(0) + '°';
      get('tx-v').textContent = tx.toFixed(2); get('ty-v').textContent = ty.toFixed(2);
      const S = [[sx,0,0],[0,sy,0],[0,0,1]];
      const R = [[Math.cos(rad),-Math.sin(rad),0],[Math.sin(rad),Math.cos(rad),0],[0,0,1]];
      const T = [[1,0,tx],[0,1,ty],[0,0,1]];
      const M = mul(mul(T, R), S);
      const corners = [[-0.5,-0.5],[0.5,-0.5],[0.5,0.5],[-0.5,0.5]];
      const orig = corners.map(([x,y]) => toScreen(x, y));
      const xform = corners.map(([x,y]) => toScreen(...apply(M, x, y)));
      const markDot = toScreen(...apply(M, 0.5, 0.5));
      const pts = arr => arr.map(p => p.join(',')).join(' ');
      const grid = [];
      for (let i = -3; i <= 3; i++) {
        grid.push(`<line x1="${160+i*PX}" y1="0" x2="${160+i*PX}" y2="320" stroke="var(--line)" stroke-width="1"/>`);
        grid.push(`<line x1="0" y1="${160-i*PX}" x2="320" y2="${160-i*PX}" stroke="var(--line)" stroke-width="1"/>`);
      }
      get('svg').innerHTML = grid.join('') +
        `<line x1="0" y1="160" x2="320" y2="160" stroke="var(--line-2)" stroke-width="1.5"/>` +
        `<line x1="160" y1="0" x2="160" y2="320" stroke="var(--line-2)" stroke-width="1.5"/>` +
        `<polygon points="${pts(orig)}" fill="none" stroke="var(--sub)" stroke-dasharray="4,3" stroke-width="1.5"/>` +
        `<polygon points="${pts(xform)}" fill="var(--accent)" fill-opacity="0.15" stroke="var(--accent)" stroke-width="2.5"/>` +
        `<circle cx="${markDot[0]}" cy="${markDot[1]}" r="4" fill="var(--accent)"/>`;
      const fmt = n => (n >= 0 ? ' ' : '') + n.toFixed(2);
      get('matrix').textContent = 'M = T·R·S =\n' + M.map(row => '[' + row.map(fmt).join('  ') + ']').join('\n');
    }
    widget.addEventListener('input', update);
    widget.dataset.ready = 'true';
    update();
  });
  root.querySelectorAll('[data-widget="projection"]').forEach(widget => {
    if (widget.dataset.ready) return;
    widget.classList.add('wdg', 'aibox');
    widget.innerHTML = `
      <h3>원근 vs 직교 투영 — 물체 거리에 따라 화면에 보이는 크기가 왜 달라지나</h3>
      <label class="wrow"><span>물체 거리 Z</span><input data-p="z" type="range" min="1" max="9" step="0.25" value="5"><b data-p="z-v"></b></label>
      <label class="wrow"><span>시야각 FOV</span><input data-p="fov" type="range" min="20" max="100" step="1" value="60"><b data-p="fov-v"></b></label>
      <svg data-p="svg" viewBox="0 0 480 280" style="margin-top:10px"></svg>
      <div class="wout"><div data-p="readout" style="font-size:13px;color:var(--sub);line-height:1.8"></div></div>
      <p class="estnote" style="margin-top:10px">실선(주황)=원근 투영 절두체, 점선(보라)=직교 투영 경계(거리 5에서 둘이 맞도록 고정). 빨간 막대=실제 세계 크기가 고정인 물체(높이 1). 거리가 멀어질수록 원근은 화면에 작게 찍히지만(1/거리에 비례), 직교는 거리와 무관하게 항상 같은 크기로 찍힌다.</p>`;
    const get = key => widget.querySelector('[data-p="' + key + '"]');
    const originX = 20, originY = 130, PX = 40, maxZ = 10, zRef = 5;
    function update() {
      const z = get('z').valueAsNumber, fovDeg = get('fov').valueAsNumber;
      get('z-v').textContent = z.toFixed(2); get('fov-v').textContent = fovDeg.toFixed(0) + '°';
      const halfRad = fovDeg * Math.PI / 360;
      const orthoHalfH = Math.tan(halfRad) * zRef;
      const H2 = 0.5;
      const perspScreenHalf = H2 / (z * Math.tan(halfRad));
      const orthoScreenHalf = H2 / orthoHalfH;
      const sx = zz => originX + zz * PX;
      const syTop = (zz, halfH) => originY - zz * Math.tan(halfRad) * PX * 0 - halfH * PX;
      const perspTopY = zz => originY - zz * Math.tan(halfRad) * PX;
      const perspBotY = zz => originY + zz * Math.tan(halfRad) * PX;
      const orthoTopY = originY - orthoHalfH * PX;
      const orthoBotY = originY + orthoHalfH * PX;
      const objTopY = originY - H2 * PX, objBotY = originY + H2 * PX, objX = sx(z);
      const refX = sx(zRef);
      // 시야각에 따라 선이 그림 전체를 쓸고 지나가므로 글자는 선이 닿지 않는 아래 띠(y>258)에 둔다
      get('svg').innerHTML =
        '<defs><clipPath id="pjclip"><rect x="0" y="0" width="480" height="256"/></clipPath></defs><g clip-path="url(#pjclip)">' +
        '<line x1="' + originX + '" y1="' + perspTopY(0) + '" x2="' + sx(maxZ) + '" y2="' + perspTopY(maxZ) + '" stroke="var(--accent)" stroke-width="2"/>' +
        '<line x1="' + originX + '" y1="' + perspBotY(0) + '" x2="' + sx(maxZ) + '" y2="' + perspBotY(maxZ) + '" stroke="var(--accent)" stroke-width="2"/>' +
        '<line x1="' + originX + '" y1="' + orthoTopY + '" x2="' + sx(maxZ) + '" y2="' + orthoTopY + '" stroke="var(--mem)" stroke-width="2" stroke-dasharray="5,3"/>' +
        '<line x1="' + originX + '" y1="' + orthoBotY + '" x2="' + sx(maxZ) + '" y2="' + orthoBotY + '" stroke="var(--mem)" stroke-width="2" stroke-dasharray="5,3"/>' +
        '<line x1="' + refX + '" y1="4" x2="' + refX + '" y2="256" stroke="var(--line-2)" stroke-dasharray="2,3"/>' +
        '<line x1="' + objX + '" y1="' + objTopY + '" x2="' + objX + '" y2="' + objBotY + '" stroke="var(--fg)" stroke-width="6" stroke-linecap="round"/>' +
        '<circle cx="' + originX + '" cy="' + originY + '" r="4" fill="var(--fg)"/></g>' +
        '<text x="' + refX + '" y="273" text-anchor="middle" font-size="10" fill="var(--sub)">↑ 기준(거리 5)</text>' +
        '<text x="' + (originX - 4) + '" y="273" font-size="10" fill="var(--sub)">↑ 카메라</text>';
      const pct = n => (n * 100).toFixed(0) + '%';
      get('readout').innerHTML =
        '원근 투영 — 화면에 보이는 높이: <b style="color:var(--accent)">' + pct(perspScreenHalf) + '</b> (기준 거리 대비 ' + pct(perspScreenHalf / (H2 / (zRef * Math.tan(halfRad)))) + ')<br>' +
        '직교 투영 — 화면에 보이는 높이: <b style="color:var(--mem)">' + pct(orthoScreenHalf) + '</b> (거리 바뀌어도 항상 고정)';
    }
    widget.addEventListener('input', update);
    widget.dataset.ready = 'true';
    update();
  });
}
/* 옵시디언 [[위키링크]] 문법은 marked(CommonMark)가 모르는 문법이라 대괄호째 날것으로 남는다 —
   이 앱은 옵시디언이 아니라 읽기 전용 뷰어라 실제 링크로 못 바꾸니, 최소한 괄호는 떼고 텍스트만 보여준다. */
function stripWikilinks(text) {
  return text.replace(/\[\[([^\]|]+)(?:\|([^\]]+))?\]\]/g, (_, name, alias) => alias || name);
}
function renderMdInto(el, raw) {
  const prot = raw ? protectMath(strip(stripWikilinks(raw))) : null;
  el.innerHTML = raw ? marked.parse(cjkBold(prot.text)) : '<p>아직 없음</p>';
  if (prot) restoreMathNodes(el, prot.store, prot.KEY);
  el.querySelectorAll('pre code.language-mermaid').forEach(c => {
    const d = document.createElement('div'); d.className = 'mermaid';
    d.textContent = c.textContent; c.closest('pre').replaceWith(d);
  });
  /* 후처리는 서로 독립이다. 하나가 던지면 그 뒤가 통째로 안 돌아
     (수식이 날것으로 남는 증상이 여기서 나왔다) 각각 따로 감싼다. */
  const steps = [
    () => mermaid.run({ nodes: el.querySelectorAll('.mermaid') }),
    () => hydrateWidgets(el),
    () => { if (typeof noBreakDots === 'function') noBreakDots(el); },
    () => slugifyHeadings(el),
    () => renderMath(el),
  ];
  for (const f of steps) { try { f(); } catch (e) { console.error('renderMdInto:', e); } }
}
/* 강의노트의 추론규칙·의미론 표기($...$ / $$...$$)를 KaTeX로 렌더한다.
   안 하면 유니코드 수학기호가 본문 폰트에 글리프가 없어 대체 폰트로 얇게·깨져 나온다. */
function renderMath(el) {
  if (typeof renderMathInElement !== 'function') {
    // CDN이 늦거나 실패한 경우: 로드 완료 후 한 번 더 시도(그래도 없으면 그냥 원문이 남는다)
    if (!el.dataset.mathRetry) {
      el.dataset.mathRetry = '1';
      window.addEventListener('load', () => renderMath(el), { once: true });
    }
    return;
  }
  try {
    renderMathInElement(el, {
      delimiters: [
        { left: '$$', right: '$$', display: true },
        { left: '\\[', right: '\\]', display: true },
        { left: '$', right: '$', display: false },
        { left: '\\(', right: '\\)', display: false },
      ],
      ignoredTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'],
      throwOnError: false,
    });
  } catch (e) { /* 수식 하나가 깨져도 본문 렌더는 살린다 */ }
}
// 노트·분야 페이지 공통: 본문 렌더 → 제목 중복 h1 제거 → 오른쪽 목차 + 지금 읽는 절 표시
function renderDoc(raw) {
  // 왼쪽 목록이 길다(아키텍처 130여 편) — 지금 문서가 목록 안에서 보이게 스크롤
  const side = document.querySelector('.cols > .side'), now = side && side.querySelector('a.now');
  if (now) { const s = side.getBoundingClientRect(), n = now.getBoundingClientRect();
    side.scrollTop += n.top - s.top - s.height / 3; side.scrollLeft += n.left - s.left - 16; }
  const box = document.getElementById('notemd');
  renderMdInto(box, raw);
  const h1 = box.querySelector('h1'); if (h1) h1.remove();
  const toc = document.getElementById('doctoc'), wrap = toc.closest('.doctoc');
  const hs = [...box.querySelectorAll('h2')];
  if (!hs.length) { wrap.remove(); return; }
  const hdrH = () => parseInt(css('--hdr-h')) || 48;
  const links = hs.map(function(h, i){
    h.id = 'sec' + i; h.style.scrollMarginTop = (hdrH() + 12) + 'px';
    const a = document.createElement('a'); a.href = '#sec' + i; a.textContent = h.textContent;
    toc.appendChild(a); return a;
  });
  // 넓은 화면은 오른쪽에 늘 펼쳐 두고, 좁으면 본문 위에 접어 둔다
  const wide = matchMedia('(min-width:1600px)');
  const fit = () => { wrap.open = wide.matches; };
  fit(); wide.addEventListener('change', fit);
  function spy() {
    let k = 0; const y = hdrH() + innerHeight / 3;
    hs.forEach(function(h, i){ if (h.getBoundingClientRect().top < y) k = i; });
    links.forEach(function(a, i){ a.classList.toggle('on', i === k); });
  }
  addEventListener('scroll', spy, {passive:true}); spy();
}
function el(html) { const d = document.createElement('div'); d.innerHTML = html.trim(); return d.firstElementChild; }
function paperCard(p, r, idx) {
  const num = /^\d+$/.test(String(p.num)) ? p.num : (idx == null ? '' : idx + 1);
  const st = (r || {}).status || '';
  const card = el(`<article class="pcard">
    <div class="phead"><span class="pnum">${String(num).padStart(2, '0')}</span><h3>${p.title}</h3></div>
    <div class="pmeta">${p.auth}${p.pub ? ' · 게재 ' + p.pub : ''}${p.link ? ' · <a href="' + p.link + '">arXiv ↗</a>' : ''}</div>
    ${p.breakthrough ? '<div class="bthru"><b>★ 돌파구</b>' + marked.parseInline(cjkBold(p.breakthrough)) + '</div>' : ''}
    ${p.flow && p.flow.length ? '<div class="flow">' + p.flow.map((f, j) => '<span class="fstep"><i>' + (['문제','해법','결과'][j] || '') + '</i>' + f + '</span>').join('<span class="farr">→</span>') + '</div>' : ''}
    ${fieldHtml(p.summary, p.summary_items, 'psum')}
    ${p.tool ? '<div class="ptool"><b>도구</b>' + marked.parseInline(cjkBold(p.tool)) + '</div>' : ''}
    ${p.why ? '<div class="why"><b>왜 볼만한가</b>' + marked.parseInline(cjkBold(p.why)) + '</div>' : ''}
    ${p.rev || (p.rev_items && p.rev_items.length) || p.fig || p.rmmd ? `<div class="airev"><span class="rtag">요약 정리</span>
      ${fieldHtml(p.rev, p.rev_items, '')}
      ${p.fig ? '<div class="pmmd">' + p.fig + '</div>' : (p.rmmd ? '<div class="pmmd mermaid"></div>' : '')}</div>` : ''}
    <div class="rev" data-id="${p.id}">
      <button class="rstat" data-s="관심">관심</button>
      <button class="rstat" data-s="읽음">읽음</button>
      <span class="rsave" role="status" aria-live="polite"></span>
    </div>
  </article>`);
  if (p.id) card.id = 'p' + p.id;  // 홈 '지금 읽을 것'에서 #p<ID>로 바로 온다
  card.dataset.star = p.star ? '1' : '0';
  card.dataset.status = st;
  card.dataset.search = [p.title, p.auth, p.why, p.tool, p.breakthrough, ...(p.flow || []), ...(p.summary_items || [])].join(' ').toLowerCase();
  card.querySelectorAll('.rstat').forEach(b => b.classList.toggle('on', b.dataset.s === st));
  if (!p.fig && p.rmmd) card.querySelector('.pmmd').textContent = p.rmmd;
  return card;
}
function mountPaperFilter(grid, papers, countEl) {
  if (!grid || !papers || papers.length < 2) return;
  const hasStar = papers.some(p => p.star);
  const bar = el(`<div class="pfilter" role="region" aria-label="선별 논문 필터">
    <button type="button" data-f="all" class="on">전체</button>
    ${hasStar ? '<button type="button" data-f="star">★ 돌파구</button>' : ''}
    <button type="button" data-f="unread">미읽음</button>
    <button type="button" data-f="관심">관심</button>
    <input type="search" placeholder="제목·저자·키워드 검색…" aria-label="논문 검색">
    <span class="pfstat"></span>
  </div>`);
  grid.parentNode.insertBefore(bar, grid);
  let mode = 'all';
  const qInput = bar.querySelector('input[type=search]');
  const statEl = bar.querySelector('.pfstat');
  const apply = () => {
    const q = (qInput.value || '').trim().toLowerCase();
    let shown = 0;
    const cards = [...grid.querySelectorAll('.pcard')];
    for (const c of cards) {
      const okMode = mode === 'all'
        || (mode === 'star' && c.dataset.star === '1')
        || (mode === 'unread' && c.dataset.status !== '읽음')
        || (mode === '관심' && c.dataset.status === '관심');
      const okQ = !q || (c.dataset.search || '').includes(q);
      const vis = okMode && okQ;
      c.hidden = !vis;
      if (vis) shown++;
    }
    statEl.textContent = shown === cards.length ? `${cards.length}편` : `${shown} / ${cards.length}편`;
    if (countEl) countEl.textContent = shown === cards.length ? `${cards.length}편` : `${shown}/${cards.length}편`;
  };
  bar.addEventListener('click', e => {
    const b = e.target.closest('button[data-f]'); if (!b) return;
    mode = b.dataset.f;
    bar.querySelectorAll('button[data-f]').forEach(x => x.classList.toggle('on', x === b));
    apply();
  });
  qInput.addEventListener('input', apply);
  grid.addEventListener('csatlas:review-changed', apply);
  apply();
}
/* 카드가 JS로 그려져 브라우저 기본 앵커 점프가 못 잡는다 — 렌더 끝난 뒤 직접 스크롤 */
function scrollToHashCard() {
  if (!location.hash) return;
  const t = document.getElementById(location.hash.slice(1));
  if (t) { t.scrollIntoView({ block: 'start' }); t.style.outline = '2px solid var(--accent)';
           setTimeout(() => { t.style.outline = ''; }, 2500); }
}
function wireReviewClicks() {
  document.addEventListener('click', async e => {
    const b = e.target.closest('.rstat'); if (!b || b.disabled) return;
    const card = b.closest('.pcard');
    const rev = card.querySelector('.rev');
    const note = rev.querySelector('.rsave');
    const btns = [...rev.querySelectorAll('.rstat')];
    const prevOn = rev.querySelector('.rstat.on');           // 실패 시 되돌릴 이전 상태
    const wantOn = !b.classList.contains('on');
    btns.forEach(x => x.classList.remove('on'));
    if (wantOn) b.classList.add('on');
    btns.forEach(x => { x.disabled = true; });                // 저장 중 중복 클릭 차단
    if (note) note.textContent = '저장 중…';
    let ok = false;
    try {
      /* 라우트는 blueprint 안(/arch/api/review)이다. text·mermaid는 보내지 않는다 —
         빈 문자열을 보내면 서버가 기존 리뷰 본문을 덮어 지운다. */
      const res = await fetch('/arch/api/review', { method:'POST',
        headers:{'Content-Type':'application/json'},
        body: JSON.stringify({ id: rev.dataset.id, status: wantOn ? b.dataset.s : '' }) });
      ok = res.ok;                                            // 2xx일 때만 확정
    } catch (err) { ok = false; }
    btns.forEach(x => { x.disabled = false; });
    if (ok) {
      card.dataset.status = wantOn ? b.dataset.s : '';
      card.dispatchEvent(new CustomEvent('csatlas:review-changed', { bubbles: true }));
      if (note) { note.textContent = '저장됨'; setTimeout(() => { if (note.textContent === '저장됨') note.textContent = ''; }, 2000); }
    } else {                                                  // 이전 상태로 롤백
      btns.forEach(x => x.classList.remove('on'));
      if (prevOn) prevOn.classList.add('on');
      if (note) note.textContent = '저장 실패 — 다시 시도';
    }
  });
}
function fieldHtml(text, items, cls) {
  if (items && items.length) {
    const li = items.map(it => {
      const i = it.indexOf(' — ');
      return '<li>' + (i > 0 ? '<b>' + it.slice(0, i) + '</b> — ' + marked.parseInline(cjkBold(it.slice(i + 3))) : marked.parseInline(cjkBold(it))) + '</li>';
    }).join('');
    return '<ul class="' + (cls ? cls + ' ' : '') + 'fitems">' + li + '</ul>';
  }
  return text ? '<p' + (cls ? ' class="' + cls + '"' : '') + '>' + marked.parseInline(cjkBold(text)) + '</p>' : '';
}
const css = k => getComputedStyle(document.documentElement).getPropertyValue(k).trim();
