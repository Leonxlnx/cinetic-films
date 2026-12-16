from machine import *
p=P/'monitor.py'
x=p.read_text(encoding="utf-8-sig")
if 'import bridge_read' not in x:
    x=x.replace("from cadence import Meter","from cadence import Meter\nimport bridge_read")
    x=x.replace("    if start is not None:cmd+=['-frames:v','1']",
            "    if start is not None:cmd+=['-frames:v','1']\n    elif chosen is not None:cmd+=['-frames:v',str(len(chosen))]")
    x=x.replace("    jsonfile(target/'motion.json',distances)","""    if plan.key=='preview':
        bridge_read.preview(target,path,plan.width,frames,sheet)
    jsonfile(target/'motion.json',distances)""")
    x=x.replace("    wanted=sorted(set(checks)|special)","    inserts=bridge_read.Frames()\n    wanted=sorted(set(checks)|special|bridge_read.SELECTED)")
    x=x.replace("        if t in ALTERNATES:\n","        inserts.add(t,pic)\n        if t in ALTERNATES:\n")
    x=x.replace("    assert count==len(wanted),count\n","    assert count==len(wanted),count\n    inserts.write(target,sheet)\n")
    p.write_text(x,encoding='utf-8')
