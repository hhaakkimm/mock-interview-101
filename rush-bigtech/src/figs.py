"""Tiny SVG toolkit for the task figures (pure Python, no imports besides html).

Every function returns an SVG string. Style: black line art, grey fills, CMU fonts, like a LaTeX figure.
Use it in a task file:   from figs import *   and add to TASK:
    figures=[dict(svg=array([1, 2, 3], marks={1: "g"}), caption=("English caption", "Русская подпись"),
                  after="question")]          # after="question" or a solution number: after=2

Fills (marks): "w" white, "g" light grey, "d" dark grey, "k" black (text turns white).
Units are CSS pixels; keep figures <= ~600 wide (they are scaled down to the text width if wider).
"""
import html

FONT = "CMU, 'STIX Two Text', serif"
MONO = "CMUTT, Menlo, monospace"
FILL = {"w": "#ffffff", "g": "#dcdcdc", "d": "#8f8f8f", "k": "#000000"}
DEFS = ('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#000"/></marker>'
        '<pattern id="wt" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<line x1="0" y1="0" x2="0" y2="6" stroke="#777" stroke-width="1.2"/></pattern></defs>')


def esc(s):
    return html.escape(str(s), quote=False)


def _f(fill):
    return FILL.get(fill, fill)


# ---------- primitives ----------
def svg(w, h, *els):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" style="width:%spx;max-width:100%%;height:auto">'
            '%s%s</svg>' % (w, h, w, DEFS, "".join(els)))


def rect(x, y, w, h, fill="w", stroke="#000", sw=1.3, rx=0, dash=False):
    return ('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'
            % (x, y, w, h, rx, _f(fill), stroke, sw, ' stroke-dasharray="4 3"' if dash else ""))


def text(x, y, s, size=13, anchor="middle", bold=False, italic=False, fill="#000", mono=False):
    return ('<text x="%s" y="%s" font-size="%s" text-anchor="%s" dominant-baseline="central" fill="%s" '
            'font-family="%s"%s%s>%s</text>'
            % (x, y, size, anchor, fill, MONO if mono else FONT, ' font-weight="700"' if bold else "",
               ' font-style="italic"' if italic else "", esc(s)))


def line(x1, y1, x2, y2, arrow=False, dash=False, sw=1.3, color="#000", back=False):
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s%s%s/>'
            % (x1, y1, x2, y2, color, sw, ' stroke-dasharray="4 3"' if dash else "",
               ' marker-end="url(#ar)"' if arrow else "", ' marker-start="url(#ar)"' if back else ""))


def circle(x, y, r, fill="w", stroke="#000", sw=1.3, dash=False):
    return ('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'
            % (x, y, r, _f(fill), stroke, sw, ' stroke-dasharray="4 3"' if dash else ""))


def path(d, arrow=False, fill="none", dash=False, sw=1.3, color="#000"):
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%s"%s%s/>'
            % (d, _f(fill) if fill != "none" else "none", color, sw, ' stroke-dasharray="4 3"' if dash else "",
               ' marker-end="url(#ar)"' if arrow else ""))


def poly(points, fill="g", stroke="#000", sw=1.3):
    return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (
        " ".join("%s,%s" % p for p in points), _f(fill), stroke, sw)


def _tc(fill):
    return "#fff" if fill == "k" else "#000"


# ---------- ready-made figures ----------
def array(vals, marks=None, above=None, below=None, idx=True, cell=40, start=0):
    """Row of cells. marks {i: fill}; above {i: 'l'} pointer labels with arrows; below {i: text} extra notes."""
    marks, above, below = marks or {}, above or {}, below or {}
    n = len(vals)
    top = 34 if above else 6
    w, h = n * cell + 4, top + cell + (44 if (idx or below) else 6)
    out = []
    for i, v in enumerate(vals):
        x = 2 + i * cell
        m = marks.get(i, "w")
        out.append(rect(x, top, cell, cell, m))
        out.append(text(x + cell / 2, top + cell / 2, v, 14, fill=_tc(m)))
        if idx:
            out.append(text(x + cell / 2, top + cell + 13, i + start, 11, fill="#555"))
        if i in below:
            out.append(text(x + cell / 2, top + cell + 30, below[i], 12, italic=True))
        if i in above:
            out.append(text(x + cell / 2, 8, above[i], 13, bold=True))
            out.append(line(x + cell / 2, 17, x + cell / 2, top - 2, arrow=True))
    return svg(w, h, *out)


