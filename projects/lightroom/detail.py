"""Close insert plates. The same vector drawing, rendered at eight pixels per UI unit."""
from duskui import *
from collections import OrderedDict
WINDOW=(736,0,464,642,8)
def exposed(frame):
    screen,c,photo=desk(frame)
    slider(c,882,471,239.,-.206,True)
    label(c,'-1.03',1121,451,13.9,0xe0e0e0,'text',1.)
    veil(c,photo)
    return screen
def panel_data():
    names={'edit':initial,'add':create,'masked':lambda f:active(True,f),
           'adjust':lambda f:active(False,f),'landscape':panel,'wet':wet,'overlay':exposed,
           'strip':lambda f:bar(7)}
    for key,render in names.items():
        budget(ROOT)
        screen=render(WINDOW)
        pixels=screen.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
        data=np.ascontiguousarray(pixels[:,:,:3])
        np.save(TEX/f'fine-{key}.npy',data)
        print(key,data.shape,flush=True)
        del screen,pixels,data
    readouts(2)
class Detail:
    def __init__(self,lens):
        self.lens=lens
        self.tiles=OrderedDict()
        self.enabled=True
        self.scale=1430.
    def bind(self,shader,key):
        if not self.enabled:
            send(shader,fine=0,threshold=0.)
            return
        if key not in self.tiles:
            if len(self.tiles)>=2:
                _,old=self.tiles.popitem(last=False)
                old.release()
            self.tiles[key]=self.lens.texture('fine-'+key)
        self.tiles.move_to_end(key)
        self.tiles[key].use(9)
        send(shader,window=WINDOW[:4],detail=9,fine=1,threshold=self.scale)
if __name__=='__main__':panel_data()
