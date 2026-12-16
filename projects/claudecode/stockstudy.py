"""Independent still comparisons at two optical sizes.

Use far apart still studies to decide how fine the UI ink can be and
whether the source drawing survives screen scaling and chroma subsampling.
No codec, timing stream, or motion output.
"""
from delivery import *
from proofs import make_grid,limited
from ink import Canvas
from soundprint import Spectrum
from printcheck import Book
from scope import Chronicle,signature,y709
from PIL import Image
import numpy as np
import zlib
import replay
import gc

# Pair on the same printed line, not at the same physical raster resolution.
# These intentionally disparate drawings include complete UI, contact,
# projected source, a quiet field and the final lockup.
ART=(2598,1043,223,1686,709,2127,1391,381)
CENTRES={2598:(957,540),1043:(1426,616),223:(649,536),1686:(1020,541),
         709:(703,455),2127:(890,565),1391:(604,560),381:(1278,500)}

def bands(pic,at,n=384):
    w,h=pic.size
    x=int(round(at[0]*w/W))
    y=int(round(at[1]*h/H))
    # A conscious side-by-side palette of minute neighbouring colours.
    hw,hh=n//2,60
    return pic.crop((x-hw,y-hh,x+hw,y+hh))

def test_stock(s):
    c=Canvas(s.w)
    a=Spectrum(c)
    pocket={}
    print_detail={}
    readings={}
    book=Book(s,'source')
    for f in ART:
        guard.budget(ROOT,10)
        c.start(f)
        replay.show(c,a,f)
        rgba=c.bytes()
        # Verify all alpha, then the same sparse optical sample used in review.
        raster=np.frombuffer(rgba,dtype='u1').reshape(s.h,s.w,4)
        alpha=int(raster[:,:,3].min())
        scope=Chronicle(Stock('one','test/unused.mp4',f,f+1,s.w),'source')
        scope.add(f,rgba)
        book.accept(f,rgba)
        assert alpha==scope.alpha==255,(f,alpha,scope.alpha)
        full=Image.frombytes('RGBA',c.shape,rgba).convert('RGB')
        phone=limited(full)
        base=full.resize((368,207),Image.Resampling.LANCZOS)
        pocket[f]=phone.resize((368,207),Image.Resampling.LANCZOS)
        print_detail[f]=bands(phone,CENTRES[f])
        b=np.asarray(base,dtype='i2')
        p=np.asarray(pocket[f],dtype='i2')
        distance=np.abs(p-b)
        first=dict(cover=alpha,crc=int(scope.crc[0]),y=round(float(scope.mean[0]),3),
                   loss=round(float(np.mean(distance)),3),high=int(np.quantile(distance,.999)))
        readings[f]=first
        if f==STILL:
            first['direct']=signature(raster[:,:,:3])
            first['screen']=signature(np.asarray(phone))
            first['compact']=signature(np.asarray(pocket[f]))
        print(s.name,f,first,flush=True)
    # A later return to the same drawing, with a different previous field,
    # should never show any residue or disturb earlier atlas locations.
    for f in (1043,2598):
        c.start(f)
        replay.show(c,a,f)
        crc=zlib.crc32(c.bytes())
        assert crc==readings[f]['crc'],(f,crc,readings[f]['crc'])
    c.gpu()
    c.release()
    del a,c
    gc.collect()
    return readings,pocket,print_detail

def study(tag):
    a,m,x=test_stock(MASTER)
    b,p,y=test_stock(PREVIEW)
    match={}
    for f in ART:
        diff=np.abs(np.asarray(m[f],dtype='i2')-np.asarray(p[f],dtype='i2'))
        match[f]=dict(mean=round(float(diff.mean()),4),high=int(np.quantile(diff,.999)))
    order=(223,1043,1391,1686,381,2127,709,2598)
    make_grid([pic[f] for f in order for pic in (m,p)],4).save('proof/'+tag+'.png',compress_level=2)
    make_grid([pic[f] for f in order for pic in (x,y)],2).save('proof/'+tag+'-grain.png',compress_level=2)
    print('360 class pair error',match)
    exportjson('test/'+tag+'.json',dict(native=a,screen=b,correspondence=match))
    budget()

if __name__=='__main__':study(sys.argv[1])

