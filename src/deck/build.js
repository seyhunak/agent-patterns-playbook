// Builds Agent-patterns-playbook.pptx. Run from the repo root: node src/deck/build.js
const pptxgen = require('pptxgenjs'), JSZip = require('jszip'), fs = require('fs');
const OUT = 'Agent-patterns-playbook.pptx';
const THEME = { name: 'Agent patterns playbook', dk1: '141A26', lt1: 'FFFFFF', dk2: '566072', lt2: 'F2F4F8',
  accent1: '0B5563', accent2: 'E8590C', accent3: '2F3A4F', accent4: 'A3ADBD', accent5: 'E2F0F3', accent6: 'FDEADF', hlink: '0B5563', folHlink: '566072' };
const p = new pptxgen(); p.layout = 'LAYOUT_WIDE'; p.title = 'The agent patterns playbook'; p.author = 'Seyhun Akyürek'; p.company = ''; p.theme = { headFontFace: 'Arial', bodyFontFace: 'Arial' };
const C = p.SchemeColor, INK = C.text1, MUT = C.text2, BG = C.background1, SOFT = C.background2;
const AG = C.accent1, HU = C.accent2, SL = C.accent3, GR = C.accent4, AGS = C.accent5, HUS = C.accent6, S = p.shapes;

p.defineSlideMaster({ title: 'Cover', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: 1.5, w: 6.2, h: 2.6, fontSize: 38, bold: true, color: BG, align: 'left', valign: 'bottom', margin: 0 }, text: '' } },
  { placeholder: { options: { name: 'body', type: 'body', x: .7, y: 4.4, w: 5.4, h: 1.2, fontSize: 20, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });
p.defineSlideMaster({ title: 'Content', background: { color: BG }, slideNumber: { x: 12.13, y: 6.98, w: .6, h: .3, fontSize: 11, color: MUT, align: 'right' }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .6, y: .45, w: 12.13, h: 1, fontSize: 30, bold: true, color: INK, align: 'left', valign: 'top', margin: 0 }, text: '' } },
  { text: { text: 'The agent patterns playbook', options: { x: .6, y: 6.98, w: 5, h: .3, fontSize: 11, color: MUT, margin: 0 } } }] });
p.defineSlideMaster({ title: 'Closing', background: { color: AG }, objects: [
  { placeholder: { options: { name: 'title', type: 'title', x: .7, y: .7, w: 11.9, h: 1.1, fontSize: 36, bold: true, color: BG, align: 'left', valign: 'top', margin: 0 }, text: '' } }] });

let sec = ''; const section = t => { sec = t; p.addSection({ title: t }); };
const slide = (title, notes, m = 'Content') => { const s = p.addSlide({ masterName: m, sectionTitle: sec }); s.addText(title, { placeholder: 'title' }); s.addNotes(notes); return s; };
const T = (s, t, x, y, w, h, o = {}) => s.addText(t, { isTextBox: true, x, y, w, h, fontSize: 16, color: INK, margin: 0, valign: 'top', align: 'left', ...o });
const box = (s, t, x, y, w, h, fill, line, o = {}) => s.addText(t, { shape: S.ROUNDED_RECTANGLE, rectRadius: .06, x, y, w, h, fill: { color: fill }, line: { color: line, width: 1.25 }, fontSize: 13, color: INK, align: 'center', valign: 'middle', margin: 4, ...o });
const seg = (s, x1, y1, x2, y2, arrow = true, color = MUT) => { // straight connector with the arrow at (x2, y2)
  const back = x2 < x1 || y2 < y1;
  s.addShape(S.LINE, { x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1), line: { color, width: 1.5, ...(arrow ? (back ? { beginArrowType: 'triangle' } : { endArrowType: 'triangle' }) : {}) } }); };
