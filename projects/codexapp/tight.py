from fine import *
def try_plate(name):
    cam=Camera(FORMATS[name])
    reserve(cam)
    cam.compile('edge2',GAMMA.replace('.107*profile','.055*profile'))
    spots=[(111,962,540),(310,884,542),(500,841,547),(694,1130,354),
          (776,993,573),(849,434,569),(875,1366,542),(915,976,541),
          (953,1148,458),(962,1041,646),(974,960,781),(2584,1107,541)]
    w,h=(492,114)if name=='final'else (360,94)
    dst=Image.new('RGB',(3*w,len(spots)*(h+21)),'#202226')
    p=ImageDraw.Draw(dst)
    for j,(f,x,y) in enumerate(spots):
        room()
        for i,k in enumerate([0,1.25833333333,1.25833333333]):
            cam.paper_scale=k
            dial(cam,0 if i<=1 else 1)
            if i>=2:cam.programs['flat']=cam.programs['edge2']
            pic=cam.picture(f)
            u,v=round(x*pic.width/1920),round(y*pic.width/1920)
            l=min(pic.width-w,max(0,u-w//2))
            t=min(pic.height-h,max(0,v-h//2))
            thumb=pic.crop((l,t,l+w,t+h))
            dst.paste(thumb,(i*w,j*(h+21)))
            p.text((i*w+8,j*(h+21)+h+3),f'{f}   {i}',fill='white',font=font(11))
    cam.picture(2062)
    print('buffers',cam.memory,flush=True)
    dst.save(V/('tight-'+name+'.png'))
    cam.finish()
if __name__=='__main__':try_plate('final')
