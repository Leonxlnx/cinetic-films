from spill import *
import tiles
def edge():
    original=Image.open(CACHE/'app.png').convert('RGBA')
    raw=np.array(original)
    new=tiles.icon()
    repeat=tiles.icon()
    assert np.array_equal(new,repeat)
    y,x=np.mgrid[:416,:416]
    assert np.array_equal(raw[(x>=48)&(x<=369)&(y>=51)&(y<=359)],new[(x>=48)&(x<=369)&(y>=51)&(y<=359)])
    changed=np.where((raw[:,:,3]!=new[:,:,3]))
    print('alpha edge corrected',len(changed[0]))
    print('top sampled',list(new[8,90:125:2,3].astype(int)))
    c=Camera(FORMATS['final'])
    t=Image.new('RGB',(1260,918),'#181825')
    g=ImageDraw.Draw(t)
    for j,p in enumerate((original,natural(original,True),Image.fromarray(new))):
        room()
        signed(c,'tile',p)
        main=c.picture(2598)
        prior=c.picture(2511)
        h=306*j
        t.paste(main.crop((607,404,1311,676)),(0,h))
        t.paste(prior.crop((731,319,1019,610)),(717,h))
        t.paste(main.crop((618,446,742,581)).resize((248,270),Image.Resampling.NEAREST),(1011,h))
        g.text((8,h+278),['Opening matte','Edge extension','Press edge + clean alpha'][j],fill='white')
    c.finish()
    t.save(V/'spill-b.png')
if __name__=='__main__':edge()
