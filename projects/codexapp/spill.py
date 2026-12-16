from centering import *
def natural(im,deep=False):
    # A straight-alpha edge must have the same color on both sides of the matte
    # or the first two levels of filtering pick up the old background color.
    z=np.array(im)
    rgb=z[:,:,:3]
    a=z[:,:,3]
    y,x=np.mgrid[:416,:416]
    edge=(abs(x-207.5)>189.) |(abs(y-207.5)>189.)|(abs(x-207.5)+abs(y-207.5)>298.)
    if deep:
        core=(a>250)&(rgb.min(axis=-1)>224)&(np.ptp(rgb,axis=-1)<9)
        bad=(a<255)|(edge&(np.ptp(rgb,axis=-1)>11))
    else:
        core=(a>240)&(rgb.min(axis=-1)>213)
        bad=a<8
    nearest=nd.distance_transform_edt(~core,return_distances=False,return_indices=True)
    visible=rgb[tuple(nearest)]
    rgb[bad]=visible[bad]
    return Image.fromarray(z)
def signed(c,key,im):
    c.units[key].write(im.tobytes(),alignment=1)
    c.units[key].build_mipmaps(0,7)
    c.units[key].filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
def sample():
    room()
    c=Camera(FORMATS['final'])
    t=Image.new('RGB',(1260,918),'#181825')
    g=ImageDraw.Draw(t)
    icon=Image.open(CACHE/'app.png').convert('RGBA')
    txt=Image.open(CACHE/'type.png').convert('L')
    r=c.ui.press.rect['word']
    x,y=r['x'],r['y']
    block=np.asarray(txt.crop((x,y,x+r['w'],y+r['h']))).astype('f4')
    for j in range(3):
        room()
        if j:
            signed(c,'tile',natural(icon,j==2))
        if j==2:
            changed=txt.copy()
            result=np.clip(block+.17*(block-nd.gaussian_filter(block,1.)),0.,255.).round().astype('u1')
            changed.paste(Image.fromarray(result),(x,y))
            signed(c,'letters',changed)
        main=c.picture(2598)
        prior=c.picture(2511)
        h=306*j
        t.paste(main.crop((607,404,1311,676)),(0,h))
        t.paste(prior.crop((731,319,1019,610)),(717,h))
        t.paste(main.crop((618,446,742,581)).resize((248,270),Image.Resampling.NEAREST),(1011,h))
        g.text((8,h+278),['Opening matte','Transparent color extension','Edge extension + contrast'][j],fill='white')
    c.finish()
    t.save(V/'spill.png')
if __name__=='__main__':sample()
