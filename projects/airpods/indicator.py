"""Read the actual case indicator and its projection in the decoded seating test."""
from cut import *
from PIL import ImageDraw
import json

FRAMES=(2277,2307,2311,2324,2326,2332,2341,2342,2345,2359,2388,2395,2402,2403,2405,2470)
def load():
    with np.load(ASSETS/'airpods.npz') as data:
        a=data['part2']
        q=a[a[:,8]==17.]
    return q
def measure(a,k):
    h,d,m,*_=closing(k/60./BEAT)
    p=a[:,:3]@m[2][:3,:3].T+m[2][:3,3]
    xy=p[:,:2]*(d*1080./h)/(d-p[:,2:])*np.array([1.,-1.])+np.array([960,540])
    return np.mean(xy,0),np.ptp(xy,0)
def run():
    a=load()
    print('Corners',a.shape,a.min(0).round(4),a.max(0).round(4),flush=True)
    stats=[]
    with zipfile.ZipFile(resource('airpods-pro.usdz')) as z:
        files={Path(x).stem:x for x in z.namelist()}
        for name in ['MMeYzndLbGoAXKl','sNQGtSjiJtXizCc']:
            src=np.asarray(Image.open(z.open(files[name])).convert('RGB'))
            center=src[src.shape[0]//2]
            field=center.max(1)
            print(name,src.shape,center[len(center)//2],np.count_nonzero(field>=51),np.count_nonzero(field>=128),flush=True)
    folder=HERE/'dock-g'
    board=Image.new('RGB',(1016,1080),(12,13,16));pen=ImageDraw.Draw(board)
    for i,k in enumerate(FRAMES):
        budget(HERE)
        c,span=measure(a,k)
        x,y=np.rint(c).astype(int)
        frame=Image.open(folder/f'f{k}.png').convert('RGB')
        test=frame.crop((x-30,y-30,x+30,y+30))
        rgb=np.asarray(test).astype(float)
        green=rgb[:,:,1]-rgb[:,:,0]
        mask=green>26
        count=int(mask.sum())
        sx=8+i%4*252;sy=8+i//4*268
        board.paste(test.resize((240,240),Image.Resampling.NEAREST),(sx,sy))
        pen.text((sx+2,sy+242),f'f{k}      {count}px     ΔG{green.max():.0f}',fill=(208,210,217))
        stats.append(dict(frame=k,x=round(float(c[0]),2),y=round(float(c[1]),2),size=span.round(2).tolist(),count=count,peak=round(float(green.max()),2)))
    board.save(folder/'indicator.png',compress_level=2)
    (folder/'indicator.json').write_text(json.dumps(stats,indent=2),'utf8')
if __name__=='__main__':run()
