"""Editorial readback. Decode the staged movie at a handheld reading size.

Every picture is an actual 60 Hz position. Under each is 200 ms of decoded
program. White is stereo RMS and the finer brown trace is transient content.
The red rule marks the beginning of the labelled frame. A tiny blue tab marks
a declared source cue. The traces show the sum of all sounds, and are not an
onset detector or substitute for the isolated take tests in soundcheck.py.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


from PIL import Image,ImageDraw,ImageFont
from encode import *
from qc import permanent_report_path
from soundcheck import decode_sound


OPENING=(
    0,5,8,56,77,82,86,88,
    90,95,101,103,109,113,119,123,
    128,136,141,145,148,150,152,157,
    160,163,167,174,184,199,210,231,
)
TURN=(
    1720,1743,1750,1770,1810,1830,1846,1858,
    1868,1874,1879,1882,1886,1897,1902,1912,
    1922,1925,1929,1932,1934,1939,1943,1975,
    2012,2036,2045,2051,2056,2061,2064,2067,
)
COMMANDS=(
    325,333,341,345,349,354,365,393,
    402,409,418,426,505,530,541,588,
    606,628,646,662,693,729,846,869,
    913,925,936,948,972,994,1001,1012,
)
TEMPLATE=(
    1055,1065,1146,1155,1161,1164,1175,1232,
    1238,1244,1249,1275,1295,1308,1321,1355,
    1365,1371,1380,1393,1417,1437,1450,1460,
    1464,1478,1498,1518,1558,1619,1635,1679,
)
ORDER=(
    1518,1579,1583,1596,1599,1601,1611,1619,
    1624,1629,1635,1642,1651,1653,1654,1657,
    1660,1662,1663,1665,1668,1669,1670,1672,
    1679,1702,1720,1734,1742,1746,1749,1753,
)
REPRISE=(
    2110,2145,2186,2226,2258,2262,2266,2280,
    2337,2347,2357,2361,2368,2376,2388,2448,
    2484,2491,2497,2502,2509,2545,2573,2579,
    2582,2586,2589,2590,2593,2607,2640,2699,
)
W,H=352,198
DARK=(36,36,36)
TEXT=(241,239,235)
MARK=(255,99,99)
TRACE=(133,106,82)
TAB=(103,152,222)


def groups(data):
    first,stop=data["first"],data["stop"]
    tests=[("opening",OPENING),("launch",COMMANDS),("template",TEMPLATE),
           ("turn",TURN),("reprise",REPRISE),("order",ORDER)]
    groups=[(label,4,list(indices)) for label,indices in tests if first<=min(indices) and max(indices)<stop]
    if first==0 and stop==TOTAL:
        timeline=read_json(ROOT/"edit.json")
        for i in range(0,len(timeline),6):
            pages=[]
            for j,beat in enumerate(timeline[i:i+6],i):
                start=beat.get("readable",beat["frame"])
                end=beat.get("read_until",(timeline[j+1]["frame"] if j+1<len(timeline) else stop))-1
                pages.extend((start,beat["sample"],end))
            groups.append(("holds-"+str(1+i//6),3,pages))
    return groups


def phone(path,data,indices):
    """Select all exact display-frame indices in one chronological pass."""
    first=data["first"]
    ordered=sorted(set(indices))
    tests=[rf"eq(n\,{position-first})" for position in ordered]
    filt=("select="+"+".join(tests)+","
          "zscale=rin=limited:min=1:pin=1:tin=1:chromalin=left:r=full:m=0:p=1:t=1:"
          f"filter=spline36:w={W}:h={H},format=gbrp,format=rgb24")
    proc=execute([*FF,*FLAGS_INPUT,"-err_detect","explode","-i",path,"-map","0:v:0","-an","-sn","-dn",
                  "-vf",filt,"-fps_mode","passthrough","-threads:v","1","-pix_fmt","rgb24",
                  "-c:v","rawvideo","-f","rawvideo","pipe:1"])
    if len(proc.stdout)!=len(ordered)*W*H*3:raise ValueError("Check frame selection")
    raw=np.frombuffer(proc.stdout,dtype=np.uint8).reshape(len(ordered),H,W,3)
    return dict(zip(ordered,raw))


def traces(snd,n,marks):
    """Twelve frames centered about the presentation time. One hue per band."""
    extent=TICK*6
    half=144
    width=half*2
    index=np.rint(np.linspace(-extent,extent,width+1)).astype(int)
    sound=np.zeros((extent*2,2),np.float32)
    l=max(0,n*TICK-extent)
    u=min(len(snd),n*TICK+extent)
    lo=l-(n*TICK-extent)
    sound[lo:lo+u-l]=snd[l:u]
    def power(sig,stop):
        lane=np.zeros(len(sig)+1,np.float64)
        np.cumsum(np.sum(sig**2,axis=1)*.5,out=lane[1:])
        db=10*np.log10(1.e-10+np.diff(lane[index+extent])/np.diff(index))
        return np.maximum(0,(db+stop)/stop)
    return power(sound,43),power(np.diff(sound,axis=0,prepend=sound[:1]),58),[
        half+int(round(half*(cue-n)/6)) for cue in marks if n-6<=cue<n+6]


def layout(out,tag,columns,frames,images,snd,first,cues):
    pad=7
    footer=32
    nrows=int(math.ceil(len(frames)/columns))
    im=Image.new("RGB",(columns*(W+pad)+pad,nrows*(H+footer+pad)+pad),DARK)
    labels=ImageDraw.Draw(im)
    face=ImageFont.truetype(str(ROOT/"assets"/"Inter.ttf"),13)
    for k,index in enumerate(frames):
        y=pad+(H+footer+pad)*(k//columns)
        x=pad+(W+pad)*(k%columns)
        im.paste(Image.fromarray(images[index]),(x,y))
        labels.text((x+1,y+H+7),f"{index:04}",fill=TEXT,font=face)
        amp,edge,tabs=traces(snd,index-first,cues)
        u,v=x+63,y+H+27
        for trace,col,rise in ((edge,TRACE,26),(amp,TEXT,21)):
            samples=np.minimum(25,trace*rise)
            for i,lev in enumerate(samples):
                if lev>.5:labels.line((u+i,v,u+i,v-round(lev)),fill=col)
        mid=u+len(amp)//2
        labels.line((mid,v-26,mid,v+2),fill=MARK)
        for t in tabs:labels.rectangle((u+t-2,v,u+t+2,v+2),fill=TAB)
    im.save(out/f"{tag}.png")


def review(name):
    video,data=current(name)
    home=permanent_report_path(video)
    out=REVIEW/(name+"-clock")
    out.mkdir(exist_ok=True)
    guard.budget(ROOT,10)
    pages=groups(data)
    marks=read_json(home/"matches.json")
    cues=tuple(cue["frame"] for cue in marks)
    first,stop=data["first"],data["stop"]
    samples=[k for _,_,frames in pages for k in frames]
    snd,info=decode_sound(video,(stop-first)*TICK)
    pictures=phone(video,data,samples)
    for label,cols,frames in pages:
        layout(out,label,cols,frames,pictures,snd,first,cues)
    write_json(out/"selection.json",dict(sha256=data["sha256"],first=first,stop=stop,
             frames={k:indices for k,n,indices in pages},sound=info))
    print("readback",name,len(pictures),"distinct pictures",len(pages),"sheets",flush=True)


if __name__=="__main__":
    for key in sys.argv[1:]:review(key)
