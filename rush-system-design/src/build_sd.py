#!/usr/bin/env python3
"""Build bilingual (EN + RU) system-design rush PDFs, same look as rush-bigtech.

Usage:
    python3 src/build_sd.py            # validate + build everything, merge per topic, rewrite README.md
    python3 src/build_sd.py 18 19      # only these topic numbers
    python3 src/build_sd.py --check    # validate topic files only (no PDF)

Reuses the engine of ../rush-bigtech/src/build.py (CSS, in-page pagination, cover, contents page).
Each topic is src/topics/sNN_slug.py with a TOPIC dict (schema: topics/s18_bitly.py, validated below).
"""
import glob, importlib.util, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BASE = os.path.join(os.path.dirname(OUT), "rush-bigtech", "src")
sys.path[:0] = [HERE, BASE]
import build as base  # noqa: E402  (rush-bigtech engine)
import figs, sdfigs  # noqa: E402,F401

GROUPS = {"Fundamentals": ("1-fundamentals", "Основы"),
          "Patterns": ("2-patterns", "Паттерны"),
          "Classic designs": ("3-classic-designs", "Классические задачи"),
          "Key technologies": ("4-key-technologies", "Ключевые технологии"),
          "In the wild": ("5-in-the-wild", "Как это устроено в компаниях")}

RULES_GENERAL = [
    ("The interviewer and interviewee are equally responsible for scheduling the interview.",
     "Договариваться о времени интервью должны оба - и интервьюер, и кандидат."),
    ("The interviewer must read and understand the question, the reference design and the rubric before the interview.",
     "Интервьюер заранее читает задачу, эталонное решение и критерии оценки и разбирается в них."),
    ("The interview should last 45 minutes: about 5 for requirements, 10 for the high-level design, 20 for deep dives, "
     "5 for wrap-up and 5 for questions.",
     "Интервью длится 45 минут: примерно 5 на требования, 10 на общий дизайн, 20 на deep dives, 5 на итоги и 5 на "
     "вопросы."),
    ("Both the interviewer and the interviewee must be present.", "Присутствовать должны оба."),
    ("The interviewee draws the design on a whiteboard (boxes, arrows, tables). No code is required; short "
     "pseudo-code or SQL is fine.",
     "Кандидат рисует дизайн на доске (блоки, стрелки, таблицы). Код не нужен, достаточно короткого псевдокода или SQL."),
    ("The interviewee may not use any reference materials or programs.",
     "Пользоваться шпаргалками, справочниками и программами нельзя."),
    ("Do not share this document or discuss this problem with other students outside of the context of an interview.",
     "Не показывайте этот документ и не обсуждайте задачу с другими вне рамок интервью."),
]
RULES_DURING = [
    ("Make sure the interviewee understands the problem, and let them ask for any clarification they need.",
     "Убедитесь, что кандидат понял задачу, и отвечайте на его уточняющие вопросы."),
    ("Let the interviewee drive: requirements first, then entities and API, then the high-level design, then deep dives.",
     "Пусть кандидат ведёт сам: сначала требования, потом сущности и API, потом общий дизайн, потом deep dives."),
    ("Ask for rough numbers (traffic, storage, QPS) and check that the design actually follows from them.",
     "Просите прикинуть цифры (трафик, объём данных, QPS) и проверяйте, что дизайн из них действительно следует."),
    ("For every component, ask why it is there and what you would lose without it.",
     "По каждому компоненту спрашивайте, зачем он нужен и что будет, если его убрать."),
    ("Push on bottlenecks and failures: what happens at 10x load, when a node dies, when a message is delivered twice.",
     "Давите на узкие места и сбои: что при нагрузке в 10 раз больше, когда падает узел, когда сообщение пришло дважды."),
    ("Guide the interviewee toward better solutions without giving the answer. You may use the hints.",
     "Подводите к лучшим решениям, не выдавая ответ. Для этого есть подсказки."),
    ("You want to evaluate how the interviewee thinks, so ask them to explain trade-offs aloud (there should be no silences).",
     "Вам важно, как кандидат думает, поэтому просите проговаривать компромиссы вслух (молчать нельзя)."),
    ("If you see a mistake in the design, wait and give the interviewee a chance to find it themselves.",
     "Если видите ошибку в дизайне, подождите и дайте кандидату шанс найти её самому."),
    ("Ask the interviewee to walk through one request end to end on the final diagram.",
     "Попросите пройти один запрос от начала до конца по итоговой схеме."),
    ("Ask what would break first and how they would monitor it.",
     "Спросите, что сломается первым и как они будут это отслеживать."),
    ("Give feedback on their performance after the interview, using the rubric.",
     "После интервью дайте обратную связь по критериям оценки."),
    ("Be fair in your evaluation.", "Оценивайте честно."),
]

