"""Static SVG for the calibrated low-signal series (standard library only)."""
import csv
from html import escape
from pathlib import Path
import sys


def main(src, dst):
    rows=[r for r in csv.DictReader(src.open(encoding="utf-8")) if r["arm"].startswith("lo")]
    y=lambda v: 330-285*float(v)
    x=lambda r: 135+600*float(r["mixture_k2"])
    colors={"state_w1":"#2755a5","state_w2":"#a84819","exact_w1":"#44659a","exact_w2":"#a2644c"}
    legends={"state_w1":"state, period 1","state_w2":"state, period 2",
             "exact_w1":"oracle, period 1","exact_w2":"oracle, period 2"}
    elements=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="420" viewBox="0 0 1000 420" role="img">',
              "<title>Marked widths under fixed KL signal</title>",
              '<rect width="100%" height="100%" fill="#fffdf9"/>']
    def text(xx,yy,label,size=14,extra=""):
        elements.append(f'<text x="{xx}" y="{yy}" font-family="sans-serif" fill="#252527" font-size="{size}" {extra}>{escape(label)}</text>')
    text(64,41,"Geometry across harmonic mixtures",24)
    text(64,67,"Matched low signal (0.015 nat), across all 3 seeds and 2 held-out panels")
    for v in (0,.1,.2,.3,.4,.5,.6,.7,.8):
        elements.append(f'<path d="M120 {y(v)} H749" stroke="#ddd8cf" />')
        text(113,y(v)+4,f"{v:.1f}",15,'text-anchor="end"')
    for i,(k,color) in enumerate(colors.items()):
        ab=" ".join(f"{x(r):.4g},{y(r[k]):.5g}" for r in rows)
        stroked='stroke-dasharray="7 6"' if k.startswith("exact") else ''
        elements.append(f'<polyline points="{ab}" stroke="{color}" stroke-width="3" {stroked} fill="none"/>')
        for j,r in enumerate(rows):
            if k.startswith("state"):
                elements.append(f'<circle cx="{x(r)}" cy="{y(r[k])}" r="4.5" fill="{color}"/>')
        yy=142+31*i
        elements.append(f'<path d="M775 {yy} H806" stroke="{color}" stroke-width="3" {stroked}/>')
        text(819,yy+4,legends[k],15)
    for r in rows:
        text(x(r),353,r["mixture_k2"],15,'text-anchor="middle"')
    text(435,386,"Fraction of target amplitude on harmonic 2",16,'text-anchor="middle"')
    text(37,230,"Normalized width",16,'transform="rotate(-90 37 230)"')
    elements.append("</svg>")
    dst.write_text("\n".join(elements),encoding="utf-8")


if __name__=="__main__":
    main(Path(sys.argv[1]),Path(sys.argv[2]))

