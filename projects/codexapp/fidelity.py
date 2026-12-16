from recipe import H,RAW,CACHE,SEE,room,sign,here
from seat import sample
from shutter import study
import tiles
def artcheck():
    primary=[CACHE/n for n in ('app.png','type.json','type.png')]
    a=[sign(p)for p in primary]
    tiles.build()
    b=[sign(p)for p in primary]
    for p,x,y in zip(primary,a,b):print('plate',here(p),x==y)
    assert a==b
def check():
    room();artcheck();room()
    sample('joints3',[(1846,565,354),(1846,1449,603),(1846,1333,102),
                      (1849.33,1500,563),(2300,432,124),(2305,288,125)])
    room()
    study('final','shutter-b',[221,612,1047,1438,1744,2349,2462])
if __name__=='__main__':check()
