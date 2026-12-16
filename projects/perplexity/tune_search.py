"""Revise typography and motion from the first six design poses."""
from pathlib import Path
p=Path("opening.py");s=p.read_text(encoding="utf-8-sig")
s=s.replace('(807.,438.)','(807.,257.)')
s=s.replace('''        wght=ASK_WT if f>=160 else T_WT
        spacing=mix(T_LS,0.,v)''','''        wght=int(round(mix(T_WT,ASK_WT,v)))
        spacing=mix(T_LS,0.,v)
        left=mix(A,TX,off)
        if f>=134 and k:
            measured=left+letter_x(ASK,t,size,wght,spacing)
            if k in (1,2):align=measured
            elif f>=145:align=max(align,measured)''')
s=s.replace('''            align=Q_X[k]+32.*(1.-q)''','''            align=align''')
s=s.replace('''    mark(c,960,223.,474.,'wordmark',INK)''','''    wordmark=curve(f,153,172,(.18,.43,.22,1.))
    if wordmark>0:mark(c,960,223.+19.*(1.-wordmark),474.,'wordmark',INK,smooth(f,153,165))''')
s=s.replace('''    x=mix(940.,PX,curve(f,136,169,(.39,.03,.24,1.)))''','''    x=mix(940.,PX,curve(f,133,169,(.39,.03,.24,1.)))''')
s=s.replace('''    y=mix(526.,PY,p)-33.*sin(p*pi)''','''    y=mix(526.,PY,p)-62.*sin(p*pi)''')
s=s.replace('''        wave=.032*sin''','''        wave=.046*sin''')
s=s.replace('''+.018*sin(7.*theta''','''+.026*sin(7.*theta''')
s=s.replace('''        r0*=1.+wave*(1.-q)''','''        r0*=1.+wave*(1.-q)+.044*sin(theta*2.-p*.77-.13)*(1.-q)''')
p.write_text(s,encoding="utf-8")
p=Path("answer.py");s=p.read_text(encoding="utf-8-sig")
s=s.replace("TAB_Y=192.","TAB_Y=216.")
s=s.replace("ASK_Y=392.","ASK_Y=401.")
s=s.replace("ACTIVITY_Y=538.","ACTIVITY_Y=549.")
s=s.replace("CLAIM_Y=681.","CLAIM_Y=755.")
s=s.replace("        if q<.5:", "        if q<.5:")
s=s.replace("""        x=LEFT+C_WIDTH*.65""","""        x=LEFT+C_WIDTH-116.*SCALE""")
s=s.replace("""    if f<263 or retire>=1:return""","""    if f<263 or retire>=1:return""")
s=s.replace("""        with local(c,LEFT,y,SCALE):
            ui.tabs(c,0,520)""","""        scale2=SCALE*.902
        with local(c,LEFT,y,scale2):
            ui.tabs(c,0,520*SCALE/scale2)""")
s=s.replace("""        if q>0.:
            with alpha(c,1.-q):
                with local(c,0.,-101.*q):
                    submit(c,s,f)""","""        if q>0.:
            with alpha(c,1.-q):
                with local(c,0.,-101.*q):
                    submit(c,s,f)""")
p.write_text(s,encoding="utf-8")