const gate = (s, t, cx, cy, r = .27) => { s.addShape(S.DIAMOND, { x: cx - r, y: cy - r, w: 2 * r, h: 2 * r, fill: { color: HU }, line: { color: HU, width: .5 } }); T(s, t, cx - .4, cy - .15, .8, .3, { fontSize: 12, bold: true, color: BG, align: 'center', valign: 'middle' }); };
const src = (s, t) => T(s, t, .6, 6.5, 12.1, .36, { fontSize: 11, color: MUT, valign: 'bottom' });
const table = (s, rows, x, y, w, colW, o = {}) => {
  const { rowH = .5, fs: f = 14, right = false } = o, n = { type: 'none' };
  s.addTable(rows.map((r, i) => r.map((c, j) => { const cell = typeof c === 'object' ? c : { text: c };
    return { text: cell.text, options: { bold: i === 0 || j === 0, fontSize: f, color: INK, valign: 'middle', align: right && j ? 'right' : 'left', margin: [3, 8, 3, 0].map(v => v / 72),
      border: [n, n, { type: 'solid', pt: i === 0 ? 1.5 : .75, color: i === 0 ? THEME.dk1 : 'D5DAE3' }, n], ...cell.options } }; })), { x, y, w, colW, rowH }); };
const axis = { catAxisLabelFontFace: '+mn-lt', valAxisLabelFontFace: '+mn-lt', dataLabelFontFace: '+mn-lt', legendFontFace: '+mn-lt', catAxisLabelFontSize: 14, valAxisLabelFontSize: 12, dataLabelFontSize: 13,
  catAxisLabelColor: INK, valAxisLabelColor: MUT, dataLabelColor: INK, legendColor: INK, legendFontSize: 13, catGridLine: { style: 'none' }, valGridLine: { color: 'E3E7EE', size: .75 }, valAxisLineShow: false };
const bullets = (s, items, x, y, w, h, o = {}) => T(s, items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 7 } })), x, y, w, h, o);
const head = (s, t, x, y, w = 5) => T(s, t, x, y, w, .4, { fontSize: 18, bold: true });

// ---------------------------------------------------------------- shared diagrams and charts
const A = JSON.parse(fs.readFileSync('src/content/patterns.json', 'utf8')), K = 12.13 / 674;
const KIND = { q: [SOFT, GR], p: [BG, GR], m: [BG, INK], r: [AGS, AG], d: [HUS, HU], s: [AG, AG, BG], a: [SL, SL, BG] };
const rich = t => t.split(/(<b>.*?<\/b>|<br>)/).filter(Boolean).reduce((o, v) => { if (v === '<br>') o.at(-1).options.breakLine = true; else o.push({ text: v.replace(/<\/?b>/g, ''), options: { bold: v.startsWith('<b>') } }); return o; }, []);
const route = (s, pts, x0, y0, k, color, width, arrow, both) => pts.slice(1).forEach(([x2, y2], i) => { const [x1, y1] = pts[i], back = x2 < x1 || y2 < y1, end = arrow && i === pts.length - 2, start = both && i === 0;
  s.addShape(S.LINE, { x: x0 + Math.min(x1, x2) * k, y: y0 + Math.min(y1, y2) * k, w: Math.abs(x2 - x1) * k, h: Math.abs(y2 - y1) * k, line: { color, width, ...((back ? end : start) ? { beginArrowType: 'triangle' } : {}), ...((back ? start : end) ? { endArrowType: 'triangle' } : {}) } }); });
const diagram = (s, a, y0) => {
  a.nodes.filter(n => n[4] === 'g').forEach(([x, y, w, h]) => s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .08, x: .6 + x * K, y: y0 + y * K, w: w * K, h: h * K, fill: { color: BG }, line: { color: GR, width: 1.25, dashType: 'dash' } }));
  a.edges.forEach(e => { const both = typeof e.at(-1) === 'string'; route(s, both ? e.slice(0, -1) : e, .6, y0, K, MUT, 1.5, true, both); });
  a.nodes.filter(n => n[4] !== 'g').forEach(([x, y, w, h, k, t]) => { const [f, l, c = INK] = KIND[k]; box(s, rich(t), .6 + x * K, y0 + y * K, w * K, h * K, f, l, { fontSize: 14, color: c }); });
  a.labels.forEach(([x, y, t]) => T(s, t, .6 + x * K, y0 + (y - 12) * K, t.length * .098 + .15, .28, { fontSize: 13, color: MUT, valign: 'middle' })); };
