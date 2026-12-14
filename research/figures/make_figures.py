"""Draw the diagrams and plots of the research pages as static SVG.

Run: python research/figures/make_figures.py   (standard library only)
The plots read research/records/ and docs/proposals/THEORY_OUTPUTS/; nothing is typed in by hand.
"""
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
REC = HERE.parent / "records"
TEAL, RUST, INK, MUTE, LINE = "#0b6b63", "#b8481f", "#22304a", "#667085", "#d5dae2"
FONT = "font-family='Georgia, Cambria, serif'"


def text(x, y, s, size=14, fill=INK, anchor="middle", extra=""):
    return f"<text x='{x:.1f}' y='{y:.1f}' font-size='{size}' fill='{fill}' text-anchor='{anchor}' {extra}>{s}</text>"


def line(x1, y1, x2, y2, stroke=INK, w=1.5, extra=""):
    return (f"<line x1='{x1:.1f}' y1='{y1:.1f}' x2='{x2:.1f}' y2='{y2:.1f}' "
            f"stroke='{stroke}' stroke-width='{w}' {extra}/>")


def dot(x, y, r=4, fill=TEAL):
    return f"<circle cx='{x:.1f}' cy='{y:.1f}' r='{r}' fill='{fill}' stroke='#fff' stroke-width='1.5'/>"


def arrow(x1, y1, x2, y2, stroke=INK, w=1.8, extra=""):
    mark = {INK: "ink", TEAL: "teal", RUST: "rust"}[stroke]
    return line(x1, y1, x2, y2, stroke, w, f"marker-end='url(#{mark})' {extra}")


def save(name, w, h, title, body):
    marks = "".join(
        f"<marker id='{i}' viewBox='0 0 10 10' refX='8.5' refY='5' markerWidth='7' markerHeight='7' "
        f"orient='auto-start-reverse'><path d='M0 0L10 5L0 10z' fill='{c}'/></marker>"
        for i, c in (("ink", INK), ("teal", TEAL), ("rust", RUST)))
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {w} {h}' width='{w}' height='{h}' "
           f"role='img' {FONT}><title>{title}</title><defs>{marks}</defs>"
           f"<rect width='{w}' height='{h}' rx='10' fill='#fff'/>{''.join(body)}</svg>\n")
    (HERE / name).write_bytes(svg.encode("utf-8"))


def programme():
    def box(x, y, w, h, head, sub, stroke=INK):
        return (f"<rect x='{x}' y='{y}' width='{w}' height='{h}' rx='8' fill='#fff' stroke='{stroke}' stroke-width='1.6'/>"
                + text(x + w / 2, y + 29, head, 17, stroke)
                + "".join(text(x + w / 2, y + 51 + 18 * i, s, 13, MUTE) for i, s in enumerate(sub)))

    def badge(x, y, n, label, anchor="middle", dy=30):
        dx = {"middle": 0, "start": 20, "end": -20}[anchor]
        return (f"<circle cx='{x}' cy='{y}' r='13' fill='{INK}'/>" + text(x, y + 5, n, 14, "#fff")
                + text(x + dx, y + (dy if anchor == "middle" else 5), label, 13, INK, anchor))

    b = [box(24, 150, 170, 84, "World", ["a walk on a surface", "of known topology"]),
         box(290, 150, 170, 84, "History", ["32 noisy symbols;", "position never shown"]),
         box(566, 34, 170, 84, "Belief", ["posterior over the", "hidden position"], TEAL),
         box(826, 34, 170, 84, "Forecast", ["law of the next symbol,", "computed exactly"], TEAL),
         box(566, 268, 170, 84, "State", ["128 numbers inside", "a trained transformer"], RUST),
         box(826, 268, 170, 84, "Prediction", ["what the network", "actually outputs"], RUST),
         arrow(194, 192, 288, 192), arrow(460, 176, 564, 92, TEAL), arrow(736, 76, 824, 76, TEAL),
         arrow(460, 208, 564, 294, RUST), arrow(736, 310, 824, 310, RUST),
         line(651, 122, 651, 264, MUTE, 1.2, "stroke-dasharray='4 4'"),
         line(911, 122, 911, 264, MUTE, 1.2, "stroke-dasharray='4 4'"),
         text(520, 92, "exact filter", 13, TEAL, "end"), text(520, 306, "training", 13, RUST, "end"),
         badge(241, 192, "3", "gluing", dy=-22), text(241, 226, "holonomy", 13),
         badge(780, 76, "1", "its period", dy=-22),
         badge(651, 193, "7", "belief or forecast", "start"),
         badge(506, 246, "4", "how the loop forms", "end"),
         badge(566, 372, "5", "what it remembers", "start"),
         badge(780, 310, "6", "what is read", dy=32),
         badge(911, 193, "2", "", "start"),
         text(931, 189, "certified", 13, INK, "start"), text(931, 205, "loops", 13, INK, "start"),
         text(109, 136, "structure of the world", 14), text(781, 20, "structure induced by the task", 14, TEAL),
         text(996, 377, "structure formed in training", 14, RUST, "end")]
    save("programme.svg", 1024, 400, "The objects of the programme and the seven questions", b)


