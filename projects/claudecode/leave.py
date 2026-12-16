"""Match the dioptric softness of the accepted edit on the handoff position."""
from proofs import *
from reader import ordinates
import approval

def crop(pic,y):
    return pic.crop((164,y-52,1660,y+52))
def study(tag):
    c=Canvas(W)
    a=Spectrum(c)
    saved=approval.INHERITED
    try:
        f=approval.CHOICE
        y=int(round(approval.stripe_y(f)))
        c.start(f)
        approval.edit_plate(c,f)
        exact=crop(c.image(),y)
        images=[exact.crop((343,0,752,104))]
        ref=ordinates(exact)
        report=[]
        for body,edge in ((.0,.0),(.5,.4),(.93,.65),(1.24,.92),(1.55,1.2),(1.9,1.5),(2.2,1.8)):
            guard.budget(ROOT,10)
            approval.INHERITED=body,edge
            c.start(f)
            approval.edit_plate(c,f,carry=True)
            approval.stripe(c,f)
            approval.answer_lens(c,f)
            call=crop(c.image(),y)
            images.append(call.crop((343,0,752,104)))
            err=np.abs(ordinates(call)-ref)
            region=err[14:-14,220:1210]
            seam=np.concatenate([err[10:20,220:1210],err[-20:-10,220:1210]])
            entry=dict(inherited=[body,edge],glyph=float(region.mean()),stroke=float(np.quantile(region,.98)),
                    max=float(region.max()),seam=float(seam.mean()))
            report.append(entry)
            print({k:round(v,3) if isinstance(v,float) else v for k,v in entry.items()})
        exportjson('test/'+tag+'.json',report)
        make_grid(images,2).save('proof/'+tag+'.png',compress_level=2)
    finally:
        approval.INHERITED=saved
        c.gpu()
        c.release()
if __name__=='__main__':study(sys.argv[1])
