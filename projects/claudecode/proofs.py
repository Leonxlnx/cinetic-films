"""Static native inspections. Sources are design poses, never a stream."""
from interface import *
from importlib import import_module

# Layouts deliberately interleave far apart choices. They are individual
# inspections of exposure, focus, overlap, antialiasing and the line of action.
PICKS={
    'sent':[
        (293,1535,536),(307,1165,538),(319,1063,304),(333,593,531),
        (381,1401,230),(388,1318,223),(394,1320,480),(397,1222,539),
        (1109,335,509),(1116,678,257),(1123,702,564),(1136,563,829),
        (1146,543,821),(1470,216,444),(1534,785,474),(1603,1676,446),
    ],
    'border':[
        (607,353,772),(616,622,704),(623,651,532),(631,954,531),
        (705,577,474),(709,572,471),(716,1313,420),(738,949,532),
        (751,1087,435),(808,788,553),(836,1018,583),(849,1033,533),
        (851,1652,533),(855,215,536),(868,1127,495),(1006,1715,573),
    ],
    'return':[
        (2295,960,289),(2296,960,289),(2303,649,489),(2307,1352,479),
        (2310,1013,504),(2314,269,428),(2325,1209,354),(2339,702,495),
        (2357,1578,218),(2372,793,250),(2395,1028,324),(2422,850,312),
        (2459,930,332),(2482,521,351),(2502,718,380),(2544,732,540),
    ],
    'lift':[
        (1844,1014,901),(1859,960,881),(1946,1038,581),(1947,1038,591),
        (2063,960,205),(2098,1123,649),(2113,1100,498),(2135,725,361),
        (2149,472,738),(2162,361,458),(2172,879,653),(2179,1126,560),
        (2207,847,528),(2208,847,528),(2249,960,245),(2294,960,355),
    ],
    'squeeze':[
        (1860,960,881),(1944,1046,305),(2063,960,212),(2098,1120,634),
        (2111,1157,739),(2126,912,405),(2138,714,621),(2149,472,764),
        (2162,361,458),(2172,879,653),(2179,1126,560),(2295,960,355),
    ],
    'fibre':[
        (0,348,240),(22,1601,224),(58,520,509),(69,774,481),
        (76,850,318),(77,850,318),(86,960,451),(96,1106,342),
        (126,387,731),(159,960,977),(2357,1366,238),(2426,896,256),
    ],
    'tip':[
        (213,1080,620), (259,1432,540), (292,1524,524), (301,1445,514),
        (306,1296,515), (309,1153,514), (314,1070,352), (319,1062,526),
        (324,1077,540), (328,1241,560), (333,1640,506), (338,312,561),
    ],
    'read':[
        (391,1280,506), (404,1148,518), (421,945,532), (422,945,532),
        (431,961,509), (438,328,294), (441,773,257), (444,1197,709),
        (452,961,558), (517,964,540), (536,526,524), (552,424,492),
    ],
}

def make_grid(tiles,columns=3,line=8,matte=(107,105,101)):
    w,h=tiles[0].size
    n=len(tiles)
    rows=(n+columns-1)//columns
    assert all(t.size==(w,h) for t in tiles)
    page=Image.new('RGB',(columns*(w+line)-line,rows*(h+line)-line),matte)
    for i,photo in enumerate(tiles):
        page.paste(photo,(i%columns*(w+line),i//columns*(h+line)))
    return page

def limited(rgb):
    """Approximate left-sited 8-bit 4:2:0 and matrix rounding for a still.
    No video codec is used. Return an RGB reconstruction for mobile scale checks.
    """
    r,g,b=(np.asarray(a,dtype='f')/255. for a in rgb.split())
    y=.2126*r+.7152*g+.0722*b
    def chroma(x,div):
        c=(x-y)/div
        z=.5*(c[::2]+c[1::2])
        # Downsample vertically halfway between source rows and horizontally at
        # even columns, using a triangle so neighboring source columns contribute.
        s=z[:,::2]*.5+z[:,1::2]*.25
        s[:,1:]+=z[:,1:-1:2]*.25
        s[:,0]+=z[:,0]*.25
        val=np.rint(128.+224.*s).clip(16.,240.)
        x=(val-128.)/224.
        vertical=np.asarray(Image.fromarray(x).resize((x.shape[1],rgb.height),Image.Resampling.BILINEAR))
        out=np.empty_like(y)
        out[:,0::2]=vertical
        out[:,1:-1:2]=.5*(vertical[:,1:]+vertical[:,:-1])
        out[:,-1]=vertical[:,-1]
        return out
    u=chroma(b,1.8556)
    v=chroma(r,1.5748)
    yq=(np.rint(16.+219.*y).clip(16.,235.)-16.)/219.
    rr=yq+1.5748*v
    bb=yq+1.8556*u
    gg=yq-(1.5748*.2126/.7152)*v-(1.8556*.0722/.7152)*u
    out=np.stack((rr,gg,bb),axis=2)
    return Image.fromarray(np.uint8(np.rint(out*255.).clip(0,255)))

def check(items,tag,source='replay',columns=3,clipW=444,clipH=250,displayW=390,phone=True):
    columns,clipW,clipH,displayW=map(int,(columns,clipW,clipH,displayW))
    assert len(items)<=16 and 0<clipW<=W and 0<clipH<=H
    c=Canvas(1920)
    a=Spectrum(c)
    show=import_module(source).show
    native=[]
    pocket=[]
    d=displayW*9//16
    log=[]
    for f,cx,cy in items:
        x=clamp(int(round(cx-clipW*.5)),0,W-clipW)
        y=clamp(int(round(cy-clipH*.5)),0,H-clipH)
        c.start(f)
        show(c,a,f)
        pic=c.image()
        native.append(pic.crop((x,y,x+clipW,y+clipH)))
        if phone:
            sample=limited(pic)
            pocket.append(sample.resize((displayW,d),Image.Resampling.LANCZOS))
        log.append(dict(frame=f,box=[x,y,clipW,clipH]))
        if len(log)%3==0:guard.budget(ROOT,10)
    exportjson('proof/'+tag+'.json',log)
    make_grid(native,columns).save('proof/'+tag+'-native.png',compress_level=2)
    if pocket:
        make_grid(pocket,columns).save('proof/'+tag+'-small.jpg',quality=97,subsampling=0)
    c.gpu()
    c.release()
    size()
if __name__=='__main__':
    check(PICKS[sys.argv[1]],*sys.argv[2:])