def worlds():
    b, s, top = [], 112, 52

    def sheet(x, name, note, left=None, right=None, horiz=False):
        o = [f"<rect x='{x}' y='{top}' width='{s}' height='{s}' fill='#f6f8fa' stroke='{LINE}' stroke-width='1.5'/>"]
        for (px, way) in ((x, left), (x + s, right)):
            if way:
                y1, y2 = (top + s, top) if way == "up" else (top, top + s)
                o.append(arrow(px, y1, px, (y1 + y2) / 2 - (4 if way == "up" else -4), TEAL, 2.6))
                o.append(line(px, (y1 + y2) / 2, px, y2, TEAL, 2.6))
        if horiz:
            for py in (top, top + s):
                o.append(arrow(x, py, x + s / 2 + 4, py, RUST, 2.6))
                o.append(line(x + s / 2, py, x + s, py, RUST, 2.6))
        o.append(text(x + s / 2, top - 16, name, 15))
        o += [text(x + s / 2, top + s + 24 + 17 * i, t, 12.5, MUTE) for i, t in enumerate(note)]
        return o

    b += sheet(30, "square", ["no gluing", "H₁ = 0"])
    b += sheet(192, "cylinder", ["one circle", "H₁ = ℤ"], "up", "up")
    b += sheet(354, "Möbius strip", ["the same H₁ = ℤ,", "orientation reversed"], "up", "down")
    b += sheet(516, "two tori", ["isometric worlds; one", "sensor sheared by a twist"], "up", "up", True)
    b.append(line(516 + 14, top + s - 10, 516 + s - 14, top + s - 10, INK, 1.5))
    b.append(line(516 + 14, top + s - 10, 516 + s - 14, top + 12, INK, 1.5, "stroke-dasharray='5 4'"))
    b += sheet(678, "punctured torus", ["three sheets above;", "crossings permute them"], "up", "up", True)
    b.append(f"<circle cx='{678 + s / 2}' cy='{top + s / 2}' r='13' fill='#fff' stroke='{INK}' stroke-width='1.5'/>")
    b.append(text(678 + s + 10, top + s / 2 + 5, "a", 15, TEAL, "start", "font-style='italic'"))
    b.append(text(678 + s / 2 + 22, top + s - 8, "b", 15, RUST, "middle", "font-style='italic'"))
    save("worlds.svg", 830, 220, "The hidden worlds, drawn by their edge identifications", b)