def bars(h, water=None, marks=None, above=None, unit=20, label=True):
    """Bar chart made of unit squares (walls). water[i] = hatched squares on top of bar i; marks {i: fill}."""
    water, marks, above = water or [0] * len(h), marks or {}, above or {}
    n, mx = len(h), max(h[i] + water[i] for i in range(len(h))) if h else 1
    top = 30 if above else 8
    W, H = n * unit + 6, top + mx * unit + (26 if label else 8)
    out = []
    for i in range(n):
        x = 3 + i * unit
        for k in range(h[i]):
            out.append(rect(x, top + (mx - 1 - k) * unit, unit, unit, marks.get(i, "d")))
        for k in range(water[i]):
            out.append('<rect x="%s" y="%s" width="%s" height="%s" fill="url(#wt)" stroke="#999" stroke-width="0.8"/>'
                       % (x, top + (mx - 1 - h[i] - k) * unit, unit, unit))
        if label:
            out.append(text(x + unit / 2, top + mx * unit + 13, h[i], 11, fill="#555"))
        if i in above:
            out.append(text(x + unit / 2, 8, above[i], 13, bold=True))
            out.append(line(x + unit / 2, 17, x + unit / 2, top - 2 + (mx - h[i] - water[i]) * unit - 2, arrow=True))
    out.append(line(0, top + mx * unit, W, top + mx * unit, sw=1.6))
    return svg(W, H, *out)


def tree(spec, marks=None, r=17, dx=40, dy=54, labels=None):
    """spec = (value, left, right) with None for a missing child. marks {value: fill}. labels {value: text under node}."""
    marks, labels = marks or {}, labels or {}
    order = []

    def walk(t, d):
        if t is None:
            return None
        l = walk(t[1], d + 1)
        me = len(order)
        order.append(None)
        rr = walk(t[2], d + 1)
        order[me] = {"v": t[0], "i": me, "d": d, "l": l, "r": rr}
        return order[me]

    root = walk(spec, 0)
    if root is None:
        return svg(40, 40)
    maxd = max(n["d"] for n in order)
    W, H = len(order) * dx + 2 * r, maxd * dy + 2 * r + 24
    P = lambda n: (r + 4 + n["i"] * dx, r + 4 + n["d"] * dy)
    out = []
    for n in order:
        for c in (n["l"], n["r"]):
            if c:
                (x1, y1), (x2, y2) = P(n), P(c)
                out.append(line(x1, y1, x2, y2))
    for n in order:
        x, y = P(n)
        m = marks.get(n["v"], "w")
        out.append(circle(x, y, r, m))
        out.append(text(x, y, n["v"], 13, fill=_tc(m)))
        if n["v"] in labels:
            out.append(text(x, y + r + 9, labels[n["v"]], 11, italic=True))
    return svg(W, H, *out)


def graph(nodes, edges, directed=False, marks=None, r=16, size=None, bold=()):
    """nodes {name: (x, y)}; edges [(a, b)] or [(a, b, label)]; bold = set of (a, b) drawn thick; marks {name: fill}."""
    marks = marks or {}
    xs = [p[0] for p in nodes.values()]
    ys = [p[1] for p in nodes.values()]
    W, H = size or (max(xs) + r + 8, max(ys) + r + 8)
    out = []
    for e in edges:
        a, b = e[0], e[1]
        (x1, y1), (x2, y2) = nodes[a], nodes[b]
        d = max(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5, 1)
        ux, uy = (x2 - x1) / d, (y2 - y1) / d
        sx, sy = x1 + ux * r, y1 + uy * r
        ex, ey = x2 - ux * (r + (3 if directed else 0)), y2 - uy * (r + (3 if directed else 0))
        isb = (a, b) in bold or (b, a) in bold
        out.append(line(sx, sy, ex, ey, arrow=directed, sw=3 if isb else 1.3))
        if len(e) > 2:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            out.append(rect(mx - 9, my - 8, 18, 16, "w", stroke="none", sw=0))
            out.append(text(mx, my, e[2], 12, italic=True))
    for name, (x, y) in nodes.items():
        m = marks.get(name, "w")
        out.append(circle(x, y, r, m))
        out.append(text(x, y, name, 13, fill=_tc(m)))
    return svg(W, H, *out)


