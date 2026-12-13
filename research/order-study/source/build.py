from pathlib import Path
import json,csv,re
from html import escape
W=Path(__file__).resolve().parent
D=W.parent/'paper'
D.mkdir(exist_ok=True)
def read(name):
    return (W/name).read_text(encoding='utf8')
def write(name,s):
    (D/name).write_bytes(s.encode('utf8'))
sources={int(i):(a,y,t,j,url) for line in read('references.psv').splitlines() for i,a,y,t,j,url in [line.split('|')]}
assert len(sources)==30
fits=json.loads(read('../standalone/records/results.json'))['models']
audit=list(csv.DictReader(read('../audit/audit_full.csv').splitlines()))
def svg(h,items):
    return f'<svg role="img" viewBox="0 0 680 {h}" xmlns="http://www.w3.org/2000/svg" style="display:block;direction:ltr;width:100%;height:auto;font:15px Arial"><rect width="680" height="{h}" fill="#f4f7f6"/>'+''.join(items)+'</svg>'
ink='#182f42'
accent='#06685d'
copper='#a04725'
mid='#496172'
light='#c3d2d3'
def text(x,y,s,col=ink,size=15,anchor='middle',bold=0):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{col}" style="font-size:{size}px;font-weight:{700 if bold else 400}">{escape(s)}</text>'
def line(x,y,u,v,col=light,width=1):
    return f'<path d="M{x},{y} L{u},{v}" stroke="{col}" fill="none" stroke-width="{width}"/>'
def point(x,y,col,r=4):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{col}"/>'
def history():
    items=[]
    def x(v):
        return 207+32*v
    for t in range(-4,9,2):
        items+=[line(x(t),11,x(t),146,light if t else mid,1 if t else 1.6),text(x(t),166,str(t).replace('-','−'),mid,14)]
    for j,(world,label,sg) in enumerate([('original','Original','1.25  /  0.20'),('selected','Wider','1.75  /  0.20'),('slow','Slow walk','1.25  /  0.83'),('noisier','Noisier','2.00  /  0.20')]):
        a=sorted(1000*float(r['gain_8']) for r in audit if r['world']==world and r['source'].startswith('model'))
        y=26+35*j
        cr=copper if a[0]<0 else accent
        items+=[text(575,y+4,label,ink,16,'start',1),text(553,y+4,sg,mid,13,'end')]
        for k,v in enumerate(a):
            items+=[point(x(v),y+8*(k-1),cr,3.5)]
    return svg(175,items)
def score():
    it=[]
    def x(v):return 95+8700*v
    for t in range(5):
        it+=[line(x(t/100),12,x(t/100),114,mid if t==0 else light),text(x(t/100),133,str(t)+'%',mid,14)]
    for j,(k,f) in enumerate(fits.items()):
        l,h=f['S_ci95']
        s=f['S']
        y=28+34*j
        it+=[text(17,y+5,k,ink,16,'start',1),line(x(l),y,x(h),y,accent,2.4),point(x(s),y,accent,5),text(658,y+5,f'{s:.2%}    [{l:.2%}, {h:.2%}]',ink,15,'end',1)]
        for t in (l,h):it.append(line(x(t),y-5,x(t),y+5,accent,1.7))
    return svg(143,it)
def design():
    it=[]
    for x,label in [(141,'1–24'),(359,'25–28'),(568,'29–32')]:
        it.append(text(x,18,label,mid,13,'middle',1))
    for j,perm in enumerate(('ABCD','ADCB','BACD')):
        y=26+28*j
        for i in range(24):
            it.append(f'<rect x="{22+10*i}" y="{y+3}" width="8" height="16" rx="1" fill="#b7cdcd"/>')
        for i,ch in enumerate(perm):
            x=283+i*40
            it+=[f'<rect x="{x}" y="{y}" width="36" height="22" rx="2" fill="{[accent,"#384e76",copper,"#6a536b"][ord(ch)-65]}"/>',text(x+18,y+16,ch,'white',15,'middle',1)]
        for i in range(4):it.append(f'<rect x="{461+i*50}" y="{y+3}" width="47" height="16" rx="2" fill="#b7cdcd"/>')
    return svg(111,it)
