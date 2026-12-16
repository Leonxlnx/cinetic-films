"""The selected Mail icon supplies the first and fourth rules of the draft.
The other two rules are drawn on the paper between the two opening seams.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


from desk import *
from shade import diffused as projected

S=1.22
LINE=0xE2E2E4
AZURE=0x338FF1


def scale_at(t,source,target,apex=.39):
    u=spine(t,392,427,apex,2.35,3.7)
    ax,ay=source.point(27,107)
    k=source.k
    x,y,w,h=[mix(a,b,u) for a,b in zip((ax-8*k,ay-5.75*k,16*k,11.5*k),target)]
    return x,y,w,h,mix(1.9*k,29,u)


def offstage(c,t,source):
    echo=1.-smooth(t,392,402)
    if echo>.001:
        at(c,*source.point(27,107),source.k*echo)
        icon_bg(c,0x1775E8,0x55C6FB)
        c.restore()


def raised(c,points,strength,spread):
    # Six half-width lobes approximate the penumbra cast by the elevated flap.
    if strength<.005:return
    q=path(points,False)
    c.save()
    c.translate(0,spread*.62)
    for r,a in ((4.31,.011),(3.1,.024),(2.14,.043),(1.63,.045),(1.06,.049),(.66,.062)):
        c.drawPath(q,ink(0x243650,a*strength,r*spread))
    c.restore()


def lip(c,points,col,sw,lit=0,under=False):
    if lit>.001:
        up=-1 if not under else 1
        c.save()
        c.translate(0,up*(sw*.5+.94))
        stroke(c,points,WHITE,1.98,.93*lit)
        c.restore()
    stroke(c,points,col,sw)


def letter(c,t,source,target,method="register"):
    if t<392:return
    pocket=method.startswith("pocket")
    shade=.72 if method.endswith("soft") else 1
    x,y,w,h,r=scale_at(t,source,target)
    offstage(c,t,source)
    if t>=423:
        return compose(c,x,y,w,h,r,S)
    # Both sides of the top crease stay a single path until they make a rule.
    wind=spine(t,402,419,.45,2.47,2.55)
    settle=spine(t,404,422,.405,2.21,3.11)
    lift=smooth(t,394,403)*(1-smooth(t,406,418))*shade
    book=spine(t,401,419,.38,2.5,2.02)
    chrome=smooth(t,406,422)
    body=255-round(5*smooth(t,392,402))
    sheet=rgb(body,body,body)
    line1=215*S if pocket else 76*S
    a=mix(.10174*h,line1,wind)
    b=mix(.59043*h,line1,wind)
    d=mix(.63913*h,line1,wind)
    u=29*S*wind if pocket else 0
    z=.41875*w
    upper=[(u,a),(z,b),(.5*w,d),(w-z,b),(w-u,a)]
    end=215*S
    z1=mix(.028125*w,29*S,settle)
    z2=mix(.341875*w,.5001*w,settle)
    q1=mix(.9574*h,end,settle)
    q2=mix(.5087*h,end,settle)
    if pocket:
        z1+=.14*w*settle
        z2+=.08*w*settle
        q1=mix(.9574*h,h*1.48,settle)
        q2=mix(.5087*h,h*1.17,settle)
    lower=([(z1,q1),(z2,q2)],[(w-z1,q1),(w-z2,q2)])
    top_width=mix(.86*source.k,S*(.99 if pocket else 1.),book)+1.4*lift
    bottom_width=mix(.69*source.k,S*.99,book)+.88*lift
    # The ink starts in the application's original blue. Shape changes first.
    # Tint falls away only after the two edges have enough separation.
    shadow=color(sheet,0xB4C0CC,lift)
    pale=color(sheet,0xEDEFF3,lift)
    fold=color(sheet,0xD6DBE3,lift)
    edge=color(color(AZURE,0x6683A2,smooth(t,399,407)),LINE,smooth(t,405,419))
    front=color(color(0x399AF2,0x728CA4,smooth(t,399,407)),LINE,smooth(t,405,422))

    c.save()
    c.translate(x,y)
    rect(c,0,0,w,h,ink(sheet),r)
    clip(c,0,0,w,h,r)
    if lift>.002:
        # Continuous underlay between the two side wings.
        bottom=[*lower[0],*lower[1][::-1],(w,h+1),(-1,h+1)]
        g=linear((0,q2-1),(0,h),[(0,fold),(.74,pale),(1,color(sheet,WHITE,lift))])
        c.drawPath(path(bottom),g)
        for k,side in enumerate(lower):
            raised(c,side,lift*.62,1.1+8*lift)
            coords=[*side,(w*.5,h*.23),(w+1 if k else -1,-1),(w+1 if k else -1,h+1)]
            c.drawPath(path(coords),linear(side[1],side[0],[(0,shadow),(.73,fold),(1,pale)]))
    for k,side in enumerate(lower):
        lip(c,side,front,bottom_width,lift,True)
    raised(c,upper,lift,1.52+18.5*lift)
    if lift>.002:
        top=[*upper,(w+2,-1),(-2,-1)]
        stop=linear((0,-4),(0,d),[(0,pale),(.74,color(sheet,WHITE,lift)),(.95,pale),(1,color(sheet,WHITE,lift))])
        c.drawPath(path(top),stop)
    if chrome>.001:
        compose(c,0,0,w,h,r,S,chrome,base=False,rules=(7 if pocket else 6))
    lip(c,upper,edge,top_width,lift)
    c.restore()


def lip_curve(points,rounding):
    """The paper's scored joint has a small continuous radius at full scale."""
    p=skia.Path()
    p.moveTo(*points[0])
    for i,pt in enumerate(points[1:-1],1):
        a,b=points[i-1],points[i+1]
        k=min(.32,rounding/max(.1,math.dist(pt,a)))
        j=min(.32,rounding/max(.1,math.dist(pt,b)))
        p.lineTo(*(mix(x,y,k) for x,y in zip(pt,a)))
        p.quadTo(*pt,*(mix(x,y,j) for x,y in zip(pt,b)))
    p.lineTo(*points[-1])
    return p


