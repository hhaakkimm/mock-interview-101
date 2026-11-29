#!/usr/bin/env python3
"""Build bilingual (EN + RU) interview PDFs in the style of the 42 `rush/` subjects.

Usage:
    python3 src/build.py            # test + build every task, rewrite README.md
    python3 src/build.py 07 08      # only these task numbers
    python3 src/build.py --no-pdf   # run tests only

Each task module defines TASK (dict, see tasks/t01_is_power_of_two.py) and test().
The code shown in the PDF is the *real* source of the tested objects (inspect.getsource),
so what you read is what was run. Solutions may not import anything.

Layout: cover + Contents + Chapter I (rules) + Chapter II (the task), like rush/*.pdf.
One HTML document rendered by headless Chrome; a small script in the page does the pagination
(A4 pages with frame, background, header, page numbers, TOC page numbers, code split across pages).
Chrome stores the script's verdict in the PDF title ("OK <pages>" or "OVERFLOW ..."), which we check.
"""
import base64, glob, html, importlib.util, inspect, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figs  # noqa: E402  (src/figs.py, SVG helpers; task files import it too)
OUT = os.path.dirname(HERE)
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

LEVEL = {"Easy": ("Easy", "Легко"), "Medium": ("Medium", "Средне"), "Hard": ("Hard", "Сложно")}

_b64cache = {}


def b64(rel):
    if rel not in _b64cache:
        with open(os.path.join(HERE, rel), "rb") as f:
            _b64cache[rel] = base64.b64encode(f.read()).decode()
    return _b64cache[rel]


def fontface(family, rel, weight, style):
    return ("@font-face{font-family:'%s';font-weight:%s;font-style:%s;src:url(data:font/woff2;base64,%s) format('woff2');}"
            % (family, weight, style, b64(rel)))


PAGE_JS = r"""
(async () => {
  try { await document.fonts.ready; } catch (e) {}
  const src = document.getElementById('src'), out = document.getElementById('out');
  const HEAD = 'Interview Piscine', RIGHT = document.body.dataset.right;
  let no = 1, cur = null, bad = [];
  function newPage(first) {
    no++;
    const p = document.createElement('div'); p.className = 'page';
    p.innerHTML = (first ? '' : '<div class="hd"><span>' + HEAD + '</span><span>' + RIGHT + '</span></div>') +
                  '<div class="bd"></div><div class="ft">' + no + '</div>';
    p.no = no; p.bd = p.querySelector('.bd'); out.appendChild(p); return p;
  }
  const over = p => p.bd.scrollHeight > p.bd.clientHeight + 1;
  function mkpre(proto, lines) { const e = proto.cloneNode(false); e.textContent = lines.join('\n'); return e; }
  // largest k such that the first k lines of `proto` fit on the current page (after what is already there)
  function fitLines(proto, lines) {
    let lo = 1, hi = lines.length, best = 0;
    while (lo <= hi) {
      const mid = (lo + hi) >> 1, t = mkpre(proto, lines.slice(0, mid));
      cur.bd.appendChild(t); const ok = !over(cur); cur.bd.removeChild(t);
      if (ok) { best = mid; lo = mid + 1; } else hi = mid - 1;
    }
    return best;
  }
  // pour a code block over as many pages as needed (like the originals, code may continue on the next page)
  function pour(proto, lines, minFirst) {
    let first = true;
    while (lines.length) {
      let k = fitLines(proto, lines);
      if (first && minFirst && k < minFirst) { cur = newPage(false); k = fitLines(proto, lines); }
      if (k < lines.length && lines.length - k < 3) k = Math.max(1, lines.length - 3);   // no 1-2 line widows
      if (!k) k = 1;
      cur.bd.appendChild(mkpre(proto, lines.slice(0, k))); lines = lines.slice(k);
      if (lines.length) cur = newPage(false);
      first = false;
    }
  }
  const MM = 96 / 25.4;
  function free(p) {
    const l = p.bd.lastElementChild;
    return p.bd.clientHeight - (l ? l.getBoundingClientRect().bottom - p.bd.getBoundingClientRect().top : 0);
  }
  function place(unit) {
    const last = unit[unit.length - 1], isPre = last.tagName === 'PRE';
    unit.forEach(b => cur.bd.appendChild(b));
    if (!over(cur)) return;
    unit.forEach(b => cur.bd.removeChild(b));
    if (isPre) {                                   // keep the lead-in on this page, let the code run over
      const lead = unit.slice(0, -1);
      lead.forEach(b => cur.bd.appendChild(b));
      if (!over(cur)) { pour(last, last.textContent.split('\n'), 6); return; }
      lead.forEach(b => cur.bd.removeChild(b));
    }
    if (!isPre && unit.length > 1 && last.classList.contains('ru') && free(cur) >= 30 * MM) {
      place(unit.slice(0, -1)); place([last]); return;   // keep the English part here, Russian follows
    }
    if (cur.bd.children.length) cur = newPage(false);
    unit.forEach(b => cur.bd.appendChild(b));
    if (!over(cur)) return;
    if (!isPre) { bad.push(last.textContent.slice(0, 30)); return; }
    cur.bd.removeChild(last);
    pour(last, last.textContent.split('\n'), 0);
  }
  // units: a heading is glued to what follows it; keep-with-next for complexity line + code
  const kids = [...src.children], units = []; let u = [];
  for (const k of kids) {
    u.push(k);
    const glue = /^H[123]$/.test(k.tagName) || k.classList.contains('cx') || k.classList.contains('en');
    if (!glue) { units.push(u); u = []; }
  }
  if (u.length) units.push(u);
  for (const un of units) {
    if (un[0].classList.contains('chapter')) { cur = newPage(true); }
    place(un);
  }
  // fill the table of contents
  document.querySelectorAll('[data-ref]').forEach(e => {
    const t = document.getElementById(e.dataset.ref); e.textContent = t.closest('.page').no;
  });
  src.remove();
  document.title = bad.length ? 'OVERFLOW ' + bad.join('|') : 'OK ' + no;
})();
"""


