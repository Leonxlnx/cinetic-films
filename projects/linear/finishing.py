"""Independent stills of the most exact text, geometry and graphic joins."""
from projection import *
import master,audit,registration

def inspect():
    for segment in master.CHAPTERS+list(master.TAILS.values()):
        print(segment,master.source_id(segment,master.encode_args(*segment[:2],1920,'master'),segment[2]=='crest')[:16])
    report=registration.inspect()
    for name,value in report.items():
        if isinstance(value,dict) and 'residual_px' in value:assert value['residual_px']<=value['tolerance'],name
    from signature import signature
    shots=[113,209,317,546,635,691,822,935,1035,1129,1165,1319]
    contact([(f,lambda c,k: composition(c,k,None)) for f in shots],'story-polish',448,3)
    with Projector() as projector:
        v=projector.expose(544,sharp=True)
        writepng('codex-ui',v)
        writepng('join-phrase',v[631:841,700:1528])
        v=projector.expose(1219,sharp=True)
        writepng('proof1219',v)
        v=projector.expose(2148,sharp=True)
        writepng('cut-bayposter',v)
        for public in (False,True):
            v=projector.expose(2592,public)
            bgr=cv.cvtColor(v,cv.COLOR_BGRA2BGR)
            print('locked',public,audit.closing_bounds(bgr),flush=True)
    stills=[]
    for public in (False,True):
        for f in (2520,2553,2571,2584,2591,2592):
            s=sk.Surface(864,424)
            c=s.getCanvas();c.translate(-528,-328)
            E.ending(c,f,public)
            a=s.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType)
            stills.append((f,a[16:-16,84:-84,:3].copy()))
    audit.wall('two-closes',stills,3,436)
    print('Original media inspection only, no export',flush=True)
if __name__=='__main__':inspect()