const hex = { on: THEME.accent1, off: THEME.accent4 };
const barChart = (s, c, x, y, w, h, o = {}) => { const two = c.series.length > 1;
  s.addChart(p.charts.BAR, c.series.map((n, i) => ({ name: n, labels: c.labels, values: c.values[i] })), { x, y, w, h, barDir: 'bar', barGapWidthPct: 45, ...axis, chartColors: two ? [GR, AG] : c.labels.map((_, i) => c.hi.includes(i) ? hex.on : hex.off), catAxisOrientation: 'maxMin', valAxisHidden: true, valGridLine: { style: 'none' }, valAxisMinVal: 0, valAxisMaxVal: c.max, showValue: true, dataLabelPosition: 'outEnd', dataLabelFormatCode: `0.0"${c.unit}"`, showLegend: two, legendPos: 't', altText: c.title, ...o }); };

// ---------------------------------------------------------------- cover
section('Summary');
{ const s = slide('The agent patterns playbook', 'Five steps that are each right 95 percent of the time give you a job that works 77 percent of the time. That is why the shape of a system matters as much as the model in it. This deck covers nine ways to arrange models, code and people. The nine small diagrams are the nine patterns. Orange marks a decision by a person. The companion PDF has pseudocode, evidence, failure tables, a worked example and sources.', 'Cover');
  s.addText('Nine ways to arrange AI models, code and people, and how each one fails', { placeholder: 'body' });
  A.forEach((a, i) => { const k = 1.62 / 674, x0 = 7.15 + i % 3 * 1.95, y0 = 1.55 + Math.floor(i / 3) * 1.6, dy = (.5 - a.h * k) / 2;
    a.edges.forEach(e => route(s, e, x0, y0 + dy, k, BG, 1, false));
    a.nodes.forEach(([x, y, w, h, t]) => { const c = t === 'd' ? HU : 'ra'.includes(t) ? BG : AG; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .02, x: x0 + x * k, y: y0 + dy + y * k, w: w * k, h: h * k, fill: { color: c }, line: { color: t === 'd' ? HU : BG, width: 1.25 } }); });
    T(s, a.name, x0, y0 + .6, 1.9, .3, { fontSize: 12, bold: true, color: BG }); });
  T(s, 'December 2026', .7, 6.65, 4, .3, { fontSize: 14, color: BG }); }

{ const s = slide('One question sorts all nine: who decides the next step?', 'The more a model decides, the more kinds of work it can handle, and the harder it is to predict, test and pay for. Write the steps for ten real cases on paper. If all ten lists are the same, use a fixed path. If there are three or four kinds, use a router. If every list is different, a tool loop may be right.');
  [['Fixed path', 'Code runs the same steps (1, 2, 4)', 'p'], ['One turn', 'A model picks a branch (3)', 'p'], ['Until it passes', 'A test decides when to stop (5)', 'p'], ['Every step', 'A model picks what comes next (6, 7)', 'm'], ['Other agents', 'A model decides who does what (8, 9)', 'm']].forEach(([t, d, k], i) => { const x = .6 + i * 2.47, y = 3.3 - i * .42, W = 2.25; box(s, [{ text: t, options: { bold: true, fontSize: 17, breakLine: true } }, { text: d, options: { fontSize: 14 } }], x, y, W, 1.45, KIND[k][0], KIND[k][1]);
    if (i < 4) { seg(s, x + W, y + .35, x + W + .11, y + .35, false); s.addShape(S.LINE, { x: x + W + .11, y: y + .15, w: 0, h: .2, line: { color: MUT, width: 1.5 } }); seg(s, x + W + .11, y + .15, x + 2.47, y + .15); } });
  T(s, 'Easy to test and predict', .6, 5.05, 4, .35, { fontSize: 14, bold: true, color: AG }); T(s, 'Handles the unexpected', 8.73, 5.05, 4, .35, { fontSize: 14, bold: true, color: AG, align: 'right' });
  T(s, 'Move right only when the work forces you to.', .6, 5.7, 12.1, .4, { fontSize: 18, bold: true });
  src(s, 'The numbers are the patterns in this deck.'); }

