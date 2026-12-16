"""Tiny contact studies. Each row focuses on a change of state."""
from movie import *
from time import perf_counter
from dataclasses import dataclass
import hashlib
@dataclass(frozen=True)
class Focus:
    f:int
    x:int
    y:int
    name:str
GALLERY={
    'glide':tuple(Focus(f,960,540,'position') for f in (
        151,154,303,306,309,371,396,497,1537,1557,1578,1778)),
    'letters':tuple(Focus(f,x,y,'transfer') for f,x,y in (
        (303,925,552),(305,925,552),(307,925,552),(371,993,560),
        (384,910,541),(397,889,429),(407,815,406),(491,493,524),(497,558,432),
        (1770,1036,529),(1778,1211,558),(1789,1398,573))),
    'files':tuple(Focus(f,1112,560,'code') for f in (532,547,557,571,590,599,613,650,663,677,692,716)),
    'terms':tuple(Focus(f,x,y,'stem') for f,x,y in (
        (587,1260,640),(592,1200,613),(596,1180,556),(601,1130,512),
        (673,1080,546),(677,1020,541),(681,962,540),(1856,960,514),
        (1861,960,645),(1964,960,620),(1970,960,562),(2104,960,650))),
    'press':(
        Focus(0,814,540,'enter'),
        Focus(4,914,540,'press'),
        Focus(7,1142,540,'coat'),
        Focus(12,1160,540,'open'),
        Focus(20,924,519,'set'),
        Focus(35,706,503,'dry'),
        Focus(42,526,528,'turn'),
        Focus(46,1023,527,'lift'),
        Focus(50,1017,537,'draw'),
        Focus(53,1060,543,'write'),
        Focus(57,1189,539,'name'),
        Focus(61,1420,539,'category')),
    'blade':(
        Focus(2076,1431,616,'landing'),
        Focus(2078,1457,623,'depress'),
        Focus(2082,1481,592,'wave'),
        Focus(2086,1517,578,'push'),
        Focus(2091,1626,610,'beads'),
        Focus(2102,1630,652,'slip'),
        Focus(2109,1660,660,'edge'),
        Focus(2113,1493,652,'peel'),
        Focus(2116,1124,652,'cross'),
        Focus(2117,960,652,'word'),
        Focus(2118,824,652,'word'),
        Focus(2121,560,652,'tail')),
    'lens':(
        Focus(1312,960,545,'leave'),
        Focus(1316,960,545,'bend'),
        Focus(1318,960,545,'contact'),
        Focus(1320,960,545,'center'),
        Focus(1323,960,545,'release'),
        Focus(1327,960,545,'land'),
        Focus(1342,960,545,'read'),
        Focus(1359,960,545,'probe'),
        Focus(1374,960,545,'cross'),
        Focus(1383,960,545,'edit'),
        Focus(1398,960,545,'eye'),
        Focus(1412,960,545,'leave')),
    'fresh':(
        Focus(6,1090,552,'load'),
        Focus(48,1095,532,'lift'),
        Focus(121,722,528,'selection'),
        Focus(223,1124,634,'bowl'),
        Focus(282,1107,570,'wipe'),
        Focus(469,1482,661,'send'),
        Focus(598,1109,540,'source'),
        Focus(678,910,533,'transfer'),
        Focus(788,861,523,'approach'),
        Focus(918,1250,472,'question'),
        Focus(1061,1355,598,'first edit'),
        Focus(1223,1220,717,'insertion')),
    'wet':(
        Focus(1555,989,419,'title'),
        Focus(1585,1029,658,'probe'),
        Focus(1662,955,499,'selection'),
        Focus(1756,1517,557,'landing'),
        Focus(1794,1389,643,'annotate'),
        Focus(1882,1004,608,'identifier'),
        Focus(2035,1087,591,'pressure'),
        Focus(2043,1077,588,'resist'),
        Focus(2097,946,605,'become line'),
        Focus(2118,901,684,'wipe'),
        Focus(2267,919,318,'replacement'),
        Focus(2569,1084,548,'lift')),
    'edge':(
        Focus(12,932,526,'name'),
        Focus(70,960,545,'category'),
        Focus(143,960,550,'entry'),
        Focus(265,960,536,'phrase'),
        Focus(301,960,541,'English'),
        Focus(334,960,545,'instruction'),
        Focus(500,960,508,'Agent'),
        Focus(601,960,408,'files'),
        Focus(614,960,420,'write'),
        Focus(711,960,441,'return'),
        Focus(1136,960,504,'edit'),
        Focus(1155,960,502,'next')),
    'grip':(
        Focus(1344,960,536,'eye'),
        Focus(1439,960,539,'eye exit'),
        Focus(1451,960,422,'mode'),
        Focus(1557,960,510,'mode exit'),
        Focus(1661,960,501,'selection'),
        Focus(1680,960,498,'paint'),
        Focus(1764,960,469,'lands'),
        Focus(1830,960,486,'send'),
        Focus(1945,960,482,'literal'),
        Focus(2012,960,463,'leap'),
        Focus(2265,960,509,'review'),
        Focus(2275,960,509,'keep')),
    'still':(
        Focus(2397,960,603,'paper'),
        Focus(2410,960,545,'closing line'),
        Focus(2460,960,556,'brush'),
        Focus(2510,960,544,'end'),
        Focus(2516,960,560,'deposition'),
        Focus(2525,960,542,'eclipse'),
        Focus(2541,960,540,'chord'),
        Focus(2553,960,540,'unload'),
        Focus(2566,960,540,'reveal'),
        Focus(2574,960,540,'lift'),
        Focus(2591,960,541,'last'),
        Focus(2592,960,540,'hold')),
}
def fitbox(a,x,y,w,h):
    ax=max(0,min(a.shape[1]-w,int(round(x-w*.5))))
    ay=max(0,min(a.shape[0]-h,int(round(y-h*.5))))
    return a[ay:ay+h,ax:ax+w,:3]
def study(name,width=526,columns=3,phone=False,taps='native'):
    items=GALLERY[name]
    height=round(width*(9/16 if phone else .455))
    field=32
    out=np.full(((height+field)*((len(items)+columns-1)//columns),width*columns,3),28,np.uint8)
    q=Camera(960 if phone else 1920,taps)
    logs=[]
    for j,item in enumerate(items):
        t=perf_counter()
        a=q.photo(item.f)
        elapsed=perf_counter()-t
        if a[...,3].min()<255:raise RuntimeError('Alpha at '+str(item.f))
        if phone:b=cv.resize(a[...,:3],(width,height),interpolation=cv.INTER_AREA)
        else:b=fitbox(a,item.x,item.y,width,height)
        y,x=divmod(j,columns)
        y*=height+field
        x*=width
        out[y+field:y+field+height,x:x+width]=b
        cv.putText(out,f'{item.f}    {item.name}',(x+10,y+23),
                   cv.FONT_HERSHEY_SIMPLEX,.56,(216,226,228),1,cv.LINE_AA)
        logs.append(dict(frame=item.f,taps=len(exposure(item.f,taps)),runtime=round(elapsed,4),
            hash=hashlib.sha256(a).hexdigest()))
        if j%5==1:pulse()
    ext='-phone' if phone else '-center'
    store_picture(f'proofs/{name}{ext}.jpg',out,97)
    save(f'proofs/{name}{ext}.json',logs)
    print(name,[tuple(z[k] for k in ('frame','taps','runtime')) for z in logs],flush=True)
if __name__=="__main__":
    gated()
    for name in sys.argv[1:]:
        phone=name.startswith('+')
        study(name.lstrip('+'),width=475 if phone else 520,phone=phone)
