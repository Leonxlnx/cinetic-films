"""Make one isolated, scored order proof. Every destination is below experiment.
There is deliberately no command to assemble a new complete film here.
"""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
PROJECT=EX.parent/"earlier" if (EX.parent/"earlier"/"FROZEN.json").exists() else EX.parent
sys.path.insert(0,str(EX.parent.parent))
import guard
guard.gentle()
sys.path.insert(0,str(PROJECT))
sys.path.insert(0,str(EX))

import argparse,hashlib
import cv2
cv2.setNumThreads(1)
import order
from exposure import Camera,plan,shutter,TO_CODE,Motion
from encode import Cut,draw_span,FF,FLAGS_INPUT,execute,read_json,write_json,fingerprint,CHROMA,TIMES,probe
from qc import streams,top_level,header_colors,packet_clock,robust_decode,verify_seeks,image_at
from soundcheck import audit
from readback import phone
from PIL import Image,ImageDraw,ImageFont
from gap import run as spacing

FIRST,STOP=1472,1824
TABLE=(1484,1518,1572,1584,1589,1594,1599,1604,
       1609,1619,1629,1635,1642,1651,1657,1661,
       1665,1669,1675,1679,1689,1705,1720,1734,
       1741,1746,1752,1764)
LOCK="650fc482fef2d52528a987ec85ab4f6a7b814d8dfd7cae666d074af5d708ec1e"


def extra(f,key):
    if key in order.PAIRS:
        return max(u.speed(f) for u in (
            Motion(1572,1587,161,shape=(.56,2.04,2.03)),
            Motion(1573,1603,176,shape=(.45,2.35,3.29)),
            Motion(1578,1607,327,shape=(.45,2.35,3.29)),
            Motion(1585,1592,95,shape=(.41,2.,2.34)),
            Motion(1592,1609,152,shape=(.443,2.12,3.52)),
            Motion(1590,1614,270,shape=()),
            Motion(1622,1679,165,shape=(.46,2.1,3.8)),
        ))
    if key in order.transfer.TURNS and 1653<=f<=1672:
        a,b=order.transfer.contour(f-.5),order.transfer.contour(f+.5)
        return max(40.,order.math.hypot(a[0]-b[0],a[1]-b[1]))
    return max(u.speed(f) for u in (
        Motion(1653,1679,850,shape=(.493,2.1,2.84)),
        Motion(1653,1667,212,shape=(.48,2.8,2.15)),
        Motion(1659,1679,340,shape=())
    ))


