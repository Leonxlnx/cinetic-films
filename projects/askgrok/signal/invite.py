"""The designed email and the variable data. Text is laid out once using the live font.
Greet each contact with the actual first name from the rows in jobs.py."""
from studio import *
from jobs import contacts
from desktop import sample,label
def masks():
    fontSize=73
    h=10*118
    store=[]
    prints=[]
    def draw(c):
        def put(s,x,y,n,w,k):
            a=write(c,s,x,y,n,w,k,INTER,i=0xffffff)
            lw=a.ink[2]-a.ink[0]
            print(s,[round(x,3) for x in a.ink])
            return a
        u='You’re invited'
        base=put(u,376,59,fontSize,501,-.018)
        stop=base.ink[2]
        for j,(s,ab,tone) in enumerate(contacts):
            line=', '+s.split(' ')[0]
            full=place(u+line,0,0,fontSize,501,-.018)
            glyph=next(v for v in full.clusters if v.text==',')
            y=(j+1.5)*118
            w=put(line,174,y,fontSize,501,-.018)
            mark=put(ab,352,y,27,531,-.017)
            name=put(s,543,y,36,487,-.012)
            assert w.ink[0]>7 and w.ink[2]<320 and name.ink[0]>395 and name.ink[2]<690
            # The comma and the forename travel as complete ink on the original baseline.
            tagwidth=(w.ink[2]-w.ink[0])/2.
            length=full.ink[2]
            suffixStart=glyph.ink[0]
            delta=glyph.ink[0]-full.ink[0]-2.*(stop-376.)
            assert abs(length-suffixStart-2.*tagwidth)<1.
            prints.append([tagwidth,base.baseline-59.-w.baseline+y,delta,length])
            store.append([*np.divide(rgb(tone),255.),.5*(name.ink[2]-name.ink[0])])
        s=put('Save my spot',188,h-59,39,513,-.016)
        put('To',476,h-59,34,446,-.008)
        put('1,200',616,h-59,43,500,-.013)
        prints.append([stop-376.,base.baseline-59.,s.ink[2]-188.,.0])
    x=sample(draw,752,h,3)
    d=np.empty((2*h,1504,2),'uint8')
    for j in range(10):
        m=sdf(x[354*j:354*(j+1),:,3],3,.67)
        d[236*j:236*(j+1)]=pack_dist(cv.resize(m,(1504,236),interpolation=cv.INTER_AREA)/16.)
    nameData=np.asarray([prints,store+[[0,0,0,0]]],'<f4')
    print(np.round(nameData,3))
    with (A/'greeting.flt').open('wb') as o:
        o.write(struct.pack('<III',9,2,4));o.write(nameData.tobytes())
    texture('invite',d)
if __name__=='__main__':masks()
