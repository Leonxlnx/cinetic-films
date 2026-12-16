"""Profile the actual native shots, including calls inside the raster library."""
from common import *
import common,ui,launch,route,splice,end,basin,screens,swell,picture
import functools,collections,time
MODULES=[common,ui,launch,route,splice,end,basin,screens,swell,picture]
PHOTO,BOX,DOT=common.photo,common.box,common.dot
WATCH=[
    common.photo,common.box,common.dot,common.poly,common.line,ui.haze,ui.rounded_shadow,ui.glyph,ui.mixplay,ui.label,ui.mark,
    screens.player_controls,screens.row,screens.mixer_wave,screens.pill,screens.playlist_tools,screens.bg,
    route.coastal,swell.scenery,swell.waterline,swell.architecture,swell.wave_img,swell.shade,basin.texture,basin.artwork
]
def trace(frames,name):
    guard.budget(H,11)
    metrics={}
    stack=[]
    @contextmanager
    def measure(key):
        start=time.perf_counter()
        stack.append(0.)
        try:yield
        finally:
            elapsed=time.perf_counter()-start
            sub=stack.pop()
            if stack:stack[-1]+=elapsed
            value=metrics.setdefault(key,[0,0.,0.])
            value[0]+=1
            value[1]+=elapsed
            value[2]+=(elapsed-sub)
    def tagged(fn):
        title=fn.__qualname__
        @functools.wraps(fn)
        def wrapper(*args,**kw):
            key=title
            if fn is PHOTO:key+=' '+str(args[1].width())+'x'+str(args[1].height())
            if fn is DOT and len(args)>4 and isinstance(args[4],sk.Shader):key+=' gradient'
            if fn is BOX and len(args)>5 and isinstance(args[5],sk.Shader):key+=' gradient'
            with measure(key):return fn(*args,**kw)
        return wrapper
    bindings=[]
    for fn in WATCH:
        wrapped=tagged(fn)
        for mod in MODULES:
            if getattr(mod,fn.__name__,None) is fn:
                bindings.append((mod,fn))
                setattr(mod,fn.__name__,wrapped)
    results={}
    try:
        for f in frames:
            c,buf=new_canvas(1920,1080,True)
            metrics.clear()
            with measure('scene'):picture.scene(c,f)
            entries=sorted(metrics.items(),key=lambda x:-x[1][1])
            table={key:[val[0],round(1000*val[1],1),round(1000*val[2],1)] for key,val in entries}
            results[f]=table
            print(f,'total [n, ms, own ms]',list(table.items())[:5],flush=True)
    finally:
        for mod,fn in bindings:setattr(mod,fn.__name__,fn)
    (H/'review'/f'{name}-layers.json').write_text(json.dumps(results,indent=2))
    return results
if __name__=='__main__':trace([419,422,481,733,749,760,789,835,933,1116,1216,1833,1918,2372,2592],'orig')
