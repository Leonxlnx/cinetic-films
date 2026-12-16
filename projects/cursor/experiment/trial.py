"""Private 6.4-second comparison copy. Does not write any approved file.
The release code, score and media are imported read-only.
"""
from up import *
import margins,movie,picture,media,isobmff,hashlib
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from media import require,digest
import io
class Trial(picture.Recipe):
    @property
    def folder(self):return EX/self.tag
    @property
    def target(self):return EX/(self.tag+'.mp4')
    @property
    def key(self):
        value=picture.Recipe.key.__get__(self)
        value+=media.sha(EX/'up.py',EX/'trial.py')
        return hashlib.sha256(value.encode('utf-8')).hexdigest()
C=Trial('rise-and-fall',1280,'proxy','14.5','fast',(924,1308))
def exposure(f,quality='native'):
    if not 1102<=f<=1214 or f in (1137,1138,1173):return movie.exposure(f,quality)
    # Moderate shutter in the arced jump. Shorter and denser where the
    # pair crosses the screen at 80+ px/frame. Preserve all exact cues.
    a,b=.24,3
    if 1109<=f<=1131 or 1188<=f<=1207:a,b=.165,19
    if 1132<=f<=1136:a,b=.232,7
    if 1139<=f<=1172:a,b=.239,9
    if 1174<=f<=1187:return (f,)
    if quality=='proxy':b=min(9,b)
    return tuple(f+d for d in movie.kernel(a,b))
class Camera(movie.Camera):
    def draw(self,t):
        if not 1020.<=t<1260.:return movie.Camera.draw(self,t)
        self.c.clear(color(BASE_EDITOR))
        folded(self.c,t)
        require(self.c.getSaveCount()==self.depth,t)
        return self.pixels
    def photo(self,frame):
        times=exposure(frame,self.quality)
        if len(times)==1:return self.draw(frame)
        self.sum.begin()
        for t in times:
            self.draw(t)
            self.sum.accept()
        return self.sum.expose()
def same():
    paths=['final.mp4','proofs/preview.mp4','public.txt','credits.md','edit.json','details.json','cues.json',
           'matches.json','poster.jpg','outputs/master/handoff.json','sound/mix.wav']
    return [digest(p) for p in paths]+[dict(source=picture.basis())]
def inspect(seg):
    mp4=seg.target
    ff=media.ff
    raw=ff('-err_detect','explode','-i',mp4,'-map','0:v:0','-an','-threads','1',
           '-vf','scale=320:180:in_range=tv:out_range=pc:in_color_matrix=bt709:flags=lanczos,format=rgb24',
           '-fps_mode','passthrough','-f','rawvideo','pipe:1')
    s=320*180*3
    require(len(raw)==seg.length*s,len(raw))
    font=ImageFont.truetype('assets/ibm.ttf',14)
    def board(name,frames,per=4):
        out=Image.new("RGB",(per*327+7,ceil(len(frames)/per)*206+7),0x111111)
        d=ImageDraw.Draw(out)
        for i,k in enumerate(frames):
            x=i%per*327+7
            y=i//per*206
            off=(k-seg.bounds[0])*s
            pic=Image.frombytes("RGB",(320,180),raw[off:off+s])
            d.text((x+4,y+3),f"{k}    {(k-seg.bounds[0])/60.:.3f}s",fill="#ebeae1",font=font)
            out.paste(pic,(x,y+24))
        out.save(EX/(name+'.jpg'),quality=98,subsampling=0)
    board('scored-C',[964,1058,1087,1097,1109,1115,1118,1124,1131,1140,1146,1154,1164,
                      1173,1186,1194,1201,1208,1213,1223,1224,1249,1281,1300])
    board('scored-C-open',list(range(1107,1131)))
    board('scored-C-flight',list(range(1132,1176)))
    board('scored-C-ghost',list(range(1187,1215))+[1216,1223,1224,1237])
    arr=np.frombuffer(raw,np.uint8).reshape((-1,180,320,3))
    lookat=arr[1223-seg.bounds[0]:1225-seg.bounds[0],110:131,200:226]
    delta=np.abs(lookat[1].astype(float)-lookat[0])
    # Also listen through the AAC path, normalized for local inspection only.
    ff('-y','-err_detect','explode','-i',mp4,'-vn','-map','0:a:0','-ar','24000','-ac','1',
       '-threads','1','-c:a','pcm_s16le',EX/'scored.wav')
    return dict(frames=len(raw)//s,format=[320,180],strict=True,
              acceptance_pixels_changed_at_least_12=int((delta.max(axis=2)>=12).sum()))
def main():
    gated()
    prev=same()
    test=margins.check(scale=100)
    for k,v in test['native_minimum_px_frame'].items():
        require(v[0]>25.,(k,v))
    save(EX/'v3-clearance.json',test)
    seg=C
    assert seg.target.parent==EX and seg.folder.parent==EX
    assert seg.width==1280 and seg.length==384
    seg.folder.mkdir(exist_ok=True)
    job=picture.encode(Camera(seg.width,seg.quality),seg,*seg.bounds)
    print(pulse(),job['digest'])
    temp=picture.concat(seg)
    verification=picture.verify_mux(temp,seg,[job])
    media.seal(temp,seg.target)
    tables=isobmff.audit(seg.target,seg)
    seek=inspect(seg)
    require(prev==same(),'Files changed during trial.')
    data=dict(trial=digest(seg.target),range=list(seg.bounds),strict=seek,audit=tables,timing=verification,
              input_files=prev)
    save(EX/'v3-check.json',data)
    print(pulse(),data['trial'],seek)
if __name__=="__main__":main()
