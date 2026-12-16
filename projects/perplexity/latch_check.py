"""Link the timed output to its decoded audits and source hold measurements."""
from machine import *
src=P/'build.py'
base=P/'ref/early-fields/build-no-audit.py.txt'
if not base.exists():base.write_bytes(src.read_bytes())
x=base.read_text(encoding="utf-8-sig")
x=x.replace('import argparse,time,sys,os','import argparse,time,sys,os,zlib')
x=x.replace('    last_i=a','    signatures=[]\n    last_i=a')
x=x.replace('                n=enc.stdin.write(view)','                signatures.append(zlib.crc32(view))\n                n=enc.stdin.write(view)')
x=x.replace("    result=dict(fingerprint=detail","""    raw_stills=[]
    begin=a
    for pos,d in enumerate(signatures):
        if pos and d!=signatures[pos-1]:
            if a+pos-begin>1:raw_stills.append([begin,a+pos-1])
            begin=a+pos
    if b-begin>1:raw_stills.append([begin,b-1])
    print('Exact held source intervals',raw_stills,flush=True)
    result=dict(raw_stills=raw_stills,fingerprint=detail""")
x=x.replace('    info=mux(plan,pieces,track)','''    info=mux(plan,pieces,track)
    import verify
    verify.check(plan)''')
src.write_text(x,encoding='utf-8')
g=(P/'guide.py').read_text(encoding='utf-8-sig').replace('puncture=add2=tuple','puncture=tuple')
(P/'guide.py').write_text(g,encoding='utf-8')
