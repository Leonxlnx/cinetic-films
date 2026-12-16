from registration import *
from PIL import ImageDraw
import numpy as np
BATCHES={
 'lead':[86,124,177,180,185,194,206,211,223,236,245,260,280,301,318,331],
 'choice':[338,352,357,381,394,411,422,441,467,520,532,545,555,564,602,620],
 'turn':[650,658,692,708,718,726,748,787,808,819,826,844,907,919,935,962],
 'use':[1081,1099,1129,1164,1189,1247,1329,1389,1421,1459,1479,1527,1542,1549,1562,1619],
 'test':[1657,1718,1755,1836,1857,1889,1928,1937,1967,1998,2045,2061,2076,2104,2155,2222],
 'end':[2249,2304,2325,2349,2368,2390,2439,2460,2477,2491,2512,2546,2560,2570,2598,2699]}
def board(c,frames,name):
    width=368
    height=width*9//16
    cols=4
    t=Image.new('RGB',(width*cols,(height+19)*((len(frames)+cols-1)//cols)),'#182032')
    g=ImageDraw.Draw(t)
    face=font(11)
    for i,f in enumerate(frames):
        room()
        p=c.picture(f)
        small=p.resize((width,height),Image.Resampling.LANCZOS)
        x=i%cols*width;y=i//cols*(height+19)
        t.paste(small,(x,y))
        g.text((x+8,y+height+2),f'{f:04d}   {f/60.:.3f}s',font=face,fill='white')
    t.save(V/('small-'+name+'.jpg'),quality=94,subsampling=0)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('groups',nargs='+',choices=BATCHES)
    args.add_argument('--target',default='preview')
    a=args.parse_args()
    c=Camera(FORMATS[a.target])
    for key in a.groups:board(c,BATCHES[key],key)
    c.finish()
