"""A small optical-spacing proof for the complete end signature."""
from movie import *
from PIL import Image,ImageDraw
import signature
import text

def candidate(k):
    true=g.shape
    def shape(word,face,ls):
        if k and face=='Semibold':
            if word=='Tools'and ls==-.034:
                return optical(word,face,ls,{2:[0.,.013,.023,.019][k]})
            if word=='Apple Intelligence'and ls==-.023:
                add=[0.,.009,.019,.012][k]
                return optical(word,face,ls+[0.,.002,.005,.0][k],{1:add,17:.8*add})
        return true(word,face,ls)
    return true,shape

def compare(o):
    scene=Film(928,2)
    height=scene.h
    wide=780
    phone=352
    step=271
    grid=Image.new('RGB',(wide+phone,step*len(o.take)),(27,30,39))
    pen=ImageDraw.Draw(grid)
    for r,k in enumerate(o.take):
        budget(ROOT)
        true,override=candidate(k)
        default=text.signature_offset
        text.signature_offset=lambda *args:None
        g.shape=override
        try:
            signature.signature_forms.cache_clear()
            for key in ['apple']+['signature-'+q for q in TYPE]:
                if key in scene.textures:scene.textures.pop(key).release()
            frame=Image.fromarray(scene.still(42.85))
            for col in (0,1):
                if col==0:
                    pose=frame.crop(((scene.w-wide)//2,154,(scene.w+wide)//2,408))
                else:pose=frame.resize((phone,198),Image.Resampling.LANCZOS)
                grid.paste(pose,(wide*col,r*step))
            pen.text((5,(r+1)*step-15),f'Proof {k}',fill=(248,248,248))
        finally:
            g.shape=true
            text.signature_offset=default
    grid.save(V/(o.key+'.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='fit-signature')
    p.add_argument('--take',type=int,nargs='+',default=[0,1,2])
    compare(p.parse_args())