def chain(vals, cycle_to=None, double=False, marks=None, cw=44, gap=26, head=None):
    """Linked list: boxes joined by arrows. cycle_to=i draws the tail->node i loop; else ends with null.
    double=True draws arrows both ways. head='head' draws a label above the first node."""
    marks = marks or {}
    n = len(vals)
    top = 30 if head else 8
    W = n * cw + (n - 1) * gap + 70
    H = top + 30 + (46 if cycle_to is not None else 10)
    y = top + 15
    out = []
    for i, v in enumerate(vals):
        x = 4 + i * (cw + gap)
        m = marks.get(i, "w")
        out.append(rect(x, top, cw, 30, m))
        out.append(text(x + cw / 2, y, v, 14, fill=_tc(m)))
        if i < n - 1:
            nx = x + cw + gap
            if double:
                out.append(line(x + cw, y - 5, nx, y - 5, arrow=True))
                out.append(line(nx, y + 5, x + cw, y + 5, arrow=True))
            else:
                out.append(line(x + cw, y, nx, y, arrow=True))
    if head:
        out.append(text(4 + cw / 2, 9, head, 12, italic=True))
        out.append(line(4 + cw / 2, 17, 4 + cw / 2, top - 1, arrow=True))
    if cycle_to is None:
        xl = 4 + (n - 1) * (cw + gap) + cw
        out.append(line(xl, y, xl + gap, y, arrow=True))
        out.append(text(xl + gap + 18, y, "null", 12, mono=True))
    else:
        xa, xb = 4 + (n - 1) * (cw + gap) + cw / 2, 4 + cycle_to * (cw + gap) + cw / 2
        yb = top + 30
        out.append(path("M%s,%s C%s,%s %s,%s %s,%s" % (xa, yb, xa, yb + 44, xb, yb + 44, xb, yb + 2), arrow=True))
    return svg(W, H, *out)


def grid(rows, cell=30, marks=None):
    """Grid of cells from a list of lists (or strings). marks {(r, c): fill}."""
    marks = marks or {}
    R, C = len(rows), len(rows[0])
    out = []
    for r_ in range(R):
        for c in range(C):
            m = marks.get((r_, c), "w")
            out.append(rect(2 + c * cell, 2 + r_ * cell, cell, cell, m))
            out.append(text(2 + c * cell + cell / 2, 2 + r_ * cell + cell / 2, rows[r_][c], 13, fill=_tc(m)))
    return svg(C * cell + 4, R * cell + 4, *out)


def table(rows, marks=None, cw=40, ch=28, header=True):
    """DP-style table; first row and first column are headers (grey, bold) when header=True. marks {(r, c): fill}."""
    marks = marks or {}
    R, C = len(rows), len(rows[0])
    out = []
    for r_ in range(R):
        for c in range(C):
            isH = header and (r_ == 0 or c == 0)
            m = marks.get((r_, c), "g" if isH else "w")
            out.append(rect(2 + c * cw, 2 + r_ * ch, cw, ch, m))
            out.append(text(2 + c * cw + cw / 2, 2 + r_ * ch + ch / 2, rows[r_][c], 13, bold=isH, fill=_tc(m)))
    return svg(C * cw + 4, R * ch + 4, *out)


def intervals(items, lo, hi, unit=34, rowh=26):
    """Number line with one bar per interval. items [(a, b, label, fill)] (label/fill optional), one row each."""
    W = (hi - lo) * unit + 40
    n = len(items)
    H = n * rowh + 40
    out = []
    for i, it in enumerate(items):
        a, b = it[0], it[1]
        lab = it[2] if len(it) > 2 else "[%s,%s]" % (a, b)
        fl = it[3] if len(it) > 3 else "g"
        y = 6 + i * rowh
        out.append(rect(20 + (a - lo) * unit, y, (b - a) * unit, rowh - 6, fl, rx=3))
        out.append(text(20 + (a + b - 2 * lo) * unit / 2, y + (rowh - 6) / 2, lab, 12, fill=_tc(fl)))
    ya = n * rowh + 8
    out.append(line(10, ya, W - 8, ya, arrow=True))
    for v in range(lo, hi + 1):
        x = 20 + (v - lo) * unit
        out.append(line(x, ya - 3, x, ya + 3))
        out.append(text(x, ya + 15, v, 11, fill="#555"))
    return svg(W, H, *out)


def logo_hkm():
    """Cover logo: black square, thin inner frame, geometric stroke-drawn letters h k m."""
    st = 'fill="none" stroke="#fff" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"'
    letters = (
        # h
        'M30,55 V125 M30,101 A16,16 0 0 1 62,101 V125 '
        # k
        'M86,55 V125 M122,85 L86,107 M99,100 L124,125 '
        # m
        'M140,85 V125 M140,101 A14,14 0 0 1 168,101 V125 M168,101 A14,14 0 0 1 196,101 V125')
    return ('<svg class="logo" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200">'
            '<rect width="200" height="200" fill="#000"/>'
            '<rect x="9" y="9" width="182" height="182" fill="none" stroke="#fff" stroke-width="1.2" opacity=".55"/>'
            '<g transform="translate(100,100) scale(0.82) translate(-113,-90)"><path d="%s" %s/></g>'
            '<rect x="76" y="160" width="48" height="2.5" fill="#fff" opacity=".55"/></svg>' % (letters, st))
