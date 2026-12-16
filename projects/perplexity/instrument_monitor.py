from machine import *
source=P/'monitor.py'
x=source.read_text(encoding="utf-8-sig")
if 'from cadence import Meter' not in x:
    x=x.replace("from collections import defaultdict","from collections import defaultdict\nfrom cadence import Meter")
    x=x.replace("    saved={}\n    last=None","    saved={}\n    exposure=Meter(a)\n    last=None")
    x=x.replace("        if i in keep:saved[i]=pic","        exposure.add(i,pic)\n        if i in keep:saved[i]=pic")
    x=x.replace("    if mark:\n","    report['tenths']=exposure.finish(target,cuts)\n    if mark:\n")
    source.write_text(x,encoding="utf-8")