charts={'history':history(),'skill':score(),'design':design()}
for k,s in charts.items():write(k+'.svg',s)
css="""
@page{size:A4;margin:0}
*{box-sizing:border-box}
body{background:#e6ebef;color:#182d40;font-family:Arial,sans-serif;direction:ltr;margin:0;-webkit-print-color-adjust:exact;print-color-adjust:exact}
section{background:white;position:relative;width:210mm;height:296.8mm;padding:14mm 18.5mm 13mm;display:flex;flex-direction:column;margin:6mm auto;break-after:page}
section:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;align-items:center;color:#435c69;font-size:9.2pt;line-height:1.2}
header{height:6mm;margin-bottom:4.8mm;font-weight:bold;color:#11645f}
footer{height:6mm;margin-top:4mm;font-size:9pt}
header b,footer b{font-family:Calibri,Arial;font-size:10pt;letter-spacing:1px}
main{flex:1;min-height:0}
article{font-size:11.5pt;line-height:1.45}
h1,h2{line-height:1.28;break-after:avoid}
h1{font-size:1.72em;letter-spacing:-.025em;color:#0d1722;margin:0 0 .57em}
.cover h1{font-size:2.03em;color:#080c11;margin:0 0 .24em}
.subtitle{color:#395568;font-size:1.12em;margin-bottom:1.05em}
h2{font-size:1.17em;color:#09675e;margin:.87em 0 .28em}
p{margin:0 0 .59em;orphans:2;widows:2}
p:last-child{margin-bottom:0}
strong{color:#132732}
bdi{font-family:Arial;direction:ltr;unicode-bidi:isolate;white-space:nowrap}
a{text-decoration:none;color:#076256}
.ref{font-size:.83em;white-space:nowrap;color:#06645b;font-weight:bold}
.eq{direction:ltr;text-align:center;font:1.07em/1.35 'Cambria Math',Cambria,serif;margin:.48em 0 .58em;color:#093f47;white-space:nowrap}
.eq sub,.eq sup{font-size:.7em}
table{width:100%;border-collapse:collapse;font-size:.91em;line-height:1.34;margin:.75em 0 .53em;table-layout:auto}
th,td{padding:.47em .59em;text-align:left;vertical-align:middle;border-bottom:1px solid #d6e2e4}
th{background:#203d4b;color:white;font-weight:600}
td:first-child{font-weight:bold;color:#104e51}
tbody tr:nth-child(even){background:#f2f6f6}
th:not(:first-child){text-align:right}td.ltr{direction:ltr;text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.caption{font-size:.88em;color:#3b5564;margin:.34em 0 .91em;line-height:1.42}
figure{margin:.68em 0 .37em}
.bib h1{margin:0 0 .5em}
.citation{display:grid;grid-template-columns:2.15em auto;direction:ltr;gap:.27em;line-height:1.32;font-size:.94em;text-align:left;margin:0 0 .89em}
.citation .id{color:#0c645b;font-weight:bold}
.citation .venue{color:#475965}
.citation a{font-weight:500}
.citation strong{font-weight:bold}
@media print{body{background:white}section{margin:0;box-shadow:none}}
@media screen{section{box-shadow:0 2px 9px #bcc7ce}}
"""
def refs(lo,hi):
    x='<h1>References</h1>' if lo==1 else '<h1>References continued</h1>'
    for i in range(lo,hi+1):
        a,y,t,j,url=sources[i]
        x+=f'<div class="citation" id="ref{i}" lang="en"><span class="id">[{i}]</span><div><strong>{escape(a)} ({y}).</strong> <a href="{url}">{escape(t)}.</a> <span class="venue">{escape(j)}.</span></div></div>'
    return x
def rich(s):
    def cite(m):
        ids=[int(i) for i in m.group(1).split(',')]
        if not all(i in sources for i in ids):
            return m.group()
        links=', '.join(f'<a href="{sources[i][-1]}">{i}</a>' for i in ids)
        return '<span class="ref">['+links+']</span>'
    return re.sub(r'\[(\d+(?:,\s*\d+)*)\]',cite,escape(s))
