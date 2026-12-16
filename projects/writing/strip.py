"""Generate a small, frame-addressed shuttered strip, under five seconds per test."""
import movie as m
import argparse
from PIL import Image,ImageDraw
from guard import budget

def capture(name,frames,width=384,cols=3,density=.375,style=None,pause=True,both=False):
    assert len(frames)<=90 and width<=960 and width%16==0
    scene=m.Film(width,2)
    scene.right_stop=pause
    if style is not None:scene.dark_turn=style
    step=width*9//16
    img=Image.new("RGB",(width*cols,(step+19)*((len(frames)+cols-1)//cols)),(46,45,55))
    pen=ImageDraw.Draw(img)
    for i,f in enumerate(frames):
        if both:scene.right_stop=i%2==1
        budget(m.ROOT)
        data=scene.expose(m.shutter(f,density))
        pos=(i%cols*width,i//cols*(step+19))
        img.paste(Image.frombytes("RGB",scene.sz,data),pos)
        pen.text((pos[0]+5,pos[1]+step+3),str(f)+"   "+format(f/60,".3f")+" s",fill=(247,247,247))
    path=m.V/(name+".png")
    img.save(path)
    print(path)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("name")
    p.add_argument("frames",nargs="+",type=int)
    p.add_argument("--width",type=int,default=384)
    p.add_argument("--cols",type=int,default=3)
    p.add_argument("--density",type=float,default=.375)
    p.add_argument("--style",type=int)
    p.add_argument('--clear',dest='pause',action='store_false')
    p.add_argument('--both',action='store_true')
    capture(**vars(p.parse_args()))
