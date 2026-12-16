"""Sample the developed plate once. Each channel settles into its real bin."""
from device import *
from lift import Lift
from scipy.ndimage import gaussian_filter1d
SEED_TIME=3.35
WIDTH=512
def plate():
    lens=Device(1536);scene=Lift(lens)
    a=lens.output(lambda t,tm:scene.open(t,tm,letters=False,design=3),SEED_TIME)
    depth=np.frombuffer(lens.plate.read(attachment=-1,components=1,dtype='f4'),'f4').reshape((lens.height,lens.width))
    np.save(TEX/'sky-photo.npy',a)
    np.save(TEX/'sky-range.npy',.06/(1.005-depth))
    Image.fromarray(a).resize((960,540),Image.Resampling.LANCZOS).save(ROOT/'research/registered.jpg',quality=97,subsampling=0)
def collect(width=WIDTH):
    size=(width,width*9//16)
    raw=np.load(TEX/'sky-photo.npy')
    image=cv.resize(raw,size,interpolation=cv.INTER_AREA)
    depth=cv.resize(np.load(TEX/'sky-range.npy'),size,interpolation=cv.INTER_AREA)
    y,x=np.mgrid[0:size[1],0:size[0]]
    r=np.random.default_rng(59174)
    loc=np.stack(((x+.5)/size[0],(y+.5)/size[1],depth),-1)
    rgb=image.reshape(-1,3)
    counts=np.array([np.bincount(q,minlength=256) for q in rgb.T])
    assert np.all(counts.sum(1)==width*size[1])
    yaxis=np.zeros_like(rgb,'f4')
    for ch in range(3):
        q=rgb[:,ch]
        # Stable height order keeps adjacent colors coherent in flight.
        order=np.argsort(q,kind='stable')
        ordinal=np.arange(len(order))-np.repeat(np.cumsum(counts[ch])-counts[ch],counts[ch])
        yaxis[order,ch]=(ordinal+.5)/counts[ch][q[order]]
    jitter=r.random(len(x.ravel())).astype('f4')
    table=np.c_[loc.reshape(-1,3),rgb/255.,yaxis,jitter].astype('f4')
    profile=gaussian_filter1d(counts.astype('f4'),1.20,axis=1)
    profile=profile/profile.max()
    np.save(TEX/'points.npy',table)
    np.save(TEX/'distribution.npy',np.ascontiguousarray(profile.T))
    record=dict(time=SEED_TIME,source=list(raw.shape[:2][::-1]),sample=list(size),values=counts.tolist(),
       filter_sigma_bins=1.2,peaks=np.argmax(counts,axis=1).tolist(),maxima=np.max(counts,axis=1).tolist())
    (TEX/'bins.json').write_text(json.dumps(record,indent=2),'utf8')
    print(size,'Peaks',record['peaks'],record['maxima'],flush=True)
    sheet=Image.new('RGB',(924,388),(37,37,37));pen=ImageDraw.Draw(sheet)
    for count,col in zip(profile,[(245,81,69),(90,224,105),(74,135,255)]):
        pen.line([(int(20+884*i/255),int(375-356*float(a))) for i,a in enumerate(count)],fill=col,width=3)
    sheet.save(ROOT/'research/histogram.png')
if __name__=='__main__':plate();collect()
