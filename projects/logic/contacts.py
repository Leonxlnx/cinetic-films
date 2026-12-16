"""Selected native, non-adjacent design witnesses, never a playback export."""
from exposure import *
from PIL import Image,ImageDraw,ImageFont
import time
from geometry import *
import sleeve,rider
def angles():
    guard.budget(D,10)
    joints=[];slips=[]
    for t in range(1657,2441):
        p=rider.motion(t)
        for j in (0,1):
            a=p.arms[j]; l=p.legs[j]
            joints.append([dist(a.shoulder,a.wrist),dist(l.hip,l.ankle),dist(a.elbow,a.wrist),dist(l.knee,l.ankle),p.head[1]-163])
        if t>=2150:
            x,y,a,cx,cy=sleeve.crest(t)
            for s in (-1,1):
                q=(x+s*sleeve.SEP*cos(a),y+s*sleeve.SEP*sin(a))
                slips.append(abs(dist(q,(cx,cy))-sleeve.BR-sleeve.TYRE_Z))
    a=np.array(joints)
    print('ranges mm',a.min(axis=0),a.max(axis=0),'max tyre gap',max(slips))
    assert np.max(abs(a[:,2:4]-[306.,437.]))<.01 and max(slips)<.001
def cropgrid(name,rows,func=film,compare=False):
    guard.budget(D,10)
    lens=Lens(1920)
    tw,th=460,258
    ncol=4
    nrow=ceil(len(rows)*(2 if compare else 1)/ncol)
    board=Image.new('RGB',(ncol*tw,nrow*(th+21)),(27,30,39))
    draw=ImageDraw.Draw(board)
    font=ImageFont.truetype(str(CACHE/'F490.ttf'),15)
    p=0
    for f,x,y in rows:
        t=time.perf_counter()
        x0=min(1920-tw,max(0,int(x-tw*.5)))
        y0=min(1080-th,max(0,int(y-th*.5)))
        for quality in (['rough','master']if compare else ['master']):
            lens.quality=quality
            arr=lens.draw(f,func)
            assert np.min(arr[:,:,3])>=254
            pic=Image.fromarray(np.ascontiguousarray(arr[y0:y0+th,x0:x0+tw,2::-1]))
            xx=p%ncol*tw;yy=p//ncol*(th+21)
            board.paste(pic,(xx,yy))
            draw.text((xx+4,yy+th+1),f'{f}   {quality}   {x0+tw//2}, {y0+th//2}',fill='#dcdce1',font=font)
            p+=1
        print(f'{f}  {len(shutter(f))} states  {time.perf_counter()-t:.4f}s',flush=True)
    board.save(OUT/(name+'.png'))
def proof():
    angles()
    cropgrid('shutter',[(26,1422,497),(55,969,278),(97,994,535),(144,1057,429),
        (169,868,545),(206,712,600),(456,1010,394),(597,824,520),
        (621,951,535),(670,704,298),(999,417,571),(1223,1301,492)],compare=True)
    cropgrid('registration',[(1267,1053,538),(1315,1075,563),(1397,1284,382),(1571,883,520),
        (1695,1244,521),(1891,1079,671),(1956,1400,875),(1988,1062,448),
        (2033,1145,386),(2150,671,903),(2302,949,496),(2449,894,614),
        (2473,1375,669),(2479,1441,488),(2537,965,243),(2598,957,540)])
    end=Lens().draw(2598)
    d=np.abs(end[:,:,:3].astype('int16')-np.int16(end[0,0,:3]))
    ys,xs=np.where(np.max(d,axis=2)>32)
    print('final ink box',xs.min(),ys.min(),xs.max()+1,ys.max()+1,'center',
        (1+xs.min()+xs.max())*.5,(1+ys.min()+ys.max())*.5)
def lacquer():
    cropgrid('coating',[(0,225,886),(28,1371,420),(55,969,278),(169,868,545),
        (206,712,600),(999,417,571),(1223,1301,492),(2477,1374,539),
        (2481,1413,463),(2487,1428,482),(2537,965,243),(2542,934,578)])
if __name__=='__main__':lacquer() if 'coating' in sys.argv else proof()