{ const s = slide('Nine patterns answer four questions', 'Ask the questions in order, and stop at the first pattern that passes your test. Most work never gets to the last column. The names differ from source to source: manager and workers is often called orchestrator and workers.');
  [['Can one call do it?', 'Always try this first', [1]], ['Do you know the path?', 'Then let code run it', [2, 3, 4]], ['Can something test it?', 'Then try again', [5]], ['Is the path unknown?', 'Then let a model pick', [6, 7, 8, 9]]].forEach(([q, d, L], i) => { const x = .6 + i * 3.11, W = 2.8;
    if (i < 3) seg(s, x + W, 2, x + 3.11, 2);
    box(s, [{ text: q, options: { bold: true, fontSize: 16, breakLine: true } }, { text: d, options: { fontSize: 14 } }], x, 1.5, W, 1, AG, AG, { color: BG });
    L.forEach((n, j) => box(s, `${n}. ${A[n - 1].name}`, x, 2.75 + j * .76, W, .6, BG, GR, { fontSize: 15 })); });
  T(s, 'In the diagrams', .6, 6.08, 1.8, .34, { fontSize: 14, bold: true, valign: 'middle' });
  [['An AI model', 'm'], ['Ordinary code', 'p'], ['A person decides', 'd'], ['Rules and evidence', 'r']].forEach(([t, k], i) => { const x = 2.7 + i * 2.35; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .04, x, y: 6.15, w: .3, h: .2, fill: { color: KIND[k][0] }, line: { color: KIND[k][1], width: 1.25 } }); T(s, t, x + .42, 6.08, 1.9, .34, { fontSize: 14, valign: 'middle' }); }); }

// ---------------------------------------------------------------- choose
section('Choose');
{ const s = slide('Start from what people say in the meeting', 'Each sentence in the left column points to a pattern. The question on the right usually leads to a simpler design than the sentence suggests.');
  table(s, [['What people say', 'Look at', 'What to ask'], ['“We need an agent for this”', '1. One call', 'What does one good request get right?'], ['“It should follow our process”', '2. Fixed chain', 'Who has written the process down?'], ['“Every request is different”', '3. Router', 'Different in how many ways?'], ['“It takes too long”', '4. Side by side', 'Which parts do not need each other?'], ['“Let it check its own work”', '5. Draft and test', 'What can tell right from wrong?'], ['“It should figure it out”', '6. Tool loop', 'What may it do, and when must it stop?'], ['“It started doing things”', '7. Plan first', 'Who sees the plan before it runs?'], ['“Let’s give it a team”', '8. Manager and workers', 'Which parts are truly separate?'], ['“Customers have to repeat it”', '9. Handover', 'What is in the note, and who owns the case?']], .6, 1.4, 12.13, [4.1, 3.1, 4.93], { rowH: .51, fs: 16 }); }

// ---------------------------------------------------------------- the nine
section('The nine patterns');
A.forEach(a => { const s = slide(a.title, a.notes);
  T(s, `${a.n} of 9  ·  ${a.where}`, .6, .16, 6, .26, { fontSize: 12, bold: true, color: AG });
  diagram(s, a, 1.35 + (3.35 - a.h * K) / 2);
  head(s, 'Use it when', .6, 4.95, 4); bullets(s, a.use, .6, 5.36, 4.05, 1.1, { fontSize: 14 });
  head(s, 'Be careful when', 4.75, 4.95, 4); bullets(s, a.avoid, 4.75, 5.36, 3.85, 1.1, { fontSize: 14 });
  T(s, a.stat, 8.75, 4.86, 4, .55, { fontSize: 28, bold: true, color: AG, valign: 'middle' }); T(s, a.statText, 8.75, 5.45, 3.98, .95, { fontSize: 14 });
  src(s, (a.short.startsWith('Calculated') ? '' : 'Source: ') + a.short); });

