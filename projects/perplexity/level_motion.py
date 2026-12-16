"""A more tactile perspective for the inner reflection exercise."""
from machine import *
src=P/'soundtrack.py'
base=P/'ref/levels-gentle.txt'
if not base.exists():base.write_text(src.read_text(encoding="utf-8-sig"),encoding='utf-8')
text=base.read_text(encoding='utf-8')
text=text.replace('Gesture(2075,','Gesture(2069,')
text=text.replace("    raise KeyError(variant)",'''    if variant=='facet':
        # The return of light needs a more tactile contact than the
        # handoff to the photo. Keep one pulse's sonic identity across all
        # three reflections, with the second heard through liquid.
        lift={
             43:(.24,.0),170:(1.31,.29),254:(1.65,.18),488:(1.11,.03),
             677:(1.95,.36),711:(1.77,.08),806:(1.2,.29),1105:(1.38,.19),
             1355:(3.48,.61),1387:(3.21,.56),1418:(3.21,.74),
             1798:(1.91,.54),2069:(1.57,.14),2420:(.91,.12),2474:(.73,.14),
        }
        out=[]
        for g in SHAPE:
            amount,relief=lift[g.frame]
            before,after,under=g.duck
            takes=[]
            for j,item in enumerate(g.layers):
                d=amount
                if g.frame in (1355,1387,1418) and j==1:d+=2.71
                if g.frame==1798 and j==0:d-=.81
                if g.frame==2420 and j>=2:d+=.86
                if g.frame==170 and j==1:d+=.83
                takes.append(replace(item,level=item.level+d))
            out.append(replace(g,layers=tuple(takes),duck=(before,after,under+relief)))
        return tuple(out)
    raise KeyError(variant)''')
src.write_text(text,encoding='utf-8')
