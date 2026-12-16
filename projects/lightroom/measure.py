"""Time representative samples and compare hard-to-render native edges."""
from projection import *
import subprocess as sp
SCENES=[
('shutter',0,144,(0,17,68,124)),
('release',144,236,(150,163,193,217)),
('question',236,382,(291,345,356,370)),
('controls',382,877,(420,556,700,745,835,865)),
('negative',877,1011,(884,935,978,998)),
('headline',1011,1161,(1068,1116,1124,1152)),
('color',1161,1326,(1179,1194,1229,1254,1282,1303)),
('instrument',1326,1470,(1355,1389,1441)),
('second',1470,1800,(1505,1547,1599,1644,1696,1743,1789)),
('numeral',1800,1974,(1810,1846,1872,1911,1956)),
('water',1974,2163,(1987,2012,2055,2093,2121,2156)),
('print',2163,2400,(2170,2228,2264,2304,2368)),
('signature',2400,2640,(2411,2420,2450,2491,2555,2639))]
CROPS={0:(1240,543),217:(417,405),356:(576,548),556:(1464,231),700:(1179,405),935:(1346,394),1068:(638,443),
       1116:(612,398),1229:(1193,458),1303:(1404,512),1644:(754,477),1911:(1197,429),2055:(965,615),
       2093:(1065,505),2121:(1184,196),2228:(509,159),2420:(982,428),2555:(937,434)}
PHONE=[0,217,356,935,1068,1116,1179,1229,1303,1911,2055,2093,2121,2156,2228,2420,2555]
FOLDER=ROOT/'research'/'measure'
def run(scale,samples=6,veil=1.):
    folder=FOLDER/str(int(scale*100));folder.mkdir(exist_ok=True,parents=True)
    scene=Native(scale=scale,veil=veil)
    print('Gate',scene.lens.size,'output',scene.lens.gate,report(ROOT),flush=True)
    camera=scene.lens
    for k in (0,145,1116,1229,1547,1911,2093,2228,2420):
        budget(ROOT)
        p=scene.frame(k,2)
    rows=[]
    for shot,a,b,keys in SCENES:
        seconds=[]
        for k in keys:
            budget(ROOT)
            t=time.monotonic()
            p=scene.frame(k,samples)
            seconds.append(time.monotonic()-t)
            if k in CROPS:
                x,y=CROPS[k]
                Image.fromarray(p[y-93:y+93,x-225:x+225]).save(folder/f'crop-{k}.png')
            if k in PHONE:
                Image.fromarray(cv.resize(p,(384,216),interpolation=cv.INTER_AREA)).save(folder/f'small-{k}.png')
        sec=round(np.mean(seconds)*(b-a),2)
        print(shot,'sample fps',round(1./np.mean(seconds),3),'projected',sec,flush=True)
        rows.append(dict(name=shot,start=a,stop=b,keys=keys,seconds=seconds,projection=sec))
    estimate=sum(row['projection'] for row in rows)
    print('Total estimate',estimate,'seconds',report(ROOT),flush=True)
    (folder/'record.json').write_text(json.dumps(dict(gate=scene.lens.size,samples=samples,scenes=rows,total=estimate),indent=2),'utf8')
def assemble(scales=(100,150,200)):
    for label,keys,w,h in [('crop',list(CROPS),450,186),('small',PHONE,384,216)]:
        for i in range(0,len(keys),6):
            row=keys[i:i+6]
            board=Image.new('RGB',(len(scales)*(w+4)-4,len(row)*(h+21)),(9,12,16));pen=ImageDraw.Draw(board)
            for x,scale in enumerate(scales):
                for y,k in enumerate(row):
                    a=Image.open(FOLDER/str(scale)/f'{label}-{k}.png')
                    u=x*(w+4);v=y*(h+21)
                    board.paste(a,(u,v));pen.text((u+3,v+h+2),f'{scale}%     {k}',(154,180,213))
            board.save(FOLDER/f'{label}-{i//6}.jpg',quality=97,subsampling=0)
if __name__=='__main__':
    if len(sys.argv)>1:run(float(sys.argv[1]))
    else:
        for s in [1.,1.5,2.]:
            budget(ROOT)
            sp.run([sys.executable,str(ROOT/'measure.py'),str(s)],check=True)
        assemble()
