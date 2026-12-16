"""One-time redesign. Superseded after the new source is written."""
from machine import *
path=P/'wetprint.py'
x=path.read_text(encoding="utf-8-sig")
if 'def release(f)' not in x:
    x=x.replace("def source_elements(c,f,p):",'''def release(f):
    # The chosen word makes a little space on each side before the liquid
    # reaches it. The two short clauses remain intact while separating.
    a=curve(f,639.,655.,(.36,.014,.45,1.))
    b=curve(f,639.,656.,(.32,.021,.41,1.))
    return 102.*a,110.*b,smooth(f,641.,654.),smooth(f,642.,655.)
def source_elements(c,f,p):'''.replace('smooth(f,641.,654.),smooth(f,642.,655.)','smooth(f,654.,641.),smooth(f,655.,642.)'))
    i=x.index("            qL=curve(")
    j=x.index("            txt(c,NEAR",i)
    x=x[:i]+'''            before,after=an.QUOTE.split(NEAR)
            xR=p.x+letter_x(an.QUOTE,after,p.sz,an.Q_WT,p.ls)
            u,v,aL,aR=release(f)
            txt(c,before,p.x-u,p.y,p.sz,ink,an.Q_WT,a=aL,ls=p.ls)
            txt(c,after,xR+v,p.y,p.sz,ink,an.Q_WT,a=aR,ls=p.ls)
'''+x[j:]
    path.write_text(x,encoding="utf-8")