REQUIRED = ["level", "group", "topics", "title", "statement", "clarify", "solutions", "deep_dives",
            "hints", "rubric", "pitfalls", "figures"]


def validate(t, stem):
    def bad(msg):
        raise SystemExit("%s: %s" % (stem, msg))

    def is_pair(p):
        return isinstance(p, (tuple, list)) and len(p) == 2 and all(isinstance(x, str) and x.strip() for x in p)

    for k in REQUIRED:
        if k not in t:
            bad("missing field %r" % k)
    if t["level"] not in base.LEVEL:
        bad("level must be Easy/Medium/Hard")
    if t["group"] not in GROUPS:
        bad("group must be one of %s" % list(GROUPS))
    for k in ("title", "statement"):
        if not is_pair(t[k]):
            bad("%s must be an (EN, RU) pair" % k)
    for k in ("clarify", "hints", "rubric", "pitfalls", "followups"):
        for p in t.get(k, []):
            if not is_pair(p):
                bad("%s item is not an (EN, RU) pair: %r" % (k, p))
    r = t.get("requirements", {})
    for k in ("functional", "nonfunctional", "estimates"):
        for p in r.get(k, []):
            if not is_pair(p):
                bad("requirements.%s item is not a pair" % k)
    if len(t["solutions"]) < 2:
        bad("need at least 2 solutions (weak -> strong)")
    for s in t["solutions"]:
        if not (is_pair(s["name"]) and is_pair(s["text"])):
            bad("solution needs name and text pairs")
        for p in s.get("points", []):
            if not is_pair(p):
                bad("solution point is not a pair")
    if not t["deep_dives"]:
        bad("need at least one deep dive")
    for d in t["deep_dives"]:
        if not (is_pair(d["title"]) and is_pair(d["text"])):
            bad("deep dive needs title and text pairs")
        for p in d.get("points", []):
            if not is_pair(p):
                bad("deep dive point is not a pair")
    if not t["figures"]:
        bad("need at least one figure")
    for f in t["figures"]:
        if not (str(f.get("svg", "")).startswith("<svg") and is_pair(f.get("caption", ()))):
            bad("figure needs svg and an (EN, RU) caption")
    for w in [f.get("after", "question") for f in t["figures"]]:
        ok = w == "question" or (isinstance(w, int) and 1 <= w <= len(t["solutions"])) or \
            (isinstance(w, str) and re.fullmatch(r"d[1-9]", w) and int(w[1:]) <= len(t["deep_dives"]))
        if not ok:
            bad("figure 'after' must be 'question', a solution number or 'dN': %r" % (w,))


