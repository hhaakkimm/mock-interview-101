"""Architecture / sequence diagram helpers for the system-design rushes (pure Python).

Built on the primitives of rush-bigtech/src/figs.py (imported via build_sd.py's sys.path).
    from figs import *       # primitives, array, table, ...
    from sdfigs import *     # arch(), sequence()

arch(nodes, edges, groups=None): boxes-and-arrows on a grid.
    nodes  {id: (col, row, "Label")}  or  {id: (col, row, "Label", kind)}; "\\n" in a label = new line.
           kind: box (default) | client | db | blob | cache | queue | lb | ext | worker
    edges  [(a, b)] | [(a, b, "label")] | [(a, b, "label", style)]; style: "" | "dash" | "both" | "dash both"
    groups [(col, row, ncols, nrows, "Label")]  dashed container drawn behind the nodes (glabel_above=True puts the label
           above the container; use pad>=26 so it fits).
    Optional keywords: cw (column pitch, 130), rh (row pitch, 78), bw (box width, 100), bh (box height, 42).
sequence(actors, msgs): msgs [(from_index, to_index, "label")] or [(.., .., "label", "dash")] top to bottom.
"""
from figs import svg, rect, text, line, circle, path, poly, esc  # noqa: F401


def _lines(label):
    return str(label).split("\n")


def _label(cx, cy, label, size=12, bold=False, fill="#000"):
    ls = _lines(label)
    out = []
    y0 = cy - (len(ls) - 1) * (size + 1) / 2
    for i, s in enumerate(ls):
        out.append(text(cx, y0 + i * (size + 1), s, size, bold=bold, fill=fill))
    return "".join(out)


def _shape(kind, cx, cy, w, h, label):
    x, y = cx - w / 2, cy - h / 2
    o = []
    if kind in ("db", "blob"):
        fill = "#dcdcdc" if kind == "blob" else "#fff"
        e = 6
        o.append('<rect x="%s" y="%s" width="%s" height="%s" fill="%s"/>' % (x, y + e, w, h - 2 * e, fill))
        o.append(path("M%s,%s v%s M%s,%s v%s" % (x, y + e, h - 2 * e, x + w, y + e, h - 2 * e)))
        o.append('<ellipse cx="%s" cy="%s" rx="%s" ry="%s" fill="%s" stroke="#000" stroke-width="1.3"/>'
                 % (cx, y + e, w / 2, e, fill))
        o.append(path("M%s,%s A%s,%s 0 0 0 %s,%s" % (x, y + h - e, w / 2, e, x + w, y + h - e)))
    elif kind == "queue":
        o.append(rect(x, y, w, h, "w"))
        for fx in (0.11, 0.89):  # dividers near the ends, so they never cross the label
            o.append(line(x + w * fx, y, x + w * fx, y + h, sw=1))
    elif kind == "client":
        o.append(rect(x, y, w, h, "w", rx=h / 2))
    elif kind == "ext":
        o.append(rect(x, y, w, h, "w", dash=True))
    elif kind == "lb":
        o.append(poly([(x + 10, y), (x + w - 10, y), (x + w, cy), (x + w - 10, y + h), (x + 10, y + h), (x, cy)], "g"))
    elif kind == "cache":
        o.append(rect(x, y, w, h, "g", rx=4))
    elif kind == "worker":
        o.append(rect(x + 4, y - 4, w, h, "w", stroke="#888", sw=1))
        o.append(rect(x, y, w, h, "w", rx=4))
    else:
        o.append(rect(x, y, w, h, "w", rx=3))
    o.append(_label(cx, cy, label))
    return "".join(o)


def _edge_point(cx, cy, w, h, tx, ty):
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    sx = (w / 2) / abs(dx) if dx else 1e9
    sy = (h / 2) / abs(dy) if dy else 1e9
    s = min(sx, sy)
    return cx + dx * s, cy + dy * s


def arch(nodes, edges, groups=None, cw=130, rh=78, bw=100, bh=42, pad=14, glabel_above=False):
    pos = {k: (pad + v[0] * cw + bw / 2, pad + v[1] * rh + bh / 2) for k, v in nodes.items()}
    W = max(p[0] for p in pos.values()) + bw / 2 + pad
    H = max(p[1] for p in pos.values()) + bh / 2 + pad
    out = []
    for g in groups or []:
        c, r, nc, nr, lab = g
        x, y = pad + c * cw - 8, pad + r * rh - 8
        out.append(rect(x, y, (nc - 1) * cw + bw + 16, (nr - 1) * rh + bh + 16, "none", stroke="#666", sw=1.1, rx=6, dash=True))
        out.append(text(x + 8, y - 6 if glabel_above else y + 9, lab, 11, anchor="start", italic=True, fill="#444"))
    for e in edges:
        a, b = e[0], e[1]
        lab = e[2] if len(e) > 2 else ""
        st = e[3] if len(e) > 3 else ""
        (ax, ay), (bx, by) = pos[a], pos[b]
        sx, sy = _edge_point(ax, ay, bw + 4, bh + 4, bx, by)
        ex, ey = _edge_point(bx, by, bw + 4, bh + 4, ax, ay)
        out.append(line(sx, sy, ex, ey, arrow=True, back="both" in st, dash="dash" in st))
        if lab:
            mx, my = (sx + ex) / 2, (sy + ey) / 2
            ls = _lines(lab)
            wd = max(len(s) for s in ls) * 5.8 + 8
            out.append(rect(mx - wd / 2, my - 7 * len(ls), wd, 14 * len(ls), "w", stroke="none", sw=0))
            out.append(_label(mx, my, lab, 10.5, fill="#222"))
    for k, v in nodes.items():
        kind = v[3] if len(v) > 3 else "box"
        out.append(_shape(kind, pos[k][0], pos[k][1], bw, bh, v[2]))
    return svg(round(W), round(H), *out)


def sequence(actors, msgs, cw=130, rowh=34):
    n = len(actors)
    W = n * cw
    H = 52 + len(msgs) * rowh + 16
    out = []
    for i, a in enumerate(actors):
        cx = cw / 2 + i * cw
        out.append(rect(cx - 48, 4, 96, 28, "g", rx=3))
        out.append(_label(cx, 18, a))
        out.append(line(cx, 32, cx, H - 4, dash=True, sw=1, color="#777"))
    for k, m in enumerate(msgs):
        a, b, lab = m[0], m[1], m[2]
        st = m[3] if len(m) > 3 else ""
        y = 52 + k * rowh + rowh / 2
        xa, xb = cw / 2 + a * cw, cw / 2 + b * cw
        if a == b:
            out.append(path("M%s,%s h26 v14 h-26" % (xa, y - 6), arrow=True))
            out.append(text(xa + 32, y, lab, 10.5, anchor="start"))
        else:
            out.append(line(xa, y, xb + (-6 if xb > xa else 6), y, arrow=True, dash="dash" in st))
            wd = len(lab) * 5.6 + 8  # white backing so lifelines never cross the label
            out.append(rect((xa + xb) / 2 - wd / 2, y - 15, wd, 12, "w", stroke="none", sw=0))
            out.append(text((xa + xb) / 2, y - 9, lab, 10.5))
    return svg(W, H, *out)
