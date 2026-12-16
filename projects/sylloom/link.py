"""Teach the two contrasting attacks. The phrase owns the instrument,
and then the instrument tells the next word when it can speak."""
from editor import *
from sentence import *
from song import first_bar
from firstline import opening

def word_pose(source,dest,t):
    old=source.computeTightBounds()
    new=dest.computeTightBounds()
    g=u(t,427,466)
    cx=lerp(old.centerX(),new.centerX(),g)
    cy=lerp(old.centerY(),new.centerY(),g)-31*sin(pi*g)
    w=lerp(old.width(),new.width(),g)
    return cx,cy,w

def folded_face(path,seam,anchor,projection,depth):
    # The planes share a horizontal hinge. Its projected y remains fixed
    # for every point on the edge. Perspective foreshortens the far side.
    tr=sk.Matrix.MakeAll(1,0,0,
       0,projection+seam*depth,seam*(1-anchor*depth)-projection*anchor,
       0,depth,1-anchor*depth)
    out=sk.Path()
    path.transform(tr,out)
    return out

def selected_fold(source,dest,t):
    x,y,width=word_pose(source,dest,t)
    a=width/source.computeTightBounds().width()
    b=width/dest.computeTightBounds().width()
    p=tx(place(source),0,0,a)
    r=tx(place(dest),0,0,b)
    progress=u(t,433,451)
    angle=.5*pi*progress
    # Two letter surfaces rotate on one beat. Keep the four corners
    # around the same piece of work even at the crest of the fold.
    old_h=p.computeTightBounds().height()
    new_h=r.computeTightBounds().height()
    lens=616.
    c=cos(angle);s=sin(angle)
    rise=c*old_h/(1+old_h*s/lens)
    fall=s*new_h/(1+new_h*c/lens)
    gap=6.5*sin(2*angle)
    middle=.5*(rise-fall)
    top=middle-gap*.5
    bottom=middle+gap*.5
    old=None if rise<.6 else folded_face(p,top,old_h*.5,c,-s/lens)
    new=None if fall<.6 else folded_face(r,bottom,-new_h*.5,s,c/lens)
    guide=square(-width/2,top-rise,width/2,bottom+fall)
    return x,y,old,new,guide,progress,top,bottom

def turn_to_play(c,source,dest,t):
    x,y,old,new,frame,turn,top,bottom=selected_fold(source,dest,t)
    with local(c,x,y):
        if old is not None:
            shade=blend(INK,PURPLE,u(turn,.18,.81))
            paint(c,old,shade,u(top-frame.computeTightBounds().top(),0,7))
        if new is not None:
            shade=blend(PURPLE,INK,u(turn,.44,1))
            paint(c,new,shade,u(frame.computeTightBounds().bottom()-bottom,0,7))
        hovering(c,frame,'Kick',accent=blend(LILAC_INK,PURPLE,u(t,434,455)))

def let_go(c,path,index,t):
    # The unselected ink folds toward its own baseline. This shares the
    # hinge of the marked word and leaves no clipped parts of a letter.
    delay=1.5 if abs(index-2)==1 else 0
    q=u(t,425+delay,437+delay)
    if q>.98:return
    if index==5 and t<427:
        kick(c,path,t,413,INK,LILAC_INK,.9,True)
        return
    z=path.computeTightBounds()
    h=z.height()
    angle=.5*pi*q
    seam=.5*h-11*q
    recede=folded_face(place(path),seam,.5*h,cos(angle),-sin(angle)/620)
    x=z.centerX()+(index-2)*15*q
    color_gain=clamp(.78*q+(.37*(1-q) if index==5 else 0))
    with local(c,x,z.centerY()):
        paint(c,recede,blend(INK,LILAC_INK,color_gain),1-u(q,.21,.97))

def line_one(c,t):
    ph=phrase('Cue one word on the kick',132,471,-.036)
    ox,oy=ph.origin()
    if t<426:
        with local(c,ox,oy):
            for i,a in enumerate(ph.am):
                if i==5:
                    if t<=355:breath(c,a.path,t,357,LILAC_INK,INK,4)
                    else:kick(c,a.path,t,356 if t<388 else 413,INK,LILAC_INK,.9,True)
                else:
                    breath(c,a.path,t,[355,356,357,357,358][i],INK,LILAC_INK,(4,1,4,1,4)[i])
            if t>371:
                q=tx(ph.am[2].path)
                hovering(c,q,'Kick',u(t,373,389),0,LILAC_INK)
        return
    # Hand off the chosen word into the first actual selection.
    p=words()[0]
    for i,a in enumerate(ph.am):
        x0=tx(a.path,ox,oy)
        if i==2:
            turn_to_play(c,x0,p,t)
        else:
            let_go(c,x0,i,t)

def rising_editor(c,t):
    # The horizontal score emerges from the bass stroke.
    y=tween(t,426,464,510,0)
    top=tween(t,429,462,-165,0)
    wash(c,blend(LILAC,LIGHTBG,u(t,434,455)))
    with local(c,0,top):header(c)
    with local(c,0,y):score(c,grid(t),fade=u(t,435,463),advance=u(t,441,467))
    line_one(c,t)
    if t>442:
        ph=phrase('Cue one word on the kick',132,471,-.036)
        src=tx(ph.am[2].path,*ph.origin())
        cx,cy,w=word_pose(src,words()[0],t)
        goal=words()[0].computeTightBounds()
        with local(c,cx+.5*w-goal.right(),cy-goal.centerY()):
            for i,k in ((1,459),(2,464)):
                # Bring both whole words into the selection from their
                # natural side. The final n never precedes "again".
                breath(c,words()[i],t,k,INK,PURPLE,1 if i==1 else 4)

