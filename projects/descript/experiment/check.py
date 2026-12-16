"""Read the scored comparison itself to inspect the two seams and registration."""
from private import *
def check():
    fsets=([938,944,946,947,948,949,950,951,952,953,954,955],
           [963,967,969,971,973,974,975,976,977,978,979,980,981,982,983,986,988,990])
    need={f for labels in fsets for f in labels}
    args=delivery.FF+['-threads','1','-i',str(TRIAL/'turn.mp4'),
          '-vf','scale=iw:ih:in_color_matrix=bt709:in_range=limited:out_range=full,format=bgra',
          '-an','-f','rawvideo','-']
    proc=sp.Popen(args,stdout=sp.PIPE)
    grabs={}
    for f in range(828,1086):
        if f%45==0:guard.budget(ROOT,10)
        data=proc.stdout.read(1280*720*4)
        if f in need:grabs[f]=dataimg(np.frombuffer(data,dtype='uint8').reshape((720,1280,4)))
    assert not proc.stdout.read(1) and proc.wait()==0
    for i,labels in enumerate(fsets):
        cols=3
        w=560
        h=276
        sf,c=layer((w+6)*cols+6,(h+29)*ceil(len(labels)/cols)+6,INK)
        for j,f in enumerate(labels):
            x=6+j%cols*(w+6)
            y=6+j//cols*(h+29)
            with clipped(c,rect(x,y,w,h)):
                if not i:
                    with clipped(c,rect(x,y,w*.5-2,h)):
                        c.drawImage(grabs[f],x-241,y-126)
                    with clipped(c,rect(x+w*.5+2,y,w*.5-2,h)):
                        c.drawImage(grabs[f],x-514,y-311)
                elif f<973:
                    box(c,rect(x,y,w,h),PLUM)
                    image(c,grabs[f],rect(x+64,y+14,432,243))
                else:
                    image(c,grabs[f],rect(x-282,y-189,1124,632.25))
            label(c,f'{f:04d}   {(f-828)/60:.3f}s',x+6,y+h+12,14,CREAM)
        jpg(TRIAL/f'check{i+1}.jpg',sf.makeImageSnapshot(),98)
if __name__=='__main__':check()

