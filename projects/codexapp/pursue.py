"""Follow the closing word of the invitation into the real hit box."""
from gate import *
import optics,live
DRIFT=source('live_seek.test')
SWEEP=source('live_focus.test')
RIGS=[(.0,.0,.0),(104.,39.,.86),(159.,61.,1.24)]
def adapted():
    p=source('study/seek-start.test')
    a=p.index('def enter(scene,')
    b=p.index('    a=coast(f,1081.,1107.)',a)
    c=p.index('    ink=active(f,1100.',b)
    q=p[:a]+DRIFT+'\n'+p[a:b]+p[c:]
    q=q.replace('    fringe=active(f,1093.', '    x,y,z=seek(f,x,y)\n    fringe=active(f,1093.')
    q=q.replace('        scene.near((*sharp,533.,714.),fringe,64.,147.,rad=18.,fog=.59,wash=.09)',
        '''        ride=TRACE[2]*smooth(f,1112.,1155.)*(1.-smooth(f,1162.,1179.))
        scene.optics(2,(*sharp,533.,714.),(64.,147.,.0,.0),
                     (18.*fringe,.0,.59*fringe,.09*fringe),(x,y,ride,.0))''')
    q=q.replace('q.pointer(x,y,mix(83.,76.,a))','q.pointer(x,y,z)')
    return q
def measure(cm):
    out=[]
    for rig in RIGS:
        live.TRACE=rig
        p=[]
        for t in range(1108,1184):
            x,y,z=live.seek(t,0.,0.)
            center=point(view_at(t,0),MX,MY)
            safe=center[0]-236.*view_at(t,0)[2]-x
            p.append((t,x,y,safe))
        js=np.asarray(p)
        speed=np.diff(js[:,1])
        title_gap=(js[(js[:,0]>=1110)&(js[:,0]<=1164),2]-582.).min()
        stay=float(speed.min())
        print(rig,'clearance',round(title_gap,1),'px, backtrack',round(stay,3),'px, pre-hover gap',round(js[:,3].min(),3))
        out.append(dict(rig=rig,worst=float(title_gap),minspeed=stay,trace=p))
    save(SEE/'follow-gap.json',out)
def run():
    cm=Camera(FORMATS['preview'])
    p=adapted()
    exec(p[p.index('TRACE='):p.index('def sweep(')],vars(live))
    cm.compile('optics',optics.OPTICS.replace('        float defocus=blur*(1.-focus);',SWEEP+'\n        float defocus=blur*(1.-focus);'))
    measure(cm)
    fs=(1128,1146,1157,1164,1171,1178)
    w=354;h=199
    sheet=Image.new('RGB',(3*w,(h+17)*len(fs)),'#20202a')
    note=ImageDraw.Draw(sheet)
    for i,rig in enumerate(RIGS):
        live.TRACE=rig
        for j,f in enumerate(fs):
            room()
            img=cm.picture(f).resize((w,h),Image.Resampling.LANCZOS)
            sheet.paste(img,(i*w,j*(h+17)))
            note.text((i*w+6,j*(h+17)+h+2),f'F{f}   {i}',font=font(11))
    cm.finish()
    sheet.save(V/'pursue.jpg',quality=97,subsampling=0)
if __name__=='__main__':run()