// ---------------------------------------------------------------- combine
section('Combine and run');
{ const s = slide('More freedom handles more work and fails in more ways', 'Cost, waiting time and surprises all tend to grow as you go down this table. So does the range of work a pattern can handle. The entries are this playbook’s judgment, not measurements.');
  table(s, [['', 'Who decides', 'Cost', 'Best for', 'How it usually fails'], ...A.map(a => [`${a.n}. ${a.name}`, a.decides, a.cost, a.best, a.weak])], .6, 1.4, 12.13, [2.6, 2.4, 2.35, 2.48, 2.3], { rowH: .51, fs: 12.5 });
  src(s, 'Typical cases, judged by this playbook. Not measurements.'); }

{ const s = slide('Add an agent only for a reason you can test', 'The useful question is what a team gives you that one agent with good tools does not. In a study of 260 setups with the same tools and the same token budget, teams did up to 81 percent better on finance questions that split well, and up to 70 percent worse on step-by-step planning.');
  table(s, [['Good reasons', 'Example', 'Pattern'], ['Separate parts, too much to read for one', 'Compare forty suppliers', 'Manager and workers (8)'], ['Rights must be separate', 'One reads outside emails, another changes records', 'Chain (2), with a form between'], ['Topics are separate, each with its own rules', 'Billing questions and technical faults', 'Router (3) or handover (9)']], .6, 1.45, 12.13, [4.5, 4.4, 3.23], { rowH: .58, fs: 15 });
  head(s, 'Weak reasons', .6, 4.2, 5); bullets(s, ['It mirrors our departments', 'A second agent will check the first', 'Each agent stays simple'], .6, 4.65, 5.6, 1.4);
  T(s, '+81% to −70%', 6.9, 4.15, 5.8, .65, { fontSize: 34, bold: true, color: AG }); T(s, 'change from one agent to a team, depending on the task, with the same tools and token budget', 6.9, 4.88, 5.6, .8, { color: MUT });
  src(s, 'Source: Towards a Science of Scaling Agent Systems, 2025. 260 setups. The reasons are this playbook’s.'); }

{ const s = slide('Five good steps can still make a poor system', 'This table assumes that errors are independent and that none is repaired. An agent that notices a mistake and recovers does better, and one that builds on it does not. A check does not make anything more accurate by itself. It moves cases from wrong and unnoticed to a person looks. A manager adds two steps, so its five workers need about 97 percent each, just to match a plain chain at 95 percent.');
  head(s, 'Chance that every step is right', .6, 1.45, 7);
  table(s, [['Each step', '3 steps', '5 steps', '10 steps', '20 steps'], ...[.9, .95, .99, .999].map(q => [`${+(q * 100).toFixed(1)}%`, ...[3, 5, 10, 20].map(n => `${Math.round(100 * q ** n)}%`)])], .6, 1.95, 7.3, [1.9, 1.35, 1.35, 1.35, 1.35], { rowH: .56, fs: 16, right: true });
  T(s, '95% → 77%', 8.4, 1.5, 4.4, .7, { fontSize: 36, bold: true, color: AG }); T(s, 'five steps, each right 95% of the time', 8.4, 2.25, 4.3, .7, { color: MUT });
  head(s, 'Votes', 8.4, 3.35, 4.3); T(s, 'They help only if the mistakes differ. If one answer is right less than half the time, voting makes it worse', 8.4, 3.8, 4.3, 1.1, { color: MUT });
  head(s, 'What a manager has to earn', .6, 5.1, 7); T(s, 'It adds two steps, splitting and joining. Its five workers need about 97% each, just to match a plain chain at 95%.', .6, 5.55, 7.3, .8, { color: MUT });
  src(s, 'Calculated by this playbook. Errors are treated as independent, and none is repaired.'); }