class Lens(Camera):
    """Preserve native exposure. Only the new editorial marks require extra samples."""
    def __init__(self,width,key,quality):
        super().__init__(width,width*9//16,quality,lambda c,t:order.draw(c,t,key))
        self.key=key

    def frame(self,f):
        if self.key in order.PAIRS:
            active=1572<=f<=1677
        else:active=1653<=f<1679
        if not active:return super().frame(f)
        self.last=None
        self.positions+=1
        base=plan(f,self.scale,self.quality)
        speed=extra(f,self.key)*self.scale
        if speed<8.5 and base.samples==1:return self.expose(f)
        n=base.samples
        if speed>8.5:n=max(n,3)
        if self.quality!="preview" or self.key in order.transfer.TURNS:
            if speed>22:n=max(n,5)
            if speed>37:n=max(n,7)
            if speed>52:n=max(n,9)
            if self.key in order.transfer.TURNS:n=max(n,7)
        dt=min(.235,8.35/max(speed,1e-8),base.shutter or .235)
        # Re-evaluate the entire stock so the additional words and the
        # active paper edge are always sampled at exactly the same times.
        for j,(offset,lut) in enumerate(shutter(n)):
            mat=self.expose(f+offset*dt)
            if j==0:cv2.LUT(mat,lut,dst=self.accum)
            else:
                cv2.LUT(mat,lut,dst=self.work)
                cv2.add(self.accum,self.work,dst=self.accum)
        cv2.LUT(self.accum,TO_CODE,dst=mat)
        return mat


def scored(art,where,a,b,key):
    # The approved 48 kHz score is identical. Excerpt edges alone use short ramps.
    track=PROJECT/"build"/"score-H"/"mix.wav"
    credit=(PROJECT/"public.txt").read_text("utf8").strip()
    stream=EX/(key+"-private.staging.mp4")
    program=(f"atrim=start_sample={a*800}:end_sample={b*800},asetpts=PTS-STARTPTS,"
             f"afade=t=in:start_sample=0:nb_samples=380:curve=hsin,"
             f"afade=t=out:start_sample={(b-a)*800-1152}:nb_samples=1152:curve=hsin")
    cmd=[*FF,"-y",*FLAGS_INPUT,"-i",art,"-threads","1","-i",track,"-map_metadata","-1",
         "-map_chapters","-1","-map","0:v:0","-map","1:a:0","-c:v","copy","-copytb","1",
         "-af",program,"-c:a","aac","-profile:a","aac_low","-threads:a","1","-ar","48000",
         "-ac","2","-b:a","256k","-aac_coder","twoloop",*CHROMA,
         "-metadata","title=Raycast · order proof · private "+key,"-metadata","comment="+credit,
         "-movflags","+faststart+write_colr","-use_editlist","1","-avoid_negative_ts","disabled",*TIMES,stream]
    execute(cmd)
    if probe(stream)["format"]["tags"]["comment"].strip()!=credit:raise ValueError("Check proof credit")
    return stream


def contact(path,d,key):
    pictures=phone(path,d,TABLE)
    board=Image.new("RGB",(4*(352+8)+8,7*(198+26)+8),(48,48,50))
    text=ImageDraw.Draw(board)
    face=ImageFont.truetype(str(PROJECT/"assets"/"Inter.ttf"),14)
    for k,pos in enumerate(TABLE):
        a,b=8+(k%4)*360,8+(k//4)*224
        board.paste(Image.fromarray(pictures[pos]),(a,b))
        text.text((a+2,b+198),str(pos),font=face,fill=(229,228,228))
    board.save(EX/(key+"-decoded.png"))


def turning(path,d,key):
    if key not in order.transfer.TURNS:return
    # Native decoded samples, with the held suffix and full impact region.
    width,height=425,139
    xpan=(width+7)*4+7
    ypan=(height+30)*5+7
    board=Image.new("RGB",(xpan,ypan),(49,49,50))
    labels=ImageDraw.Draw(board)
    typeface=ImageFont.truetype(str(PROJECT/"assets"/"Inter.ttf"),14)
    factor=d["width"]/1920
    for row in range(5):
        guard.budget(EX,10)
        position=1653+4*row
        sample=image_at(path,d,position-FIRST,rgb=True,count=4)
        for column,frame in enumerate(sample):
            crop=Image.fromarray(frame[:round(402*factor),round(345*factor):round(1575*factor)])
            cell=crop.resize((width,height),Image.Resampling.LANCZOS)
            x,y=7+column*(width+7),7+row*(height+30)
            board.paste(cell,(x,y))
            labels.text((x+3,y+height+3),str(position+column),fill=(234,233,229),font=typeface)
        del sample
    board.save(EX/(key+"-frames.png"))


def perform(key,width):
    guard.budget(EX,10)
    if fingerprint(PROJECT/"final.mp4")!=LOCK:raise ValueError("Approved edition changed")
    if key not in (*order.PAIRS,"first",*order.transfer.TURNS):raise ValueError(key)
    quality="preview" if width<1536 else "proof"
    cut=Cut("order-"+key,width,width*9//16,quality,(FIRST,STOP),"leaflet","veryfast" if quality=="preview" else "fast",11)
    lens=Lens(width,key,quality)
    sha=hashlib.sha256()
    for module in (EX/"order.py",EX/"proof.py",EX/"transfer.py"):sha.update(module.read_bytes())
    folder=EX/(key+"-"+str(width)+"-"+sha.hexdigest()[:10])
    folder.mkdir(exist_ok=True)
    clearance=spacing(key)
    if clearance and clearance["contacts"]:raise RuntimeError("The two ink runs touch")
    job=draw_span(cut,lens,folder,FIRST,STOP)
    src=folder/job["file"]
    movie=scored(src,folder,FIRST,STOP,key)
    meta=dict(parts=[{k:v for k,v in job.items() if k!="crc32"}],
              first=FIRST,stop=STOP,cut={"name":"private"},width=cut.width,height=cut.height,
              bytes=movie.stat().st_size,sha256=fingerprint(movie))
    details=dict(name=key,spacing=clearance,master=LOCK,meta=meta,boxes=top_level(movie),tracks=streams(movie,meta),
                 color=header_colors(movie),packets=packet_clock(movie,meta))
    hashes=robust_decode(movie,meta)
    details["seeks"]=verify_seeks(movie,meta,hashes,[0,88,157,191,241,335,STOP-FIRST-1])
    sound=audit(movie,folder,PROJECT/"build"/"score-H",FIRST,STOP,False,False)
    details["audio"]={k:sound[k] for k in ("counts","measured_max_ms","anchor_max_ms","sample_peak")}
    contact(movie,meta,key)
    turning(movie,meta,key)
    write_json(EX/(key+"-proof.json"),details)
    destination=EX/(key+"-private.mp4")
    movie.replace(destination)
    if fingerprint(PROJECT/"final.mp4")!=LOCK:raise ValueError("Check approved edition")
    print("verified",key,destination.name,len(hashes),"pictures",
          len(details["seeks"]),"seeks",details["audio"],meta["sha256"],flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("key")
    p.add_argument("--width",type=int,choices=(960,1280,1920),default=1280)
    args=p.parse_args()
    perform(args.key,args.width)