def two_band():
    b, m = [], 6

    def pos(cx, cy, i, r=70):
        t = math.pi / 2 - 2 * math.pi * i / 12
        return cx + r * math.cos(t), cy - r * math.sin(t)

    for k, (a, bb, lab, res) in enumerate(((2, -1, "neighbours only", "ℤ, period 1"),
                                           (2, 0, "add exact opposites", "ℤ⁷, period 1"),
                                           (2, 1, "add almost-opposites", "ℤ, period 2"))):
        cx, cy = 105 + 190 * k, 126
        for i in range(12):
            for j in range(i + 1, 12):
                d = min(j - i, 12 - j + i)
                if d == 1 or d <= a:
                    b.append(line(*pos(cx, cy, i), *pos(cx, cy, j), TEAL, 2.4 if d == 1 else 1.1))
                elif d >= m - bb and bb >= 0:
                    b.append(line(*pos(cx, cy, i), *pos(cx, cy, j), RUST, 0.9, "opacity='.75'"))
        b += [dot(*pos(cx, cy, i), 4.2, INK) for i in range(12)]
        b += [text(cx, 30, lab, 14), text(cx, 232, res, 16)]
    if 2 * 2 + 0 >= m or 3 * 2 >= 2 * m or 2 * 2 + 1 >= m:
        raise SystemExit("the drawn cases must lie in the nonzero rows of the theorem")
    x0, y0, c = 640, 60, 34
    b.append(text(x0 + 2.5 * c, 30, "all cases with 12 labels", 14))
    for a in range(1, 6):
        b.append(text(x0 + (a - .5) * c, y0 + 4 * c + 18, a, 12.5, MUTE))
        for bb in range(-1, 3):
            if a + bb >= m or bb > a:
                continue
            x, y = x0 + (a - 1) * c, y0 + (2 - bb) * c
            if bb == -1:
                v = 1 if 3 * a < 2 * m else 0
            elif bb == 0:
                v = 1 if 2 * a < m else 0
            else:
                v = 2 if 2 * a + bb < m else 0
            fill = {0: "#eef0f4", 1: TEAL, 2: RUST}[v]
            b.append(f"<rect x='{x + 1}' y='{y + 1}' width='{c - 2}' height='{c - 2}' rx='3' fill='{fill}'/>")
            b.append(text(x + c / 2, y + c / 2 + 5, v, 14, INK if v == 0 else "#fff"))
    for bb in range(-1, 3):
        b.append(text(x0 - 12, y0 + (2.5 - bb) * c + 5, "–" if bb == -1 else bb, 12.5, MUTE))
    b.append(text(x0 + 2.5 * c, y0 + 4 * c + 36, "short band a", 12.5, MUTE))
    b.append(text(x0 - 34, y0 + 2 * c, "long band b", 12.5, MUTE, "middle",
                  f"transform='rotate(-90 {x0 - 34} {y0 + 2 * c})'"))
    save("two_band.svg", 850, 285, "Period of the marked circuit in two-band complexes on twelve labels", b)


def memory():
    rows = [("original world", "original_world"), ("slow walk", "slow_walk"),
            ("wider sensor", "wider_sensor"), ("noisier sensor", "noisier_sensor"), ("noisiest sensor", None)]
    x0, x1, top, step, hi = 170, 700, 50, 46, 0.10

    def X(v):
        return x0 + (x1 - x0) * v / hi
    b = [text(x0, 24, "Agreement of the loop's angle with what the older observations add", 14, INK, "start")]
    bottom = top + step * len(rows)
    for t in (0, .02, .04, .06, .08, .10):
        b += [line(X(t), top - 8, X(t), bottom, LINE, 1), text(X(t), bottom + 18, f"{t:.2f}", 12.5, MUTE)]
    b += [line(X(.01), top - 8, X(.01), bottom, INK, 1.5, "stroke-dasharray='5 4'"),
          text(X(.01), bottom + 36, "margin fixed in advance, 0.01", 12.5, INK, "start")]
    for i, (name, f) in enumerate(rows):
        y = top + step * i + 17
        b.append(text(x0 - 14, y + 5, name, 14, INK, "end"))
        if f is None:
            b.append(text(X(.013), y + 5, "no valid angle in one of the three networks, so no verdict", 13, MUTE, "start"))
            continue
        o = json.loads((REC / "memory" / f"{f}.json").read_text(encoding="utf-8"))
        v = o["controls"]["delta4_orc"]["all"]["point"]
        b.append(f"<path d='M{X(v):.1f} {y - 7} l7 7 l-7 7 l-7 -7z' fill='{RUST}' stroke='#fff' stroke-width='1.5'/>")
        for k, m in enumerate(o["per_model"].values()):
            yy = y + 9 * (k - 1)
            b.append(line(X(m["L"]), yy, X(m["U"]), yy, TEAL, 2.2))
            b.append(dot(X(m["point_minus"]), yy, 4))
    b += [dot(730, 60), text(742, 65, "one network,", 13, INK, "start"), text(742, 82, "with its bounds", 13, INK, "start"),
          f"<path d='M730 101 l7 7 l-7 7 l-7 -7z' fill='{RUST}'/>", text(742, 113, "exact filter", 13, INK, "start")]
    save("memory.svg", 850, bottom + 50, "Dependence of the loop on observations before the last four, by world", b)