def unfold(c,t,source,target,method="ivory"):
    if t<392:return
    x,y,w,h,r=scale_at(t,source,target)
    offstage(c,t,source)
    if t>=423:return compose(c,x,y,w,h,r,S)
    ice=method=="frost"
    z=spine(t,401.3,418,.51,2.4,2.4)
    settle=spine(t,403.5,422,.43,2.31,3.8)
    lift=smooth(t,394,403)*(1-smooth(t,405.8,417.3))
    spread=smooth(t,394,400)
    wing=lift*(1-smooth(t,406.5,412))
    tint=spine(t,401,419,.38,2.5,2.02)
    chrome=spine(t,409,422,.57,1.81,1.74)
    sheet=color(WHITE,SNOW,smooth(t,392,402))
    edge=color(0xB4C0CC if ice else 0xC6C1C3,sheet,1-wing)
    pearl=color(0xEDEFF3 if ice else 0xF5F3F0,sheet,1-lift)
    fold=color(0xD6DBE3 if ice else 0xE9E4DF,sheet,1-wing)
    shade=0x243650 if ice else 0x584143
    seam=color(color(AZURE,0x8297B1 if ice else 0x988D90,smooth(t,399,407)),LINE,smooth(t,405,419))
    front=color(color(0x399AF2,0x849BB4 if ice else 0xA49B99,smooth(t,399,408)),LINE,smooth(t,406,422))
    v=mix(.10174*h,76*S,z)
    a=mix(.59043*h,76*S,z)
    b=mix(.63913*h,76*S,z)
    u=.41875*w
    upper=[(0,v),(u,a),(.5*w,b),(w-u,a),(w,v)]
    ridge=lip_curve(upper,31*lift)
    x1=mix(.028125*w*(1-spread),29*S,settle)
    x2=mix((.341875+.045*spread)*w,.50001*w,settle)
    y1=mix((.9574+.048*spread)*h,215*S,settle)
    y2=mix((.5087-.14*spread)*h,215*S,settle)
    lower=([(x1,y1),(x2,y2)],[(w-x1,y1),(w-x2,y2)])
    top_width=mix(.86*source.k,S,tint)+.59*lift
    bottom_width=mix(.69*source.k,S*.99,tint)+.37*lift
    c.save()
    c.translate(x,y)
    rect(c,0,0,w,h,ink(sheet),r)
    clip(c,0,0,w,h,r)
    if lift>.002:
        floor=linear((0,y2),(0,h),[(0,fold),(.80,pearl),(1,color(sheet,WHITE,lift))])
        rect(c,-3,-3,w+3,h+3,floor)
        if wing>.006:
            for k,side in enumerate(lower):
                projected(c,path(side,False),wing*.61,1.4+6.1*wing,shade)
                ex=w+3 if k else -3
                coords=[*side,(w*.5,-4),(ex,-4),(ex,h+4)]
                facing=linear(side[1],side[0],[(0,edge),(.77,fold),(1,pearl)])
                c.drawPath(path(coords),facing)
    for k,side in enumerate(lower):lip(c,side,front,bottom_width,lift,True)
    projected(c,ridge,lift,1.49+15.2*lift,shade)
    if lift>.001:
        flap=skia.Path(ridge)
        flap.lineTo(w+1,-2)
        flap.lineTo(-1,-2)
        flap.close()
        stop=linear((0,-4),(0,b),[(0,pearl),(.68,color(sheet,WHITE,lift)),(.95,pearl),(1,color(sheet,WHITE,lift))])
        c.drawPath(flap,stop)
        c.save()
        c.translate(0,-top_width*.5-1.11)
        c.drawPath(ridge,ink(WHITE,lift,2.21))
        c.restore()
    if chrome>.001:
        c.saveLayerAlpha(skia.Rect.MakeLTRB(0,0,w,269),round(255*chrome))
        compose(c,0,0,w,h,r,S,1,base=False,rules=6)
        c.restore()
    c.drawPath(ridge,ink(seam,1,top_width))
    c.restore()


def demo(c,t,method):
    from commands import MAIL,ACTIVE,root_mail,open_draft
    c.clear(argb(BLACK))
    new=method in ("frost","ivory")
    if t<412:root_mail(c,t,anchor="inside" if new else method!="line")
    if t<392:return
    if new:return unfold(c,t,MAIL,ACTIVE,method)
    if method=="line":open_draft(c,t)
    else:letter(c,t,MAIL,ACTIVE,method)


if __name__=="__main__":
    from proofplates import compact
    if len(sys.argv)>1:
        compact("registered",["register","frost","ivory"],[398,401,403,405,408,411,413,416],
                demo,(0,0,W,H),228,focus=[405,411])
    else:compact("letter",["line","register","pocket"],[396,400,404,407,410,413,416,420],
            demo,(0,0,W,H),224,focus=[407])
