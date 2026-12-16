"""Verify the three literal test values and the moving pitch in their illustration."""
from proofs import *
from bounds import *
import numpy as np
from scope import y709

AUDIO=frequency_table()[0].astype('f8')
N=len(AUDIO)
COLUMNS=np.arange(N,dtype='f8')
X_SENSE=(COLUMNS+.5)/N
PICKS=((1410,1408,451),(1419,1306,456),(1637,1378,476),(1643,754,410))
SHUTTERS=((.34,1),(.239,7),(.327,11),(.441,15))

def bounds_of_signed(t):
    fold,cx,cy,width,h=collapse(t)
    progress=clamp(candidate(t))
    impact=crest(1465.,1472.,1488.,t)+crest(1598.,1604.,1622.,t)
    centre_stop=crest(1537.,1543.,1558.,t)
    grow=2810.*wind(1401.,1449.,t,.425,2.47)
    distance=(X_SENSE-progress)*width
    pp=AUDIO[:,:2].copy()
    press=1.+test_grip(t)*(.073+.17*impact+.126*centre_stop)*np.exp2(-(distance/91.)**2)
    op=np.clip((grow-abs(distance))/412.,0.,1.)
    op=op*op*(3.-2.*op)
    power=op+np.sin(op*pi)*.14
    pp*=np.expand_dims(158.*(1.-fold)*press*power,axis=1)
    ordinary=cy+.032258*h
    if t<1436.:
        values,join=enter_dash(t)
        phase,period,w,line=values
        meet,dy=join
        ordinary+=dy*(1.-meet)
        pp+=np.expand_dims(.5*line*(1.-op),axis=1)
        pitch=lerp(period,6.*width/N,meet)
        step=lerp(w/6.,width/N,meet)
        x=cx-.5*width+phase*(1.-meet)+np.floor(COLUMNS/6.)*pitch+(np.mod(COLUMNS,6.)+.5)*step
    else:
        x=cx+(X_SENSE-.5)*width
    return np.stack((x,ordinary-pp[:,0],ordinary+pp[:,1]),axis=1)

def plot(tag):
    data=[]
    for f in np.arange(1398.,1656.,.25):
        state=bounds_of_signed(f)
        lower=bounds_of_signed(f-.125)
        higher=bounds_of_signed(f+.125)
        dx,up,down=(higher-lower).T/.25
        horizontal=abs(dx)
        vertical=np.maximum(abs(up),abs(down))
        peak=np.hypot(horizontal,vertical)
        seen=state[:,0]<W
        v=np.where(seen,peak,.0)
        index=int(v.argmax())
        # The printed line height is deliberately overestimated here to allow
        # for subpixel expansion and the actual check mark.
        visible=[]
        bottom=max(state[seen,2])
        for i in range(3):
            alpha=ramp(CASE_TIMES[i]-.5,CASE_TIMES[i]+8.,f)
            if alpha<.1:continue
            visible.append(row_placement(f,i)[1])
        safe=min(visible)-bottom-28. if visible else 999.
        space=min(np.diff(visible),default=999.)-50.
        data.append((f,np.max(horizontal[seen]),np.max(vertical[seen]),index,v[index],bottom,safe,space))
    data=np.asarray(data)
    np.savetxt('test/'+tag+'.csv',data,delimiter=',',fmt='%.5f',
        header='f,xmax,ymax,index,speed,bottom,receipt,between')
    for lo,hi in ((1398.,1443.),(1443.,1624.),(1624.,1656.)):
        rows=data[(data[:,0]>=lo)&(data[:,0]<hi)]
        row=rows[rows[:,4].argmax()]
        print('from',lo,'fastest',row.round(2).tolist(),'min receipt gap',rows[:,6].min().round(1),
              'row gap',rows[:,7].min().round(1))
    # These are the exact 720-unit test inputs of the JavaScript fixture.
    for i,(drop,position) in enumerate(((44,0.),(440,.5),(836,1.))):
        assert clamp((drop-80.)/720.)==position
        end=(1483,1543,1613)[i]
        print('test',i,CASE[i],CASE_TIMES[i],round(candidate(CASE_TIMES[i]),6),end,candidate(end))
        assert abs(candidate(end)-(drop-80.)/720.)<1.e-6
        assert clamp(candidate(CASE_TIMES[i]))==position
        assert abs(clamp(candidate(CASE_TIMES[i]-1.))-position)>.00001

def views(tag):
    c=Canvas(W)
    a=Spectrum(c)
    crops=[]
    whole=[]
    readings=[]
    for f,x,y in PICKS:
        guard.budget(ROOT,10)
        for setting in SHUTTERS:
            c.start(f)
            probes(c,a,f,study=setting)
            pic=c.image()
            piece=pic.crop((x-169,y-96,x+169,y+96))
            crops.append(piece)
            whole.append(pic.resize((352,198),Image.Resampling.LANCZOS))
            signal=y709(np.asarray(piece)).astype('f4')
            detail=np.mean(abs(np.diff(signal,n=2,axis=1)))
            edges=np.mean(abs(np.diff(signal,axis=0)))
            readings.append(dict(f=f,span=setting[0],n=setting[1],second=round(float(detail),2),
                                  edges=round(float(edges),2),mean=round(float(signal.mean()),1)))
    make_grid(crops,4).save('proof/'+tag+'-crop.png',compress_level=2)
    make_grid(whole,4).save('proof/'+tag+'-wide.png',compress_level=2)
    exportjson('test/'+tag+'.json',readings)
    c.gpu()
    c.release()

if __name__=='__main__':
    plot(sys.argv[1])
    if 'dry' not in sys.argv:views(sys.argv[1])

