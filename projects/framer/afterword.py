"""The edition, from a wide reading surface down to a single column."""
from stamp import *
WIDE=1920.
PHONE=588.
LAST_WIDE=(861.,652.,495.,278.4375)
LAST_PHONE=(15.,828.,261.,146.8125)
def spine_size(p):
    return mix(WIDE,PHONE,p)
def interp(a,b,p):
    return tuple(mix(x,y,p) for x,y in zip(a,b))
def photo_art(c,box,look='slate',cx=.493,cy=.61,detail=1600,trim=False):
    x,y,a,b=box
    image=plate('walls' if look=='slate' else 'light',look,detail)
    crop(c,image,x,y,a,b,z=1.008,cx=cx,cy=cy)
    if trim:rr(c,x,y,a,b,0,INK,1.,2.)
# Preserve a full photographic rectangle when the article narrows. The
# opposing lines first make room, then the image can occupy the new row.
# Adjacent poses are matched in position and velocity in viewport space.
POSES=[
    (0., [(65.,196.,652.,177.),(760.,207.,549.,165.),(62.,422.,489.,174.),(587.,413.,722.,185.),(64.,673.,786.,226.),LAST_WIDE,(1388.,189.,468.,720.)]),
    (.285,[(55.,180.,573.,163.),(652.,203.,455.,141.),(52.,422.,407.,161.),(491.,423.,602.,167.),(56.,688.,643.,175.),(702.,673.,425.,239.06),(1153.,174.,312.,734.)]),
    (.375,[(50.,164.,538.,112.),(631.,294.,388.,101.),(50.,448.,365.,144.),(447.,447.,571.,145.),(51.,676.,620.,149.),(696.,719.,369.,207.56),(1075.,217.,276.,500.)]),
    (.428,[(49.,164.,584.,104.),(568.,291.,397.,102.),(49.,468.,354.,132.),(438.,466.,550.,134.),(47.,674.,618.,143.),(703.,753.,331.,186.19),(1033.,242.,258.,383.)]),
    (.493,[(48.,154.,613.,95.),(520.,266.,409.,94.),(47.,555.,326.,121.),(403.,557.,541.,119.),(48.,704.,640.,108.),(704.,795.,291.,163.69),(970.,358.,245.,170.)]),
    (.552,[(44.,145.,630.,102.),(436.,264.,434.,97.),(43.,558.,358.,119.),(434.,558.,567.,119.),(46.,704.,635.,106.),(619.,827.,263.,147.94),(778.,393.,355.,128.)]),
    (.628,[(42.,143.,632.,107.),(297.,267.,479.,99.),(38.,553.,381.,111.),(444.,554.,551.,110.),(43.,704.,624.,109.),(322.,829.,261.,146.81),(156.,389.,887.,128.)]),
    (.781,[(36.,145.,587.,99.),(69.,264.,434.,95.),(34.,577.,292.,99.),(355.,576.,464.,102.),(34.,720.,565.,96.),(93.,829.,259.,145.69),(39.,394.,804.,141.)]),
    (1.,[(29.,142.,517.,94.),(30.,257.,412.,92.),(25.,610.,209.,81.),(255.,609.,302.,82.),(29.,733.,516.,89.),LAST_PHONE,(29.,390.,530.,177.)])]
def normalized(p,items):
    w=spine_size(p)
    return (p,*[v for x,y,a,b in items for v in (x/w,y,(x+a)/w,y+b)])
NORM=[normalized(k,boxes) for k,boxes in POSES]
def rectangles(p):
    w=spine_size(p)
    boxes=trace(NORM,p).reshape((-1,4))
    return [(float(x*w),float(y),float((r-x)*w),float(b-y)) for x,y,r,b in boxes]
def last(c,box):
    x,y,w,h=box
    xf(c,x,y,w/1920.)
    for _,q,x,y,w,h,tone in STAMP_FORM:fit(c,q,x,y,w,h,(TEXT_INK,INK)[tone])
    c.restore()