def css():
    fonts = "".join([
        fontface("CMU", "fonts/cmu-serif-500-roman.woff2", 400, "normal"),
        fontface("CMU", "fonts/cmu-serif-500-italic.woff2", 400, "italic"),
        fontface("CMU", "fonts/cmu-serif-700-roman.woff2", 700, "normal"),
        fontface("CMUTT", "fonts/cmu-typewriter-text-500-roman.woff2", 400, "normal"),
        fontface("CMUTT", "fonts/cmu-typewriter-text-500-italic.woff2", 400, "italic"),
    ])
    c = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html { font: 11.5pt/1.38 CMU, "STIX Two Text", Georgia, serif; color: #000; }
body { margin: 0; }
.page { position: relative; width: 210mm; height: 296.6mm; overflow: hidden; break-after: page;
  background: url(data:image/png;base64,@BG@) 0 0 / 100% 100% no-repeat; }
.page::after { content: ""; position: absolute; inset: 6mm; border: 0.6pt solid #000; pointer-events: none; }
.hd { position: absolute; top: 15mm; left: 25mm; right: 25mm; display: flex; justify-content: space-between; font-size: 10.5pt; }
.ft { position: absolute; bottom: 14mm; left: 0; right: 0; text-align: center; font-size: 10.5pt; }
.bd { position: absolute; top: 27mm; left: 25mm; right: 25mm; height: 242mm; display: flow-root; overflow: hidden; }
#src { position: absolute; left: 25mm; width: 160mm; top: 0; visibility: hidden; }
h1 { font-size: 24pt; line-height: 1.25; margin: 14mm 0 9mm; font-weight: 700; }
h1 small { display: block; font-size: 17pt; font-weight: 400; color: #444; margin-top: 2mm; }
h1 .chap { display: block; }
h2 { font-size: 17pt; margin: 8mm 0 3.5mm; font-weight: 700; }
h3 { font-size: 13.5pt; margin: 6mm 0 3mm; font-weight: 700; }
h2 .sec, h3 .sec { display: inline-block; min-width: 15mm; }
h3 .sec { min-width: 19mm; }
h2 .r, h3 .r { font-weight: 400; color: #555; }
h1:first-child, h2:first-child, h3:first-child, .bd > :first-child { margin-top: 0; }
p { margin: 0 0 2.5mm; text-align: justify; hyphens: auto; }
.li { position: relative; padding-left: 9mm; margin: 0 0 3mm; text-align: justify; }
.li::before { content: "\\2022"; position: absolute; left: 3mm; }
.en p, .ru p, .li p { margin: 0 0 1.2mm; }
.en { margin: 0 0 1mm; text-align: justify; }
.ru { border-left: 1.4pt solid #8a8a8a; padding-left: 3.2mm; margin: 1.2mm 0 2mm; color: #1d1d1d; text-align: justify; }
.ans { font-style: italic; }
code { font: 9.6pt CMUTT, Menlo, monospace; }
pre { font: 8.4pt/1.32 CMUTT, Menlo, monospace; background: #000; color: #fff; padding: 3.2mm 4mm; margin: 3mm 0 4mm;
      white-space: pre-wrap; word-break: break-word; text-align: left; }
.cx { margin: 0 0 3mm; }
.cx span { font-family: CMUTT, Menlo, monospace; font-size: 10pt; }
.cx .r { font: inherit; color: #555; }
/* contents */
.toc-title { font-size: 24pt; font-weight: 700; margin: 0 0 9mm; }
.te { display: flex; align-items: baseline; font-size: 10.5pt; line-height: 1.55; }
.te .lab, .te .pg { flex: 0 0 auto; }
.te .dots { flex: 1 1 0; min-width: 4mm; overflow: hidden; white-space: nowrap; height: 1.55em; margin: 0 2mm; letter-spacing: 1.1mm; color: #333; }
.te .dots::after { content: ". . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . "; }
.te.l0 { font-weight: 700; margin-top: 3mm; font-size: 11pt; }
.te.l0 .dots { visibility: hidden; }
.te.l1 { padding-left: 4mm; } .te.l2 { padding-left: 4mm; }
.te.l0 .lab { width: 12mm; } .te.l1 .lab { width: 14mm; } .te.l2 .lab { width: 19mm; }
.te .r { font-weight: 400; color: #555; }
.fig { margin: 3mm 0 4mm; text-align: center; }
.fig svg { display: inline-block; }
.fig .cap { font-size: 10pt; margin-top: 1.2mm; text-align: center; }
.fig .ru { border-left: none; padding-left: 0; margin: 0; color: #333; }
/* cover */
.cover .logo { position: absolute; top: 28mm; left: 50%; width: 52mm; height: 52mm; margin-left: -26mm; }
.cover .t { position: absolute; top: 118mm; left: 0; right: 0; text-align: center; }
.cover .t h1 { font-size: 24pt; font-weight: 400; margin: 0 0 6mm; }
.cover .t h2 { font-size: 19pt; font-weight: 400; margin: 0 0 4mm; }
.cover .sub { font-size: 14pt; color: #444; margin: 0 0 12mm; }
.cover .meta { margin: 0 0 14mm; font-size: 12pt; }
.cover .sum { position: absolute; top: 205mm; left: 25mm; right: 25mm; font-style: italic; }
.cover .sum p { margin: 0 0 2mm; text-align: left; }
"""
    return fonts + c.replace("@BG@", b64("assets/bg.png")).replace("@LOGO@", b64("assets/logo.png")) \
                    .replace("@MASK@", b64("assets/logo-mask.png"))


def esc(s):
    return html.escape(s, quote=False)


def inline(s):
    return re.sub(r"`([^`]+)`", lambda m: "<code>" + m.group(1) + "</code>", esc(s))


def fmt(s):
    """Blank-line separated paragraphs; a block whose lines all start with '- ' becomes a list."""
    out = []
    for block in re.split(r"\n\s*\n", s.strip()):
        lines = [l.strip() for l in block.strip().splitlines()]
        if all(l.startswith("- ") for l in lines):
            out.append("<ul>" + "".join("<li>%s</li>" % inline(l[2:]) for l in lines) + "</ul>")
        else:
            out.append("<p>%s</p>" % inline(" ".join(lines)))
    return "".join(out)


def pair(en, ru, ans=False):
    """English block, then the Russian block (grey bar on the left)."""
    def one(s):
        if ans:
            m = re.match(r"(.*?\?)\s+(.*)", s.strip(), re.S)
            if m:
                return "<p>%s</p><p class=ans>%s</p>" % (inline(m.group(1)), inline(m.group(2)))
        return fmt(s)
    return '<div class="en" lang="en">%s</div><div class="ru" lang="ru">%s</div>' % (one(en), one(ru))


def block(text):
    return "<pre>%s</pre>" % esc(text.strip("\n"))


def code_of(objs):
    parts = []
    for o in objs:
        src = inspect.getsource(o).rstrip()
        if re.search(r"^\s*(import|from)\s", src, re.M):
            raise SystemExit("solution code may not import anything: %s" % getattr(o, "__name__", o))
        parts.append(src)
    return block("\n\n".join(parts))


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # inspect.getsource needs this for classes
    spec.loader.exec_module(mod)
    return mod


RULES_GENERAL = [
    ("The interviewer and interviewee are equally responsible for scheduling the interview.",
     "Договариваться о времени интервью должны оба - и интервьюер, и кандидат."),
    ("The interviewer must read and understand the question and its solutions before the interview begins.",
     "Интервьюер заранее читает задачу и решения и разбирается в них до начала интервью."),
    ("The interview should last 45 minutes.", "Интервью длится 45 минут."),
    ("Both the interviewer and the interviewee must be present.", "Присутствовать должны оба."),
    ("The interviewee should write their code on a whiteboard in the language of their choice.",
     "Кандидат пишет код на доске на любом удобном ему языке (решения в этом файле - на Python)."),
    ("The interviewee may not use any reference materials or programs to help them write their solution.",
     "Пользоваться шпаргалками, справочниками и программами нельзя."),
    ("Do not share this document or discuss this problem with other students outside of the context of an interview.",
     "Не показывайте этот документ и не обсуждайте задачу с другими вне рамок интервью."),
]
RULES_DURING = [
    ("Make sure the interviewee understands the question.", "Убедитесь, что кандидат понял задачу."),
    ("Give them any clarification on the subject that they might need.",
     "Дайте все уточнения по условию, которые ему понадобятся."),
    ("Let them come up with a solution before you guide them to the best solution given the time and space constraints.",
     "Дайте ему самому придумать решение, и только потом подводите к лучшему по времени и памяти."),
    ("Ask the interviewee what the complexity of their algorithm is. Can it be improved, and how?",
     "Спросите про сложность его алгоритма. Можно ли лучше? Как?"),
    ("Guide them to the best solution without giving the answer. You may refer to the hints for that.",
     "Подводите к лучшему решению, не выдавая ответ. Для этого есть подсказки."),
    ("You want to evaluate how the interviewee thinks, so ask them to explain everything that they think or write (there should be no silences).",
     "Вам важно, как кандидат думает, поэтому просите проговаривать всё, что он думает и пишет (молчать нельзя)."),
    ("If you see a mistake in the code, wait until the end and give the interviewee a chance to correct it by themselves.",
     "Если видите ошибку в коде, дождитесь конца и дайте кандидату шанс исправить её самому."),
    ("Ask the interviewee to show how the algorithm works on an example.",
     "Попросите разобрать работу алгоритма на примере."),
    ("Ask the interviewee to explain how edgecases are handled.",
     "Попросите объяснить, как обрабатываются крайние случаи."),
    ("Point out to the interviewee any mistakes they may have made.", "Укажите на ошибки, если они были."),
    ("Give feedback on their performance after the interview.", "После интервью дайте обратную связь."),
    ("Be fair in your evaluation.", "Оценивайте честно."),
]


def fig_html(f, n):
    en, ru = f["caption"]
    return ('<div class="fig">%s<div class="cap en" lang="en"><b>Figure %d.</b> %s</div>'
            '<div class="cap ru" lang="ru"><b>Рисунок %d.</b> %s</div></div>' % (f["svg"], n, inline(en), n, inline(ru)))


def li(inner):
    return '<div class="li">%s</div>' % inner


def li_pairs(items):
    return "".join(li(pair(en, ru)) for en, ru in items)


def sections(t):
    """Flat list of blocks (direct children of #src) + TOC entries (level, label, en, ru, id)."""
    E, H = [], []

    def head(level, label, en, ru=None):
        hid = "h%d" % len(E)
        E.append((level, label, en, ru, hid))
        if level == 0:
            H.append('<h1 class="chapter" id="%s"><span class="chap">Chapter %s</span>%s%s</h1>' % (
                hid, label, esc(en), "<small>%s</small>" % esc(ru) if ru else ""))
        else:
            tag = "h2" if level == 1 else "h3"
            H.append("<%s id='%s'><span class='sec'>%s</span>%s%s</%s>" % (
                tag, hid, label, esc(en), " <span class='r'>/ %s</span>" % esc(ru) if ru else "", tag))

    head(0, "I", "Interview Rules", "Правила интервью")
    head(1, "I.1", "General Rules", "Общие правила")
    H.append(li_pairs(RULES_GENERAL))
    head(1, "I.2", "During the Interview", "Во время интервью")
    H.append(pair("During the interview, we ask you to:", "Во время интервью мы просим вас:"))
    H.append(li_pairs(RULES_DURING))
    H.append(pair("As always, stay mannerly, polite, respectful and constructive during the interview. "
                  "If the interview is carried out smoothly, you will both benefit from it!",
                  "Как всегда, будьте вежливы, уважительны и конструктивны. Если интервью проходит спокойно, "
                  "выигрывают оба."))

    head(0, "II", t["title"][0], t["title"][1])
    head(1, "II.1", "Interview Question", "Условие")
    H.append(pair(*t["statement"]))
    if t.get("examples"):
        H.append(block(t["examples"]))
    figs_ = list(t.get("figures", []))
    nfig = [0]

    def put(where):
        for f in figs_:
            if f.get("after", "question") == where:
                nfig[0] += 1
                H.append(fig_html(f, nfig[0]))

    put("question")
    if t.get("clarify"):
        head(2, "II.1.1", "Questions the Interviewee Should Ask", "Вопросы, которые стоит задать")
        H.extend(li(pair(en, ru, ans=True)) for en, ru in t["clarify"])

    head(1, "II.2", "Solutions", "Решения")
    if t.get("setup"):
        H.append(pair("The helper definitions below are used by the solutions.",
                      "Эти вспомогательные определения используются в решениях ниже."))
        H.append(code_of(t["setup"]))
    for i, s in enumerate(t["solutions"], 1):
        head(2, "II.2.%d" % i, s["name"][0], s["name"][1])
        H.append(pair(*s["text"]))
        put(i)
        H.append('<p class="cx"><b>Time complexity:</b> <span>%s</span><br><b>Space complexity:</b> <span>%s</span>'
                 ' <span class="r">&nbsp;/ время, память</span></p>' % (esc(s["time"]), esc(s["space"])))
        H.append(code_of(s["code"]))

    n = 3
    if t.get("hints"):
        head(1, "II.%d" % n, "Hints", "Подсказки")
        H.append(li_pairs(t["hints"]))
        n += 1
    if t.get("edge"):
        head(1, "II.%d" % n, "Edge Cases", "Крайние случаи")
        H.append(li_pairs(t["edge"]))
    return E, "\n".join(H)


def toc_page(entries):
    out = ['<div class="page"><div class="bd"><div class="toc-title">Contents <span style="font-weight:400;color:#555">'
           '/ Содержание</span></div>']
    for level, label, en, ru, hid in entries:
        title = esc(en) + (" <span class='r'>/ %s</span>" % esc(ru) if ru else "")
        out.append('<div class="te l%d"><span class="lab">%s</span><span class="tt">%s</span>'
                   '<span class="dots"></span><span class="pg" data-ref="%s"></span></div>' % (level, label, title, hid))
    out.append('</div><div class="ft">1</div></div>')
    return "\n".join(out)


def logo_svg():
    return figs.logo_hkm()


def cover_page(t, num):
    lv_en, lv_ru = LEVEL[t["level"]]
    return ('<div class="page cover">' + logo_svg() + '<div class="t"><h1>Interview Piscine</h1>'
            '<h2>Rush%02d Interview Question</h2><div class="sub">%s<br>%s</div>'
            '<div class="meta">Level / Уровень: <b>%s / %s</b><br>%s</div></div>'
            '<div class="sum"><p>Summary: This document describes a rush question for the Interview Piscine '
            '(English and Russian in one file).</p>'
            '<p lang="ru">Кратко: в этом документе - задача для интервью-раша, на английском и русском в одном файле.</p>'
            '</div></div>' % (num, esc(t["title"][0]), esc(t["title"][1]), lv_en, lv_ru, esc(" · ".join(t["topics"]))))


def doc(t, num):
    entries, body = sections(t)
    return ('<!doctype html><meta charset=utf-8><title>pending</title><style>%s</style>'
            '<body data-right="Rush%02d Interview Question">%s%s<div id="out"></div>'
            '<div id="src">%s</div><script>%s</script>'
            % (css(), num, cover_page(t, num), toc_page(entries), body, PAGE_JS))


def to_pdf(t, num, pdf):
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "t.html")
        with open(src, "w", encoding="utf-8") as f:
            f.write(doc(t, num))
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=15000", "--user-data-dir=" + os.path.join(d, "prof"),
                        "--print-to-pdf=" + pdf, "file://" + src], check=True, capture_output=True, timeout=180)
    info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    title = re.search(r"Title:\s*(.*)", info).group(1).strip()
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    if not title.startswith("OK") or pages != int(title.split()[1]) + 1:  # +1 = cover
        raise SystemExit("layout problem in %s: title=%r pages=%d" % (pdf, title, pages))


def out_path(t, stem):
    return os.path.join(OUT, t["level"].lower(), stem + ".pdf")


def merge_by_level(index):
    """<level>/all_<level>.pdf = every task PDF of that level, in task order."""
    for lv in LEVEL:
        parts = [out_path(t, stem) for num, stem, t in index if t["level"] == lv]
        dst = os.path.join(OUT, lv.lower(), "all_%s.pdf" % lv.lower())
        subprocess.run(["pdfunite"] + parts + [dst], check=True)
        print("merged    %s/all_%s.pdf (%d tasks)" % (lv.lower(), lv.lower(), len(parts)))


def main(argv):
    pdf_on = "--no-pdf" not in argv
    want = {a.zfill(2) for a in argv if a.isdigit()}
    files = sorted(glob.glob(os.path.join(HERE, "tasks", "t[0-9][0-9]_*.py")))
    index = []
    for p in files:
        stem = os.path.basename(p)[1:-3]
        num = stem[:2]
        mod = load(p)
        t = mod.TASK
        index.append((num, stem, t))
        if want and num not in want:
            continue
        mod.test()
        print("tests ok  ", stem)
        if pdf_on:
            out = out_path(t, stem)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            to_pdf(t, int(num), out)
            print("pdf built ", os.path.relpath(out, OUT))
    if pdf_on and not want:
        merge_by_level(index)
        rows = ["| # | Task / Задача | Level | Topics | PDF |", "|---|---|---|---|---|"]
        for num, stem, t in index:
            lv = t["level"].lower()
            rows.append("| %s | %s / %s | %s | %s | [%s/%s.pdf](%s/%s.pdf) |" % (
                num, t["title"][0], t["title"][1], t["level"], ", ".join(t["topics"]), lv, stem, lv, stem))
        with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
            f.write("# Big Tech interview rush / Раш для собеседований в Big Tech\n\n"
                    "Same layout as `rush/*.pdf` (cover, contents, rules, question, solutions, hints). "
                    "English and Russian in one file, solutions in Python without imports. "
                    "Rebuild: `python3 src/build.py`.\n\n"
                    "PDFs are split by difficulty into `easy/`, `medium/`, `hard/`; each folder also has `all_<level>.pdf` with "
                    "every task of that level in one file / PDF разложены по сложности, в каждой папке есть общий "
                    "файл `all_<level>.pdf` со всеми задачами уровня.\n\n"
                    "Оформление как в `rush/*.pdf`. Английский и русский в одном файле, решения на Python без библиотек.\n\n"
                    + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