{ const s = slide('Checks cut unnoticed errors from 226 to 65', 'This is a real program in the repository, and it runs offline with Python. It calls no model and calculates from numbers you give it. These are invented: each step is right 95 percent of the time, and one call for everything 80 percent. The job has a known order, so the loop and the manager pay for choices that nobody needed. If the workers were right 99 percent of the time, the manager would beat the plain chain.');
  table(s, [['Per 1,000 cases', 'Right', 'Unnoticed', 'To a person', 'Cost'], ['One call', '800', '200', '0', '$37'], ['Fixed chain', '774', '226', '0', '$57'], ['Chain, three votes per step', '865', '135', '0', '$171'], ['Chain, code checks each step', '847', '65', '88', '$60'], ['Tool loop', '735', '265', '0', '$242'], ['Manager and workers', '698', '302', '0', '$121'], ['Manager and workers, checked', '792', '86', '121', '$128']], .6, 1.45, 8.3, [3.5, 1, 1.35, 1.45, 1], { rowH: .53, fs: 14.5, right: true });
  T(s, '$3 more', 9.4, 1.5, 3.4, .7, { fontSize: 38, bold: true, color: AG }); T(s, 'per 1,000 cases for the checks, plus 88 cases for a person to look at', 9.4, 2.25, 3.35, 1.05, { color: MUT });
  head(s, 'Try it', 9.4, 3.55, 3.3); T(s, 'Put in your own steps, and change one number at a time', 9.4, 4, 3.35, .8, { color: MUT });
  T(s, 'python3 src/example/\ncompare_patterns.py', 9.4, 4.95, 3.4, .55, { fontSize: 12, bold: true, fontFace: 'Courier New' });
  src(s, 'Invented numbers. The result follows from the assumptions, so measure your own steps.'); }

{ const s = slide('Climb one step at a time, and measure each one', 'Start with the simplest design. Each more complex one has to beat it on the same cases, after counting cost and review. The plan is a recommendation, not a tested method.');
  [['Week 1', '50 cases, one call', 'q'], ['Decision 1', 'Enough already?', 'd'], ['Weeks 2–3', 'Chain with checks', 'q'], ['Decision 2', 'Which step fails?', 'd'], ['Weeks 4–5', 'One pattern, one step', 'q'], ['Decision 3', 'Worth its cost?', 'd'], ['Week 6', 'Limits and logs', 'q']].forEach(([t, d, k], i) => { const x = .6 + i * 1.755, W = 1.6; if (i < 6) seg(s, x + W, 2.05, x + 1.755, 2.05); box(s, [{ text: t, options: { bold: true, fontSize: 14, breakLine: true } }, { text: d, options: { fontSize: 12 } }], x, 1.55, W, 1, KIND[k][0], KIND[k][1]); });
  table(s, [['Decision', 'The question', 'What usually follows'], ['1. Enough already?', 'Is one call good enough, with a person reading the result?', 'If yes, stop here'], ['2. Which step fails?', 'Which step causes most of the wrong results?', 'Fix that step, and leave the others'], ['3. Worth its cost?', 'Is the new design clearly better, after cost and review?', 'If not, go back']], .6, 3.15, 12.13, [2.7, 5.6, 3.83], { rowH: .6, fs: 16 });
  src(s, 'This playbook’s recommendation. Six weeks is a planning figure, not a promise.'); }

