"""Inspect 1:1 patches from actual encoded native frames, before and after the join."""
from optics import *
import subprocess as sp,json
import cv2 as cv
cv.setNumThreads(1)
PROOF=ROOT/'proof'
FIELDS={
    'start':[(40,697,164),(66,930,810),(107,1561,796),(125,1064,173),(171,1560,692),(240,1548,948)],
    'look':[(264,742,555),(326,949,212),(378,961,434),(433,1586,99),(548,1224,554),(630,878,956)],
    'rise':[(674,975,629),(783,970,781),(811,977,839),(840,1797,820),(892,1554,778),(907,1554,778)],
    'take':[(965,1387,432),(991,1181,525),(1048,222,199),(1154,960,786),(1168,512,622),(1185,464,624)],
    'maker':[(1366,433,920),(1414,369,828),(1481,1498,822),(1496,952,731),(1596,1249,614),(1667,1110,606)],
    'lights':[(1701,513,651),(1743,1030,510),(1808,960,540),(1873,1439,980),(1939,723,528),(1972,416,431)],
    'land':[(2037,583,843),(2070,516,795),(2168,1715,396),(2259,1553,96),(2299,1553,96),(2364,331,925)],
    'finish':[(2394,395,218),(2430,471,944),(2446,1090,710),(2495,1655,868),(2528,671,540),(2632,940,540)]
}
OFF=(-5,-2,0,2,5)
W,H=300,192

def review(path,tag,first=0,end=2700):
    requested={}
    groups={}
    for key,points in FIELDS.items():
        group=[]
        for f,x,y in points:
            if not first<=f<end:continue
            row=[]
            for delta in OFF:
                index=int(clamp(f+delta,first,end-1))
                row.append(index)
                tile=(index,x,y)
                if tile not in requested:requested[tile]=None
            group.append((row,x,y))
        if group:groups[key]=group
    indices=sorted(set(k for k,x,y in requested))
    if not indices:return
    terms='+'.join(f'eq(n\\,{i-first})' for i in indices)
    filt=f'select={terms},scale=flags=accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=full'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-filter_threads','1','-i',str(path),'-map','0:v:0','-an','-sn',
         '-vf',filt,'-threads','1','-pix_fmt','bgr24','-f','rawvideo','-fps_mode','passthrough','pipe:1']
    n=1920*1080*3
    with sp.Popen(cmd,stdout=sp.PIPE,bufsize=n) as proc:
        for index in indices:
            chunk=proc.stdout.read(n)
            assert len(chunk)==n,(index,len(chunk))
            frame=np.frombuffer(chunk,np.uint8).reshape((1080,1920,3))
            for z,x,y in requested:
                if index!=z:continue
                xx=int(clamp(x-W//2,0,1920-W))
                yy=int(clamp(y-H//2,0,1080-H))
                requested[z,x,y]=frame[yy:yy+H,xx:xx+W].copy()
        assert not proc.stdout.read(1)
        assert not proc.wait()
    for key,group in groups.items():
        sheet=[]
        for order,x,y in group:
            panels=[]
            for k in order:
                tile=np.full((H+23,W+5,3),23,np.uint8)
                tile[:H,:W]=requested[k,x,y]
                cv.putText(tile,f'{k:04}   {x} / {y}',(4,H+16),cv.FONT_HERSHEY_DUPLEX,.46,(220,220,220),1,cv.LINE_AA)
                panels.append(tile)
            sheet.append(np.concatenate(panels,axis=1))
        out=PROOF/f'native-{tag}-{key}.jpg'
        assert cv.imwrite(str(out),np.concatenate(sheet),[cv.IMWRITE_JPEG_QUALITY,97])
        print('Native strip',out.name,flush=True)
if __name__=='__main__':review(ROOT/'final.mp4','final')