def contents(c,p=0.,edition=0,detail=1600):
    width=spine_size(p)
    margin=mix(64.,29.,p)
    rr(c,0.,0.,width,1080.,0,PAGE)
    x,y,w,h=interp((65.,34.,178.,70.),(28.,28.,149.,56.),p)
    title(c,x,y,w,h,INK)
    if p<.662:label(c,'Water in stone',width*.5,42.,45.,INK,.5,'Italic',-.02)
    if p>=.662:label(c,'01',width*.521,45.,23.,INK,.5,'Strong',-.02)
    label(c,'Index',width-margin-45.,41.,mix(32.,26.,p),INK,1.)
    line(c,width-margin-27.,48.,width-margin,48.,3.,INK)
    line(c,width-margin-27.,61.,width-margin,61.,3.,INK)
    rule=mix(142.,113.,p)
    line(c,margin,rule,width-margin,rule,2.,INK)
    cells=rectangles(p)
    photo_art(c,cells[6],detail=detail)
    choice=[('Roman','Italic','Italic','Roman','Roman'),('Italic','Roman','Roman','Italic','Italic')][edition%2]
    items=['I came here','to write.','A river','wrote this.','Long before']
    for j,(s,k) in enumerate(zip(items,choice)):
        fit(c,s,*cells[j],(INK,TEXT_INK)[j%2],k,-.02)
    last(c,cells[5])
    y=mix(956.,998.,p)
    line(c,margin,y,width-margin,y,2.,INK)
    label(c,'Field journal',margin,y+mix(41.,24.,p),mix(30.,24.,p),INK)
    label(c,'Issue No. 1',width*.5,y+mix(41.,24.,p),mix(30.,22.,p),INK,.5)
    label(c,'Top',width-margin-45.,y+mix(43.,23.,p),mix(30.,24.,p),INK,1.)
    arrow(c,width-margin-16.,y+mix(56.,35.,p),mix(34.,30.,p),INK,-90.,.075)
def address(c,w,h=61.):
    rr(c,0,-h,w,h,0,0x211F20)
    dw=min(w-76.,631.)
    rr(c,(w-dw)*.5,-h+9,dw,h-18,11.,0x383536)
    ui(c,SITE_DOMAIN,w*.5,-h*.5,21.,W,'Text',.5)
    path(c,[(w*.5-dw*.5+21.,-h*.5-5),(w*.5-dw*.5+33.,-h*.5-5)],1.8,DIM)
    line(c,w*.5-dw*.5+21.,-h*.5+2,w*.5-dw*.5+31.,-h*.5+2,1.8,DIM)
    line(c,w*.5-dw*.5+21.,-h*.5+8,w*.5-dw*.5+28.,-h*.5+8,1.8,DIM)
    refresh=w*.5+dw*.5-23.
    disk(c,refresh,-h*.5,6.6,SOFT,1.,1.64)
    if w>=1020:
        for x,tone in [(26,0xFB594B),(49,0xF9B227),(72,0x36C566)]:disk(c,x,-h*.5,6.6,tone)
        for x,dx in [(123,1),(163,-1)]:
            path(c,[(x+dx*4.,-h*.5-8),(x-dx*4.,-h*.5),(x+dx*4.,-h*.5+8)],2.14,SOFT)
        cross(c,w-37.,-h*.5,9.,SOFT)
def billboard(c,p,edition=0):
    c.clear(color(0x9E180C))
    crop(c,plate('walls','slate',1080),0,0,1920,1080,z=1.074,cx=.51,cy=.546)
    rr(c,0,0,1920,1080,0,0x310402,.34)
    title(c,-187,143,2294,791,CHALK,.76)
    frame(c,960,540,.925,(spine_size(p)*.5,508.))
    rr(c,-1.,-59.,spine_size(p)+4,1146,17,0x180903,.64,0,16.)
    contents(c,p,edition)
    address(c,spine_size(p))
    c.restore()
def logos(c,idx):
    base=[PAGE,0x101010,VERMILION,0xFFF9E9][idx%4]
    tone='White' if idx%4 in (1,2) else 'Black'
    c.clear(color(base))
    mark(c,960,540,[242,201,253,224][idx%4],'Wordmark',tone)
if __name__=='__main__':
    folder=S/'closing-b';folder.mkdir(exist_ok=True)
    for k in range(2):
        for p in (0.,.26,.392,.493,.599,.667,.772,.898,1.):
            surface,c=sheet(640)
            billboard(c,p,k)
            encode(folder/f'{k}-{p:.3f}.jpg',pixels(surface))
    for k in range(4):
        surface,c=sheet(640)
        logos(c,k)
        encode(folder/f'brand-{k}.jpg',pixels(surface))
