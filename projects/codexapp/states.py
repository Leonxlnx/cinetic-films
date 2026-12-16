"""Small explicitly chosen still compositions for design review."""
from gate import *
SETS={
    'lead':[0,14,24,51,65,76,83,91,157,179,187,209,221,233,247,261],
    'click':[265,281,299,321,329,339,346,357,367,390,399,407,421,431,467,501],
    'change':[528,531,539,546,554,568,596,609,619,632,641,648,654,660,686,704],
    'curve':[712,722,729,752,783,806,814,819,831,851,889,905,910,932,950,970],
    'ready':[978,1002,1033,1044,1059,1071,1086,1101,1140,1157,1166,1174,1184,1202,1234,1299],
    'touch':[1348,1372,1397,1418,1433,1444,1458,1478,1537,1543,1558,1572,1596,1613,1625,1637],
    'narrow':[1648,1663,1684,1704,1749,1772,1789,1829,1845,1853,1873,1889,1909,1922,1937,1948],
    'show':[1965,1981,1995,2016,2028,2045,2061,2092,2108,2129,2158,2180,2196,2216,2238,2257],
    'sign':[2272,2300,2326,2344,2353,2367,2384,2421,2445,2467,2478,2491,2504,2542,2557,2598]
}
def compose(cam,frames,label,cols=4,width=336,n=None):
    height=width*9//16
    out=Image.new('RGB',(width*cols,(height+18)*ceil(len(frames)/cols)),'#202229')
    pen=ImageDraw.Draw(out)
    face=font(11)
    for i,f in enumerate(frames):
        room()
        src=cam.picture(f,n)
        x,y=i%cols*width,i//cols*(height+18)
        out.paste(src.resize((width,height),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+8,y+height+2),str(f),fill='white',font=face)
    out.save(V/(label+'.jpg'),quality=94,subsampling=0)
    print(label,len(frames),cam.memory,flush=True)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--groups',nargs='+',choices=tuple(SETS))
    p.add_argument('--frames',type=int,nargs='+')
    p.add_argument('--key',default='sense')
    p.add_argument('--cols',type=int,default=4)
    p.add_argument('--width',type=int,default=336)
    p.add_argument('--n',type=int,default=None)
    p.add_argument('--target',choices=tuple(FORMATS),default='preview')
    x=p.parse_args()
    lens=Camera(FORMATS[x.target])
    for key in x.groups or []:compose(lens,SETS[key],x.key+'-'+key,x.cols,x.width,x.n)
    if x.frames:compose(lens,x.frames,x.key,x.cols,x.width,x.n)
    lens.finish()
if __name__=='__main__':main()