def target(c,i,tag,k,t,a=1,h=505):
    path=words()[i]
    named_target(c,path,tag,u(t,k-11,k+3),h,beat(t,k,4,8),a)

def assignment(c,t,k,tag,idx,fromq,pulse=1):
    if not k-32<t<k+19:return
    packet_y=796 if tag=='Kick'else 942
    c0=LILAC if tag=='Kick'else YOLK
    c1=PURPLE if tag=='Kick'else HONEY
    p=words()[idx]
    # The target can still be settling when the cable catches it.
    # Aim for the instantaneous center of the actual tag.
    claim,rise,s,ly=slot_motion(t)
    x=960+(p.computeTightBounds().centerX()-960)*s
    y=ly+(505-349-12*rise)*s
    x0=timeline_x(fromq)+8.4
    p0=curve((x0,packet_y),(x0+180,packet_y,x-92,y+132,x,y))
    v=u(t,k-28,k-3)
    tail=u(t,k-8,k+14)
    sw=beat(t,k-5,16,19)
    if v>tail:
        a=arcseg(p0,tail,v)
        line(c,a,blend(c0,c1,.2),11.5*sw+2,.77*pulse)
        line(c,a,c0,6.8*sw+1,.91*pulse)
        d=sk.PathMeasure(p0,False)
        z,tan=d.getPosTan(d.getLength()*v)
        dot(c,z.x(),z.y(),5+6*sw,c1)
    if v>0 and tail<1:
        # The pressure envelope tightens into the same mark that remains
        # on the attached tag. No pointer is necessary to follow it.
        q=u(t,k-23,k-2)
        d=sk.PathMeasure(p0,False);z,tan=d.getPosTan(d.getLength()*q)
        with local(c,z.x(),z.y(),1,1,lerp(-8,-34,hop(q,0,1))):
            a=plateau(t,k-23,k-18,k-8,k-3)
            if a>.001:voice(c,tag,-24,0,blend(c0,c1,q),.67-.4*q,a,1.1)

def slot_motion(t):
    # Clear the line before the first "the" enters. Release the space
    # only when the last word has started its own departure.
    claim=plateau(t,540,561,655,672)
    rise=plateau(t,542,562,655,672)
    return claim,rise,1-.45*claim,349-95*rise

def spoken(c,t):
    claim,rise,s,ly=slot_motion(t)
    q=grid(t)
    paths=words()
    with local(c,960,ly,s):
        c.translate(-960,-349)
        for i,p in enumerate(paths):
            if i==0:
                k=528 if t<569 else f(round(q/2)*2)
                if t>=509:selected(c,p,t if claim<.5 else -999,'Kick',k)
                else:paint(c,p,INK)
            if i==1:
                k=f(round((q-1)/2)*2+1)
                if t>=661:selected(c,p,t,'Clap',k)
                else:paint(c,p,INK)
            if i==2:paint(c,p,INK)
        # Match the corners of the visible selection, never a nominal type box.
        hs=1-u(t,530,545)
        if hs>.001:hovering(c,paths[0],'Kick',hs)
        hs=plateau(t,605,627,693,705)
        if hs>.001:hovering(c,paths[1],'Clap',hs)

def source_tag(c,t,i):
    claim,rise,s,ly=slot_motion(t)
    with local(c,960,ly,s):
        c.translate(-960,-349-12*rise)
        target(c,i,('Kick','Clap')[i],(500,672)[i],t)

def suggestion(c,t):
    if t>552 and t<669:
        ph=phrase('and the next on the clap.',114,468,-.032)
        with local(c,*ph.origin(x=960,y=463)):
            for i,a in enumerate(ph.am):
                j=(567,571,573,575,576,578)[i]
                color=HONEY if i==5 else INK
                if t<643:
                    if i==5 and t>583:
                        clap(c,a.path,t,615,HONEY,INK,.74)
                    else:
                        breath(c,a.path,t,j,color,HONEY,[1,4,1,4,1,4][i])
                else:
                    # Even its last visible descender stays well above
                    # the score as the assignment gets the space back.
                    leave=u(t,647+.75*i,661+.75*i)
                    mod(c,a.path,(i-2.5)*43*leave,47*leave,
                        1-.03*leave,1-.4*leave,col=color,alpha=1-u(leave,0,.92))

def board_voices(c,t):
    wash(c,LIGHTBG)
    header(c)
    q=grid(t)
    score(c,q,one=u(t,486,505),two=u(t,658,674))
    if t<536:assignment(c,t,500,'Kick',0,0)
    if t>640:assignment(c,t,672,'Clap',1,3)
    spoken(c,t)
    source_tag(c,t,0)
    source_tag(c,t,1)
    suggestion(c,t)

def behind_wave(c,t):
    # The band carrying "beat" is also the aperture through which the
    # first playable ink becomes visible. Expose both ribbons and type
    # together so the strokes cannot appear detached from their letters.
    edge=opening(c,t)
    alpha=u(t,231,234.6)
    if alpha<.003:return
    with mask(c,edge):
        if alpha<.998:
            c.saveLayerAlpha(sk.Rect.MakeLTRB(350,-8,1580,1088),round(alpha*255))
            try:first_bar(c,t)
            finally:c.restore()
        else:first_bar(c,t)

def build(c,t):
    if t<231:opening(c,t)
    elif t<240:behind_wave(c,t)
    elif t<351:
        wash(c,INK)
        first_bar(c,t)
        if t>=349:line_one(c,t)
    elif t<426:
        wash(c,LILAC)
        line_one(c,t)
    elif t<468:rising_editor(c,t)
    elif t<805:board_voices(c,t)
if __name__=='__main__':still(lambda c:build(c,int(sys.argv[1])),f'link-{sys.argv[1]}.png')
