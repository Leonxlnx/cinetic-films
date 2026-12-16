"""Readable front plates and their projected colored edges, measured separately."""
from tracking import Test
from lift import *
def read_gap(a,b,ratio):
    if not(a.any() and b.any()):return None
    d=cv.distanceTransform(np.uint8(~a),cv.DIST_L2,5)
    return round(max(.0,float(d[b].min())-1.)*ratio,2)
def compare(keys=range(141,178),pick=(145,149,152,156,159,162,165,168),styles=(0,1,2,3),width=864,tag='tip-grid'):
    lens=Device(width)
    scene=Lift(lens)
    real=scene.summit
    test=Test()
    w=360;h=202
    board=Image.new('RGB',(len(styles)*(w+4)-4,len(pick)*(h+21)),(9,12,16));pen=ImageDraw.Draw(board)
    report={}
    for i,style in enumerate(styles):
        scene.tracking=style
        scene.summit=test
        rows=[]
        for k in keys:
            budget(ROOT)
            row=dict(frame=k+960)
            for flag,what in [(1,'edge'),(2,'face')]:
                lens.begin()
                send(scene.type.p,proofFlags=flag)
                scene.open(k/60.,k/60.,design=3)
                seen=np.frombuffer(lens.plate.read(components=3),'u1').reshape(lens.height,lens.width,3)
                colored=seen>127
                mono=np.all(colored,axis=2)
                a,b,c=np.moveaxis(colored&~mono[:,:,None],-1,0)
                row[what]=dict(sk=read_gap(a,b,w/lens.width),ky=read_gap(b,c,w/lens.width))
            rows.append(row)
        code='ABCDEFGHI'[style]
        report[code]=rows
        print(code,[(row['frame'],row['edge']['sk'],row['edge']['ky'],row['face']['sk'],row['face']['ky']) for row in rows if row['frame']-960 in pick],flush=True)
        scene.summit=real
        send(scene.type.p,proofFlags=0)
        for j,k in enumerate(pick):
            budget(ROOT)
            p=lens.output(lambda t,tm:scene.open(t,tm,design=3),k/60.,3)
            x=i*(w+4);y=j*(h+21)
            board.paste(Image.fromarray(cv.resize(p,(w,h),interpolation=cv.INTER_AREA)),(x,y))
            rec=rows[k-keys[0]]
            pen.text((x+3,y+h+2),f"{code}     {k+960}     SK {rec['edge']['sk']}    KY {rec['edge']['ky']}",(171,201,222))
    out=ROOT/'research'
    (out/(tag+'.json')).write_text(json.dumps(report,indent=2),'utf8')
    board.save(out/(tag+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':compare()
