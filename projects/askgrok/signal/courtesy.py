"""The approval and the second turn in the conversation.
Text is drawn at six samples per point, using shaped runs for layout and input.
The two pointer states have identical hotspots.
"""
from studio import *
from desktop import sample
from docket import DARK, text, box, shape, assemble
REVISION="Make the button blue."
REQUEST="What would you like to change?"
CONFIRM="Scheduled for Thursday at 9 AM ET."
STATUS="Sent to 1,200 guests."
def request(c):
    bg,side,field,fg,shade,muted,action,inverse=DARK
    # 224 x 124 approval surface. Separate actions for independent hit testing.
    text(c,"Needs your OK",14,20,12,409,shade,k=-.005)
    text(c,"Demo Day invitation",14,42,14,512,fg)
    text(c,"Waitlist · Thursday, 9:00 AM ET",14,61,13,418,0xadadaf,k=-.005)
    text(c,"Schedule it",59.75,96,13,492,inverse,.5,k=-.005)
    text(c,"Edit first",150.5,96,13,495,fg,.5,k=-.005)
    text(c,REQUEST,154,144,14,422,fg,.5)
    text(c,REVISION,16,180,14,421,fg)
    text(c,REVISION,154,216,14,421,inverse,.5)
    text(c,CONFIRM,154,252,14,422,fg,.5)
    text(c,"Thursday, 9:00 AM",154,288,12,432,shade,.5,k=-.005)
    text(c,STATUS,154,324,14,422,fg,.5)
    text(c,"Scheduled · Thu, 9 AM",64,360,13,408,shade,k=-.00586)
    text(c,"1,200 invites sent",64,396,13,408,shade,k=-.00586)
    text(c,"9:44 AM",154,432,12,432,shade,.5,k=-.005)
    text(c,"Preparing invitations",154,468,14,422,shade,.5)
    text(c,"I’ve changed the button to blue.",154,504,14,422,fg,.5)
    text(c,"Thursday, 8:59 AM",154,540,12,432,shade,.5,k=-.005)
    for s,n,w in [('Needs your OK',12,409),('Schedule it',13,492),('Edit first',13,495),('Waitlist · Thursday, 9:00 AM ET',13,418),(REVISION,14,421),(REQUEST,14,422),(CONFIRM,14,422),(STATUS,14,422)]:
        print(s,'width',round(box(s,n,w,-.005 if n!=14 else -.01071),3))
def arrow(c):
    p=sk.Path()
    p.moveTo(6.,4.);p.lineTo(6.,20.51);p.lineTo(9.87,16.79)
    p.lineTo(12.81,23.24);p.lineTo(16.18,21.70);p.lineTo(13.27,15.38);p.lineTo(18.87,15.38)
    p.close()
    with save(c):
        c.translate(0,1.2)
        c.drawPath(p,ink(0,.66,blur=1.6))
    c.drawPath(p,ink(0xffffff,1.,2.32))
    c.drawPath(p,ink(0x020202))
def typing():
    a=shape(REVISION,14,421,-.01071)
    chars=a.clusters
    rng=np.random.default_rng(59172)
    t=1608.
    marks=[1608.,1609.,1610.3,1611.7,1615.,1616.6,1617.8,1620.4,
           1622.2,1623.3,1624.5,1625.7,1626.8,1630.3,1631.2,1632.4,1633.8,1635.4]
    assert len(chars)==len(marks),len(chars)
    print('timing',[(c.text,t) for c,t in zip(chars,marks)])
    entries=[]
    for f in np.arange(1590,1680,.25):
        i=np.searchsorted(marks,f,side='right')-1
        if i<0:k=0.;caret=0.
        else:
            c=chars[i]
            k=c.ink[2]+.334 if i==len(chars)-1 else (c.ink[2]+chars[i+1].ink[0])*.5
            caret=max(k,c.ink[2]+1.11)
        entries.append((k,caret,0.,0.))
    with (A/'revision.flt').open('wb') as h:
        h.write(struct.pack('<III',len(entries),1,4));h.write(np.asarray(entries,dtype='<f4').tobytes())
    (D/'revision.json').write_text(json.dumps(marks,indent=2))
if __name__=='__main__':
    typing()
    texture('courtesy',sample(request,308,576,7))
    texture('finder',sample(arrow,26,32,14))
    if 'base' in sys.argv:assemble(DARK)
