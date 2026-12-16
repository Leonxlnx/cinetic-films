from markers import *
def sample(name,poses):
    from PIL import ImageDraw
    from PIL import Image as im
    room()
    c=Camera(FORMATS['final'])
    t=im.new('RGB',(3*448,162*len(poses)),(248,248,249))
    g=ImageDraw.Draw(t)
    for i,(k,x,y) in enumerate(poses):
        room()
        box=(x-224,y-81,x+224,y+81)
        a=c.picture(k-.0002,4,0.).crop(box)
        b=c.picture(k+.0002,4,0.).crop(box)
        d=ImageChops.difference(a,b).point(lambda t: min(255,5*t))
        for col,j in enumerate([a,b,d]):
            t.paste(j,(col*448,162*i))
        g.text((902,162*i+3),str(k),fill='white')
        print(k,describe(a,b))
    c.finish()
    t.save(H/'review'/(name+'.png'))
if __name__=='__main__':
    sample('joints1',[(529,1400,987),(638,960,537),(662,1312,354),(1846,565,354),
                     (2305,288,125),(2458,509,515),(2503,886,523)])
