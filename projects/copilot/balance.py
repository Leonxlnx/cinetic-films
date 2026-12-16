"""Study a tighter vertical lockup without moving the printed rulings sideways."""
from signet import *
from unittest.mock import patch

CHOICES=[(0.,0.),(47.,72.),(89.,116.),(122.,163.),
         (103.,75.),(135.,80.),(111.,94.),(86.,57.)]

def layout(c,u=0.,v=0.):
    c.clear(0xff000000|SHEET)
    folds(c,960.,-256.+u,1.62,1.,.04)
    folds(c,960.,1336.-v,1.62,1.,.04)
    text(c,'GitHub Copilot',960.,462.,188.,GRAPHITE,SIGN,-.008,.5)
    text(c,'Next edit suggestions',960.,670.,89.,GRAPHITE,SUB,-.007,.5)

def trial(c,style):
    return layout(c,*CHOICES[style])
def cut(st,q,style):
    with patch('signet.label',trial):signature(st,q,style)

def frames(keys,gate=640):
    st=Stage(Device(gate))
    for k,i in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:cut(st,t*60.,i),k/60.)
        Image.fromarray(p).save(OUT/(f'fit-{i}-{k}.png'))
def measure(x):
    data=[]
    for i,(u,v) in enumerate(CHOICES):
        pic=np.asarray(Image.open(OUT/(f'fit-{i}-{x}.png')))
        h,w=pic.shape[:2]
        stroke=(pic.max(axis=2)<130)&(np.arange(h)[:,None]>int(.25*h))&(np.arange(h)[:,None]<int(.75*h))
        pos=np.where(stroke)[0]
        color=pic.max(axis=2).astype(int)-pic.min(axis=2)
        areas=np.where(color>31)[0]
        top=areas[areas<h*.5].max()
        base=areas[areas>h*.5].min()
        data.append(dict(above=round((pos.min()-top)*390/w,1),below=round((base-pos.max())*390/w,1)))
    print(data)
if __name__=='__main__':
    frames([(2491,i) for i in range(len(CHOICES))])
    measure(2491)