{ const s = slide('Three things to do this week', 'None of these needs a new tool or framework. The third one often shows that you need less than you planned.', 'Closing');
  [['Write the steps', 'Take ten real cases and list what a person does. Compare the ten lists'], ['Mark each step', 'Code, model or person. Give everything exact to code'], ['Try one good call', 'Run it on twenty cases, with the facts included, and count what is right']].forEach(([a, d], i) => { const x = .7 + i * 4.05; s.addShape(S.ROUNDED_RECTANGLE, { rectRadius: .06, x, y: 2.1, w: 3.75, h: 3.1, fill: { color: BG }, line: { color: BG, width: .5 } }); s.addText(String(i + 1), { shape: S.ROUNDED_RECTANGLE, rectRadius: .08, x: x + .3, y: 2.4, w: .55, h: .55, fill: { color: HU }, line: { color: HU, width: .5 }, fontSize: 16, bold: true, color: BG, align: 'center', valign: 'middle', margin: 0 }); T(s, a, x + .3, 3.2, 3.2, .4, { fontSize: 20, bold: true }); T(s, d, x + .3, 3.72, 3.15, 1.3, { fontSize: 16, color: MUT }); });
  T(s, 'Pseudocode, failure tables, checklist and all sources: Agent-patterns-playbook.pdf', .7, 6.15, 11.9, .4, { fontSize: 16, color: BG }); }

{ const s = slide('Sources', 'Most tests used models from 2023 to 2025, and newer ones do better, so trust the direction more than the size. They measure different things, so do not compare numbers across slides.');
  const X = 'https://arxiv.org/abs/', V = 'https://www.anthropic.com/engineering/', L = [['LLMs Get Lost In Multi-Turn Conversation, 2025', X + '2505.06120'], ['Agentless, 2024 (fixed steps)', X + '2407.01489'], ['RouteLLM, 2024 (routing)', X + '2406.18665'], ['LLMs Cannot Self-Correct Reasoning Yet, 2024', X + '2310.01798'], ['RAG-MCP, 2025 (choosing tools)', X + '2505.03275'], ['τ-bench, 2024 (repeat runs, PDF only)', X + '2406.12045'], ['LLMs Can’t Plan, But Can Help Planning, 2024', X + '2402.01817'], ['Scaling Agent Systems, 2025', X + '2512.08296'], ['Why Do Multi-Agent LLM Systems Fail?, 2025', X + '2503.13657'], ['Anthropic, 2025 (research system, PDF only)', V + 'multi-agent-research-system'], ['Anthropic, 2024 (names of patterns)', V + 'building-effective-agents']];
  L.forEach(([t, url], i) => T(s, [{ text: t, options: { bold: true, breakLine: true } }, { text: url.replace(/https:\/\/(www\.)?/, ''), options: { hyperlink: { url }, color: AG } }], .6 + Math.floor(i / 6) * 6.2, 1.35 + i % 6 * .73, 5.95, .55, { fontSize: 13 }));
  T(s, [{ text: 'The choice of nine, the plan and the rules are this playbook’s recommendations, not findings from these sources.', options: { breakLine: true } }, { text: 'This is an independent project, not affiliated with, sponsored by or endorsed by any organization or project named in it.', options: { bold: true } }], .6, 5.95, 12.1, .7, { fontSize: 13, color: MUT }); }