def page(s):
    body=[]
    rows=[]
    def table():
        if not rows:return ''
        b='<table><thead><tr>'+''.join('<th>'+rich(t)+'</th>' for t in rows[0])+'</tr></thead><tbody>'
        for row in rows[1:]:
            b+='<tr>'
            assert len(row)==len(rows[0])
            for col,v in enumerate(row):
                b+=('<td>'+rich(v)+'</td>') if col==0 or re.search('[a-zA-Z]{3}',v) else '<td class="ltr">'+escape(v)+'</td>'
            b+='</tr>'
        rows.clear()
        return b+'</tbody></table>'
    for l in s.strip().splitlines():
        if l.startswith('|'):
            rows.append(l[1:-1].split('|'))
            continue
        body.append(table())
        if l.startswith('# '):body.append('<h1>'+rich(l[2:])+'</h1>')
        elif l.startswith('## '):body.append('<h2>'+rich(l[3:])+'</h2>')
        elif l.startswith(':'):body.append('<div class="subtitle">'+rich(l[1:])+'</div>')
        elif l.startswith('> '):body.append('<p class="caption">'+rich(l[2:])+'</p>')
        elif l.startswith('! '):body.append('<div class="eq">'+l[2:]+'</div>')
        elif l.startswith('@'):body.append('<figure>'+charts[l[1:]]+'</figure>')
        elif l:body.append('<p>'+rich(l)+'</p>')
    return ''.join(body)+table()
def make(fn,txt,tag,bibliography=True):
    title=escape(txt.splitlines()[0][2:])
    pages=[page(s) for s in txt.split('---')]+([refs(1,15),refs(16,30)] if bibliography else [])
    parts=['<!doctype html><html dir="ltr" lang="en"><head><meta charset="utf-8"><title>'+title+'</title><style>'+css+'</style></head><body>']
    for i,content in enumerate(pages):
        cc='cover' if not i else 'bib' if bibliography and i>=len(pages)-2 else ''
        parts.append(f'<section class="{cc}"><header><span>{tag}</span><b dir="ltr">TOPO-PILOT</b></header><main><article>{content}</article></main><footer><span>13 December 2026</span><b dir="ltr">{i+1:02} / {len(pages):02}</b></footer></section>')
    parts.append("""<script>
    function fit(){document.querySelectorAll('section').forEach((s,i)=>{
      let a=s.querySelector('article'),m=s.querySelector('main')
      let max=s.className==='bib'?12.15:12.2,lo=8.2,hi=max
      for(let k=0;k<12;k++){let z=(lo+hi)/2;a.style.fontSize=z+'pt'
        if(a.getBoundingClientRect().height>m.clientHeight-10 || a.scrollWidth>m.clientWidth+2)hi=z
        else lo=z}
      a.style.fontSize=(Math.floor(lo*20)/20)+'pt'
    })}
    fit();document.fonts.ready.then(fit);window.addEventListener('beforeprint',fit)
    </script></body></html>""")
    write(fn+'.html',''.join(parts))
    md=[]
    for l in txt.splitlines():
        if l.startswith('@'):l='!['+l[1:]+']('+l[1:]+'.svg)'
        if l.startswith(':'):l='*'+l[1:]+'*'
        if l.startswith('! '):l='<div dir="ltr" align="center">'+l[2:]+'</div>'
        if l.startswith('|') and not md[-1].startswith('|'):
            md.append(l)
            md.append('|'+' --- |'*(l.count('|')-1))
        else:md.append(l)
    if bibliography:md.append('# References')
    for i,(a,y,t,j,u) in (sources.items() if bibliography else []):
        md.append(f'<p dir="ltr">[{i}] {escape(a)} ({y}). <a href="{u}">{escape(t)}</a>. {escape(j)}.</p>')
    write(fn+'.md',re.sub(r'\|\n\n\|','|\n|','\n\n'.join(md))+'\n')

make('Topo-Pilot-Article-v3-EN',read('article.txt'),'Research paper   /   Second revision')
make('Topo-Pilot-Review-and-Design-EN',read('review.txt'),'Supplement   /   Review and design',False)
