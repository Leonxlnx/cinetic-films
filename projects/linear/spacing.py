"""Independent 1080p ink-coverage test for shared letter and rail boundaries."""
from projection import *
import siding as B

class Strip:
    def __init__(self,width=1920,height=464,lift=300):
        info=sk.ImageInfo.Make(width,height,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
        self.pix=np.zeros((height,width,4),dtype='u1')
        self.surface=sk.Surface.MakeRasterDirect(info,self.pix)
        self.canvas=self.surface.getCanvas()
        self.canvas.translate(0,-lift)
    def matte(self,f,*drawers,opacity=64):
        self.canvas.clear(0)
        for fn in drawers:fn(self.canvas,f)
        return cv.compare(cv.extractChannel(self.pix,3),opacity,cv.CMP_GT)
    def meet(self,a,b):
        common=cv.bitwise_and(a,b)
        n=cv.countNonZero(common)
        return [n,*map(int,cv.boundingRect(common))] if n else []
def details():
    review=Strip()
    results={}
    def evaluate(key,f,a,b):
        data=results.setdefault(key,dict(samples=0,overlap=[],under_three_pixels=[]))
        data['samples']+=1
        meet=review.meet(a,b)
        if meet:data['overlap'].append([f,*meet])
        else:
            close=review.meet(a,cv.dilate(b,np.ones((7,7),dtype='u1')))
            if close:data['under_three_pixels'].append([f,*close])
    for f in range(717,852):
        if not f%60:guard.budget(P,10)
        rail=review.matte(f,B.first_track if f<=B.SPLIT else B.split_track,opacity=83)
        names=review.matte(f,B.stops)
        syntax=review.matte(f,B.retract,B.text_rows)
        evaluate('station names against rails',f,names,rail)
        evaluate('station names against syntax',f,names,syntax)
        evaluate('syntax against rails',f,syntax,rail)
    review=Strip(1920,316,106)
    for f in [*range(2283,2324),*range(2412,2458)]:
        answer=review.matte(f,E.station_phrase)
        rail=review.matte(f,E.station_names)
        stop=review.matte(f,E.moving_stop,opacity=85)
        evaluate('station title against diagram',f,answer,rail)
        evaluate('station title against marker',f,answer,stop)
    return results

def run_check():
    data=details()
    for key,v in data.items():
        print(key,v['samples'],'overlaps',len(v['overlap']),'near',len(v['under_three_pixels']),v['overlap'][:3],flush=True)
    (P/'proof'/'spacing.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    return data
if __name__=='__main__':run_check()

