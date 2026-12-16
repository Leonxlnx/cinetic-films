from seams import *
def sheet(cam,frames,key,plate=368):
    w=plate;h=plate*9//16
    dst=Image.new('RGB',(3*w,(h+18)*len(frames)),'#202229')
    pen=ImageDraw.Draw(dst)
    face=font(11)
    for i,f in enumerate(frames):
        room()
        minus=cam.picture(f-.0002,1,0.)
        plus=cam.picture(f+.0002,1,0.)
        diff=ImageChops.difference(minus,plus).point(lambda k:min(255,k*3.1))
        for n,img in enumerate((minus,plus,diff)):
            x=n*w;y=i*(h+18)
            dst.paste(img.resize((w,h),Image.Resampling.LANCZOS),(x,y))
            pen.text((x+7,y+h+2),f'{f}   '+('before','after','3.1 × delta')[n],fill='#dfdfdf',font=face)
    dst.save(V/(key+'.jpg'),quality=95,subsampling=0)
if __name__=='__main__':
    c=Camera(FORMATS['preview'])
    sheet(c,(529,641,660,906,1040),'join-a')
    sheet(c,(62,206,260,330,360,1543),'join-b',336)
    sheet(c,(1658,1668,1846,2154,2305,2458),'join-c',304)
    c.finish()