def ceiling():
    data = json.loads((ROOT / "docs/proposals/THEORY_OUTPUTS/kappa_ceiling_500_1000_2000.json").read_text(encoding="utf-8"))
    x0, x1, top, step = 150, 640, 48, 56

    def X(v):
        return x0 + (x1 - x0) * (v - 1) / 5
    b = [text(x0, 24, "Ratio of the largest to the smallest scale at which the loop survives", 14, INK, "start")]
    ns = sorted({r["n"] for r in data})
    bottom = top + step * len(ns)
    for t in range(1, 7):
        b += [line(X(t), top - 8, X(t), bottom, LINE, 1), text(X(t), bottom + 18, t, 12.5, MUTE)]
    for i, n in enumerate(ns):
        y = top + step * i + 18
        b.append(text(x0 - 14, y + 5, f"{n:,} histories", 14, INK, "end"))
        for r in data:
            if r["n"] != n:
                continue
            if r["family"] == "cylinder":
                b.append(dot(X(r["fixed_kappa"]), y - 8, 4.5, TEAL))
            else:
                v = X(r["ceiling"])
                b.append(line(v, y + 3, v, y + 17, RUST, 3))
    b += [dot(668, 60, 4.5), text(680, 65, "cylinder: certified by", 13, INK, "start"),
          text(680, 82, "one map fixed in advance", 13, INK, "start"),
          line(668, 100, 668, 114, RUST, 3), text(680, 112, "square: ceiling over", 13, INK, "start"),
          text(680, 129, "every possible map", 13, INK, "start")]
    save("ceiling.svg", 850, bottom + 34, "Certified loop on the cylinder against the exact ceiling on the square", b)


def order():
    b = []

    def run(x, title, steps):
        o, level = [text(x + 130, 26, title, 14)], {0: 56, 1: 96, 2: 136}
        for s, y in level.items():
            o += [line(x, y, x + 260, y, LINE, 1.5), text(x - 14, y + 5, s, 13, MUTE)]
        cur, px = 0, x + 10
        o.append(dot(px, level[cur], 5, INK))
        for name, perm, col in steps:
            nxt = perm[cur]
            o += [line(px, level[cur], px + 45, level[cur], INK, 2),
                  arrow(px + 45, level[cur], px + 85, level[nxt] + (0 if nxt == cur else (-5 if nxt > cur else 5)), col, 2.4),
                  text(px + 65, 164, name, 16, col, "middle", "font-style='italic'")]
            px, cur = px + 85, nxt
        o += [line(px, level[cur], px + 60, level[cur], INK, 2), dot(px + 62, level[cur], 5, INK),
              text(x + 252, level[cur] - 10, f"ends on {cur}", 13, INK, "middle")]
        return o
    a, c = ("a", (1, 0, 2), TEAL), ("b", (0, 2, 1), RUST)
    b += run(60, "cross a, then b", (a, c)) + run(450, "cross b, then a", (c, a))
    save("order.svg", 770, 182, "The same two crossings in the two orders end on different sheets", b)


if __name__ == "__main__":
    for draw in (programme, worlds, two_band, memory, ceiling, order):
        draw()
        print("wrote", draw.__name__)