def sections(t):
    E, H = [], []

    def head(level, label, en, ru=None):
        hid = "h%d" % len(E)
        E.append((level, label, en, ru, hid))
        if level == 0:
            H.append('<h1 class="chapter" id="%s"><span class="chap">Chapter %s</span>%s%s</h1>' % (
                hid, label, base.esc(en), "<small>%s</small>" % base.esc(ru) if ru else ""))
        else:
            tag = "h2" if level == 1 else "h3"
            H.append("<%s id='%s'><span class='sec'>%s</span>%s%s</%s>" % (
                tag, hid, label, base.esc(en), " <span class='r'>/ %s</span>" % base.esc(ru) if ru else "", tag))

    figs_ = list(t["figures"])
    nfig = [0]

    def put(where):
        for f in figs_:
            if f.get("after", "question") == where:
                nfig[0] += 1
                H.append(base.fig_html(f, nfig[0]))

    head(0, "I", "Interview Rules", "Правила интервью")
    head(1, "I.1", "General Rules", "Общие правила")
    H.append(base.li_pairs(RULES_GENERAL))
    head(1, "I.2", "During the Interview", "Во время интервью")
    H.append(base.pair("During the interview, we ask you to:", "Во время интервью мы просим вас:"))
    H.append(base.li_pairs(RULES_DURING))
    H.append(base.pair("As always, stay mannerly, polite, respectful and constructive during the interview. "
                       "If the interview is carried out smoothly, you will both benefit from it!",
                       "Как всегда, будьте вежливы, уважительны и конструктивны. Если интервью проходит спокойно, "
                       "выигрывают оба."))

    head(0, "II", t["title"][0], t["title"][1])
    head(1, "II.1", "Interview Question", "Условие")
    H.append(base.pair(*t["statement"]))
    if t.get("examples"):
        H.append(base.block(t["examples"]))
    put("question")
    head(2, "II.1.1", "Questions the Interviewee Should Ask", "Вопросы, которые стоит задать")
    H.extend(base.li(base.pair(en, ru, ans=True)) for en, ru in t["clarify"])

    n = 2
    req = t.get("requirements")
    if req:
        head(1, "II.%d" % n, "Requirements and Scale", "Требования и масштаб")
        k = 1
        for key, en, ru in (("functional", "Functional Requirements", "Функциональные требования"),
                            ("nonfunctional", "Non-Functional Requirements", "Нефункциональные требования"),
                            ("estimates", "Back-of-the-Envelope Estimates", "Прикидка цифр")):
            if req.get(key):
                head(2, "II.%d.%d" % (n, k), en, ru)
                H.append(base.li_pairs(req[key]))
                k += 1
        n += 1

    if t.get("api") or t.get("data_model"):
        head(1, "II.%d" % n, "API and Data Model", "API и модель данных")
        k = 1
        for key, en, ru in (("api", "API", "API"), ("data_model", "Data Model", "Модель данных")):
            item = t.get(key)
            if item:
                head(2, "II.%d.%d" % (n, k), en, ru)
                if item.get("text"):
                    H.append(base.pair(*item["text"]))
                H.append(base.block(item["code"]))
                k += 1
        n += 1

    head(1, "II.%d" % n, "Solutions", "Решения")
    for i, s in enumerate(t["solutions"], 1):
        head(2, "II.%d.%d" % (n, i), s["name"][0], s["name"][1])
        H.append(base.pair(*s["text"]))
        if s.get("points"):
            H.append(base.li_pairs(s["points"]))
        put(i)
    n += 1

    head(1, "II.%d" % n, "Deep Dives", "Углубление")
    for i, d in enumerate(t["deep_dives"], 1):
        head(2, "II.%d.%d" % (n, i), d["title"][0], d["title"][1])
        H.append(base.pair(*d["text"]))
        if d.get("points"):
            H.append(base.li_pairs(d["points"]))
        put("d%d" % i)
    n += 1

    for key, en, ru in (("hints", "Hints", "Подсказки"),
                        ("rubric", "What to Look For", "На что смотреть"),
                        ("pitfalls", "Common Pitfalls", "Типичные ошибки"),
                        ("followups", "Follow-up Questions", "Дополнительные вопросы")):
        if t.get(key):
            head(1, "II.%d" % n, en, ru)
            H.append(base.li_pairs(t[key]))
            n += 1
    return E, "\n".join(H)


def cover(t, num):
    lv_en, lv_ru = base.LEVEL[t["level"]]
    g_en, g_ru = t["group"], GROUPS[t["group"]][1]
    return ('<div class="page cover">' + figs.logo_hkm() + '<div class="t"><h1>Interview Piscine</h1>'
            '<h2>System Design Rush%02d</h2><div class="sub">%s<br>%s</div>'
            '<div class="meta">Level / Уровень: <b>%s / %s</b><br>%s / %s<br>%s</div></div>'
            '<div class="sum"><p>Summary: This document describes a system design rush question for the Interview '
            'Piscine (English and Russian in one file).</p>'
            '<p lang="ru">Кратко: в этом документе - задача по системному дизайну для интервью-раша, на английском и '
            'русском в одном файле.</p></div></div>'
            % (num, base.esc(t["title"][0]), base.esc(t["title"][1]), lv_en, lv_ru, g_en, g_ru,
               base.esc(" · ".join(t["topics"]))))


