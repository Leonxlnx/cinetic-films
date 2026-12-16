"""The waitlist is an exact count — 1,200 contacts and 48 duplicates. One pair is seen in close-up."""
from jobs import *
from string import ascii_uppercase
def path():
    if not (A/'tasks.flt').is_file():raise RuntimeError('Build jobs.py first')
    # The focal contact and the first moving light in the field share their projected center.
    a=[]
    for f in np.arange(688.,737.251,.25):
        card=contact(f,2)
        point=card[0,:3]-220.*card[1,:3]/542.
        scale=1./(1.-point[2]/F)
        a.append([point[0]*scale,point[1]*scale,scale*26.4*(1.+.38*ss(704.,721.,f)),scale])
    with (A/'registered.flt').open('wb') as h:
        h.write(struct.pack('<III',len(a),1,4));h.write(np.array(a,dtype='<f4').tobytes())

def profiles():
    # 1,200 rows in camera order. The extra 47 are adjacent to the existing records. No
    # leftover names are drawn into the field. Exactly one match per final column.
    # A catalogue of varied example initials. The seven guests seen later are
    # already on the list here. A matched pair is the only repeat in a 11×8
    # region around the contact currently in focus.
    rng=np.random.default_rng(8149)
    cols,rows=48,25
    glyphs=[x[1] for x in contacts]
    spare="""AB AH AL AM AN AP AS AW BA BC BD BH BL BR BT BW
             CA CE CH CJ CM CP CR CT DA DB DC DK DM DP DW EB
             EH EL EM EV FA FH FK FM GA GC GH GK GN GT HB HC
             HD HK HL HR HS HW IN JA JB JC JH JK JM JS JW KA
             KH KL KM KP KW LA LB LC LH LK LR LT LW MB MC MD
             MG MH ML MR MS MT NA NB NH NS OB OC PK PM RB RS
             SA SC SG SH SK SR ST TC TH TM TR TW WB WC WL WS YH ZM""".split()
    spare=[k for k in dict.fromkeys(spare) if k not in glyphs]
    order=np.random.default_rng(30717)
    glyphs.extend(order.choice(spare,88,replace=False).tolist())
    assert len(set(glyphs))==96 and all(len(k)==2 for k in glyphs)
    # Replicas of a pair share the source index and tint.
    square=order.permutation(np.arange(8,96)).reshape(8,11)
    fixed={(10,23):0,(11,23):1,(12,23):2,(13,23):3,(14,23):4,(12,24):5,(12,22):6,(15,23):7}
    for _ in range(88):
        rng.choice(list(ascii_uppercase),2)
    def draw(c):
        for i,k in enumerate(glyphs):
            x=(i%12+.5)*64
            y=(i//12+.5)*64
            label(c,k,x,y,24.9 if i==2 else 23,547 if i==2 else 525,0xFFFFFF,.5,k=-.018 if i==2 else -.023)
    texture('initials',sample(draw,768,512,3)[:,:,3:])
    matched=rng.integers(0,rows,(cols,))
    matched[23]=12; matched[22]=13;matched[21]=11;matched[25]=12;matched[24]=10
    q=[]
    for row in range(rows):
        for col in range(cols):
            mid=col==23 and row==12
            duplicate=matched[col]==row
            badge=int(fixed.get((row,col),square[(row-8)%8,(col-18)%11]))
            hue=2 if duplicate else int(rng.choice([0,1,3,4,5,6,7]))
            if badge<8:
                hue=[0,1,2,3,4,8,7,9][badge]
                assert (badge==2)==duplicate
            phase=float(rng.random())
            key=row*cols+col
            q.append([key,badge,hue,phase])
            if duplicate and not mid:q.append([key,badge,-hue,phase])
    assert len(q)==1247 and len(set(k[0] for k in q))==1200
    assert sum(1 for k in q if k[2]<0)==47
    order=np.array(q)
    with (A/'seats.flt').open('wb') as h:
        h.write(struct.pack('<III',len(q),1,4));h.write(order.astype('<f4').tobytes())
    print('master records',len(q)-47,'additional',47,'merged earlier',1)
def masks():
    def draw(c):
        for s,x,y,n,w,k in [('48 duplicates removed',448,70,78,474,-.019),
                              ('1,200 guests',448,225,122,490,-.021)]:
            v=write(c,s,x,y,n,w,k,INTER,i=0xFFFFFF)
            print(s,v.ink)
    z=sample(draw,896,332,3)
    d=sdf(z[:,:,3],3,.68)
    d=cv.resize(d,(1792,664),interpolation=cv.INTER_AREA)
    texture('result',pack_dist(d/24))
if __name__=='__main__':path();profiles();masks()