// ---------------------------------------------------------------- write
async function workbook(chartXml) {
  const pts = (x, tag) => [...((x.match(new RegExp(`<c:${tag}>[\\s\\S]*?</c:${tag}>`)) || [''])[0]).matchAll(/<c:pt idx="\d+">\s*<c:v>([^<]*)<\/c:v>/g)].map(m => m[1]);
  const series = chartXml.match(/<c:ser>[\s\S]*?<\/c:ser>/g), cats = pts(series[0], 'cat'), vals = series.map(x => pts(x, 'val'));
  const str = (ref, t) => `<c r="${ref}" t="inlineStr"><is><t>${t}</t></is></c>`, col = i => String.fromCharCode(66 + i);
  const rows = [str('A1', 'Category') + series.map((x, i) => str(col(i) + 1, pts(x, 'tx')[0])).join(''), ...cats.map((c, r) => str('A' + (r + 2), c) + vals.map((v, i) => `<c r="${col(i)}${r + 2}"><v>${v[r]}</v></c>`).join(''))];
  const H = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>', M = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main', R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships', PR = 'http://schemas.openxmlformats.org/package/2006', CT = 'application/vnd.openxmlformats-officedocument.spreadsheetml', o = { createFolders: false }, w = new JSZip();
  w.file('[Content_Types].xml', `${H}<Types xmlns="${PR}/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="${CT}.sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="${CT}.worksheet+xml"/><Override PartName="/xl/styles.xml" ContentType="${CT}.styles+xml"/></Types>`, o);
  w.file('_rels/.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/officeDocument" Target="xl/workbook.xml"/></Relationships>`, o);
  w.file('xl/workbook.xml', `${H}<workbook xmlns="${M}" xmlns:r="${R}"><sheets><sheet name="Sheet1" sheetId="1" r:id="rId1"/></sheets></workbook>`, o);
  w.file('xl/_rels/workbook.xml.rels', `${H}<Relationships xmlns="${PR}/relationships"><Relationship Id="rId1" Type="${R}/worksheet" Target="worksheets/sheet1.xml"/><Relationship Id="rId2" Type="${R}/styles" Target="styles.xml"/></Relationships>`, o);
  w.file('xl/styles.xml', `${H}<styleSheet xmlns="${M}"><fonts count="1"><font><sz val="11"/><name val="Arial"/></font></fonts><fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="1"><xf xfId="0"/></cellXfs></styleSheet>`, o);
  w.file('xl/worksheets/sheet1.xml', `${H}<worksheet xmlns="${M}"><sheetData>${rows.map((r, i) => `<row r="${i + 1}">${r}</row>`).join('')}</sheetData></worksheet>`, o);
  return w.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' });
}

(async () => {
  await p.writeFile({ fileName: OUT });
  const z = await JSZip.loadAsync(fs.readFileSync(OUT)); // pptxgenjs cannot write theme colors, so set them here
  for (const f of Object.keys(z.files).filter(f => /^ppt\/theme\/theme\d+\.xml$/.test(f))) {
    let x = await z.file(f).async('string'); const { name, ...cols } = THEME;
    x = x.replace(/<a:clrScheme[\s\S]*?<\/a:clrScheme>/, `<a:clrScheme name="${name}">` + ['dk1', 'lt1', 'dk2', 'lt2', 'accent1', 'accent2', 'accent3', 'accent4', 'accent5', 'accent6', 'hlink', 'folHlink'].map(k => `<a:${k}><a:srgbClr val="${cols[k]}"/></a:${k}>`).join('') + '</a:clrScheme>');
    z.file(f, x); }
  const dropFolders = zip => Object.keys(zip.files).filter(f => zip.files[f].dir).forEach(f => { delete zip.files[f]; });
  // pptxgenjs points bar and line charts at a third axis that it never declares
  for (const f of Object.keys(z.files).filter(f => /^ppt\/charts\/chart\d+\.xml$/.test(f))) {
    const x = await z.file(f).async('string'), known = new Set([...x.matchAll(/<c:(?:cat|val|ser|date)Ax>\s*<c:axId val="(\d+)"/g)].map(m => m[1]));
    // Keynote rejects the workbook pptxgenjs embeds and then draws no chart, so write a minimal one from the same data
    const rel = await z.file(f.replace('charts/', 'charts/_rels/') + '.rels').async('string');
    z.file('ppt/embeddings/' + rel.match(/embeddings\/([^"]+\.xlsx)/)[1], await workbook(x));
    z.file(f, x.replace(/<c:axId val="(\d+)"\/>/g, (m, id) => known.has(id) ? m : '')); }
  // pptxgenjs can give two shapes on a slide the same id
  for (const f of Object.keys(z.files).filter(f => /^ppt\/slides\/slide\d+\.xml$/.test(f))) {
    let n = 0; z.file(f, (await z.file(f).async('string')).replace(/(<p:cNvPr id=")\d+"/g, (m, a) => `${a}${++n}"`)); }
  dropFolders(z);
  fs.writeFileSync(OUT, await z.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' })); console.log('wrote', OUT);
})();