def doc(t, num):
    entries, body = sections(t)
    return ('<!doctype html><meta charset=utf-8><title>pending</title><style>%s</style>'
            '<body data-right="System Design Rush%02d">%s%s<div id="out"></div>'
            '<div id="src">%s</div><script>%s</script>'
            % (base.css(), num, cover(t, num), base.toc_page(entries), body, base.PAGE_JS))


def to_pdf(t, num, pdf):
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "t.html")
        with open(src, "w", encoding="utf-8") as f:
            f.write(doc(t, num))
        subprocess.run([base.CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        "--virtual-time-budget=15000", "--user-data-dir=" + os.path.join(d, "prof"),
                        "--print-to-pdf=" + pdf, "file://" + src], check=True, capture_output=True, timeout=180)
    info = subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout
    title = re.search(r"Title:\s*(.*)", info).group(1).strip()
    pages = int(re.search(r"Pages:\s+(\d+)", info).group(1))
    if not title.startswith("OK") or pages != int(title.split()[1]) + 1:  # +1 = cover
        raise SystemExit("layout problem in %s: title=%r pages=%d" % (pdf, title, pages))


def load(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def out_path(t, stem):
    return os.path.join(OUT, GROUPS[t["group"]][0], stem + ".pdf")


def merge_groups(index):
    for g, (folder, _) in GROUPS.items():
        parts = [out_path(t, stem) for num, stem, t in index if t["group"] == g]
        if parts:
            dst = os.path.join(OUT, folder, "all_%s.pdf" % folder.split("-", 1)[1])
            subprocess.run(["pdfunite"] + parts + [dst], check=True)
            print("merged    %s (%d topics)" % (os.path.relpath(dst, OUT), len(parts)))


def main(argv):
    pdf_on = "--check" not in argv
    want = {a.zfill(2) for a in argv if a.isdigit()}
    index = []
    for p in sorted(glob.glob(os.path.join(HERE, "topics", "s[0-9][0-9]_*.py"))):
        stem = os.path.basename(p)[1:-3]
        num = stem[:2]
        t = load(p).TOPIC
        validate(t, stem)
        index.append((num, stem, t))
        if want and num not in want:
            continue
        print("valid     ", stem)
        if pdf_on:
            out = out_path(t, stem)
            os.makedirs(os.path.dirname(out), exist_ok=True)
            to_pdf(t, int(num), out)
            print("pdf built ", os.path.relpath(out, OUT))
    if pdf_on and not want:
        merge_groups(index)
        rows = ["| # | Topic / Тема | Level | Group | PDF |", "|---|---|---|---|---|"]
        for num, stem, t in index:
            folder = GROUPS[t["group"]][0]
            rows.append("| %s | %s / %s | %s | %s | [%s/%s.pdf](%s/%s.pdf) |" % (
                num, t["title"][0], t["title"][1], t["level"], t["group"], folder, stem, folder, stem))
        with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
            f.write("# System design rush / Раш по системному дизайну\n\n"
                    "Same layout as `../rush-bigtech`: cover, contents, interview rules, the question, requirements, "
                    "solutions from weak to strong, deep dives, hints, rubric. English and Russian in one file.\n\n"
                    "PDFs are split by topic into `1-fundamentals/`, `2-patterns/`, `3-classic-designs/`, `4-key-technologies/`, "
                    "`5-in-the-wild/`; each folder "
                    "also has `all_<topic>.pdf` with every rush of that topic. Rebuild: `python3 src/build_sd.py`.\n\n"
                    "Оформление как в `../rush-bigtech`. PDF разложены по темам, в каждой папке есть общий файл "
                    "`all_<тема>.pdf`.\n\n"
                    + "\n".join(rows) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
