"""The fixed 60 Hz editorial clock and the video-only checkpoint writer.
All production work runs inside the studio's shared low-priority queue.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import dataclasses,datetime as dt
import collections,hashlib,json,math,os,statistics
import subprocess as sp
import time,zlib
import cv2
cv2.setNumThreads(1)
import numpy as np
from exposure import Camera,plan
from last import signature_film

FPS=60
SR=48000
TICK=SR//FPS
TOTAL=2700
BUILDS=ROOT/"build"
REVIEW=ROOT/"review"
FLAGS=getattr(sp,"CREATE_NO_WINDOW",0)
FF=("ffmpeg","-hide_banner","-nostdin","-loglevel","warning","-nostats","-xerror")
FLAGS_INPUT=("-threads","1","-filter_threads","1","-filter_complex_threads","1")
# The source is already authored as display RGB code values. The first format
# step only deinterleaves the BGRA channels. Constrain both transfer functions
# identically and perform a single studio-range Rec.709 matrix conversion.
ZCOLOR=("format=gbrp,zscale=rin=full:min=0:pin=1:tin=1:r=limited:m=1:p=1:t=1:"
        "chromal=left:filter=spline36:dither=none,format=yuv420p")
SCOLOR=("scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:"
        "out_h_chr_pos=0:out_v_chr_pos=128:"
        "flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p")
TAG=(",setsar=1,setparams=field_mode=prog:range=tv:"
     "color_primaries=bt709:color_trc=bt709:colorspace=bt709")
CHROMA=("-color_range","tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
        "-chroma_sample_location","left")
TIMES=("-video_track_timescale","60000","-movie_timescale","60000")
PICTURE_SOURCES=(
    "encode.py","exposure.py","ink.py","atlas.py","leaf.py","press.py","opening.py","shorten.py",
    "cuts.py","commands.py","envelope.py","shade.py","bookmark.py","crease.py","desk.py","ray.py","glass.py","stringvoice.py","pressure.py","wirelight.py","positions.py","memory.py","inkbeats.py",
    "editor.py","aperture.py","keymotion.py","plates.py","curve_lens.py","hinge.py","sensors.py","invite.py","message.py","counter.py","spool.py","letterpress.py",
    "again.py","last.py","recent.py",
)
TIMELINE=(0,238,501,869,1053,1295,1498,1618,1727,1847,2037,2236,2484,2590,TOTAL)
NAME="Raycast · Mac shorthand"
ARRANGEMENT="H"


def here():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def fingerprint(path):
    with open(path,"rb") as stream:return hashlib.file_digest(stream,"sha256").hexdigest()


def write_json(path,o):
    partial=path.with_name(path.name+".part")
    partial.write_text(json.dumps(o,indent=2,ensure_ascii=False)+"\n","utf8")
    partial.replace(path)


def read_json(path):
    return json.loads(path.read_text(encoding="utf8"))


def execute(command,cwd=ROOT,timeout=420):
    proc=sp.run([str(x) for x in command],capture_output=True,check=False,timeout=timeout,
                cwd=cwd,creationflags=FLAGS)
    if proc.returncode:
        raise RuntimeError(f"{command[0]} returned {proc.returncode}.\n{proc.stderr.decode('utf8','replace')[-2400:]}")
    return proc


def probe(path,count=False):
    cmd=["ffprobe","-hide_banner","-v","error","-show_streams","-show_format",
         "-show_data_hash","sha256","-of","json"]
    if count:cmd+=["-count_packets"]
    return json.loads(execute([*cmd,path]).stdout)


def check_chapter(path,width,height,count):
    info=probe(path,True)
    if len(info["streams"])!=1:raise ValueError(f"{path.name} must be silent at this stage")
    track=info["streams"][0]
    checks={"codec_name":"h264","profile":"High","pix_fmt":"yuv420p","color_range":"tv",
            "color_primaries":"bt709","color_space":"bt709","color_transfer":"bt709",
            "chroma_location":"left","width":width,"height":height,"field_order":"progressive",
            "r_frame_rate":"60/1","avg_frame_rate":"60/1","time_base":"1/60000",
            "start_pts":0,"duration_ts":count*1000,"sample_aspect_ratio":"1:1",
            "nb_frames":str(count),"nb_read_packets":str(count)}
    mismatch=[(k,v,track.get(k)) for k,v in checks.items() if track.get(k)!=v]
    if mismatch:raise ValueError(f"{path.name} mismatches {mismatch}")
    if not track.get("extradata_hash"):raise ValueError("No H.264 configuration hash")
    return track["extradata_hash"]


@dataclasses.dataclass(frozen=True)
class Cut:
    name:str
    width:int=1920
    height:int=1080
    quality:str="master"
    boundaries:tuple=TIMELINE
    mode:str="leaflet"
    preset:str="fast"
    crf:float=12.5
    matrix:str="zscale"

    @property
    def first(self):return self.boundaries[0]

    @property
    def stop(self):return self.boundaries[-1]

    @property
    def duration(self):return (self.stop-self.first)/60

    def serial(self):
        names=[ROOT/name for name in PICTURE_SOURCES]
        names+=sorted((ROOT/"assets").glob("*.svg"))+sorted((ROOT/"assets").glob("*.ttf"))
        names+=[ROOT/"audio"/"sticks.mp3"]
        ff=execute(["ffmpeg","-version"]).stdout.splitlines()[0].decode("utf8")
        recipe=dict(config=dataclasses.asdict(self),ffmpeg=ff,
                    assets={p.relative_to(ROOT).as_posix():fingerprint(p) for p in names})
        key=hashlib.sha256(json.dumps(recipe,sort_keys=True).encode("utf8")).hexdigest()
        home=BUILDS/(self.name+"-"+key[:12])
        home.mkdir(parents=True,exist_ok=True)
        record=home/"picture.json"
        if not record.exists():write_json(record,dict(key=key,created=here(),picture=recipe))
        return home


def cuts(which):
    if which=="proof":
        return (
            Cut("answer-proof",quality="proof",boundaries=(1718,2078)),
            Cut("open-proof",quality="proof",boundaries=(0,238)),
        )
    if which=="study":
        return (Cut("alternate",quality="proof",boundaries=(1718,2078),mode="soft"),)
    if which=="preview":
        return (Cut("preview",960,540,"preview",TIMELINE,"leaflet","veryfast",14),)
    if which=="master":return (Cut("master",crf=10),)
    raise ValueError(which)


def recipe(cut,a,b,path):
    filters={"zscale":ZCOLOR,"swscale":SCOLOR}[cut.matrix]+TAG
    control=["threads=2","lookahead-threads=1","open-gop=0","sliced-threads=0",
             "force-cfr=1","colorprim=bt709","transfer=bt709","colormatrix=bt709",
             "fullrange=off","aq-mode=2","aq-strength=0.82","deblock=-1,-1",
             "keyint=120","min-keyint=1","scenecut=40","bframes=3","ref=3"]
    if a==2590:
        # Keep the first stationary IDR very clean. Give its exact repeats enough
        # quantizer headroom to use zero residuals rather than crawling edges.
        control.append(f"zones=0,0,q=6/1,{b-a-1},q=25")
    return [*FF,"-y",*FLAGS_INPUT,
            "-f","rawvideo","-pix_fmt","bgra","-video_size",f"{cut.width}x{cut.height}",
            "-framerate","60","-i","pipe:0","-map","0:v:0","-an","-sn","-dn","-map_metadata","-1",
            "-filter:v",filters,"-fps_mode","passthrough","-c:v","libx264","-threads:v","2",
            "-profile:v","high","-level:v","4.2","-preset",cut.preset,"-crf",str(cut.crf),
            "-x264-params",":".join(control),"-pix_fmt","yuv420p",*CHROMA,
            "-movflags","+write_colr",*TIMES,"-f","mp4",str(path)]


def write_all(s,data):
    p=memoryview(data).cast("B")
    while p:
        n=s.write(p)
        if not n:raise RuntimeError("The encoder pipe stopped accepting input")
        p=p[n:]


def draw_span(cut,lens,home,a,b):
    stem=f"part_{a:04d}_{b:04d}"
    path=home/(stem+".mp4")
    log=home/(stem+".log")
    receipt=home/(stem+".json")
    if path.is_file() and receipt.is_file():
        prior=read_json(receipt)
        if prior.get("sha256")==fingerprint(path):
            token=check_chapter(path,cut.width,cut.height,b-a)
            if token!=prior["extradata"]:raise RuntimeError("Changed checkpoint headers")
            print("verified checkpoint",stem,flush=True)
            return prior
    guard.budget(ROOT,10)
    pending=home/(stem+".staging.mp4")
    encoder=recipe(cut,a,b,pending)
    started=here()
    clock=time.perf_counter()
    last_report=clock
    checks=[]
    samples=collections.Counter()
    compute=0.
    draw_count=lens.draws
    with log.open("wb") as errors:
        proc=sp.Popen(encoder,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=errors,bufsize=0,
                      cwd=ROOT,creationflags=FLAGS)
        try:
            for f in range(a,b):
                if (f-a)%40==0:guard.budget(ROOT,10)
                before=lens.draws
                t=time.perf_counter()
                frame=lens.frame(f)
                compute+=time.perf_counter()-t
                taps=lens.draws-before
                checks.append(f"{zlib.crc32(frame):08x}")
                samples[taps]+=1
                write_all(proc.stdin,frame)
                now=time.perf_counter()
                if now-last_report>23:
                    print(cut.name,stem,f+1,"effective fps",round((f+1-a)/(now-clock),2),flush=True)
                    last_report=now
            proc.stdin.close()
            result=proc.wait(timeout=300)
            if result:raise RuntimeError(f"The encoder returned {result}")
        except BaseException as exc:
            if proc.poll() is None:proc.kill()
            proc.wait()
            errors.flush()
            tail=log.read_text("utf8",errors="replace")[-2400:]
            if tail:print(tail,flush=True)
            raise
        finally:
            if not proc.stdin.closed:proc.stdin.close()
    info=log.read_text("utf8",errors="replace")
    if info.strip():
        print(info[-900:],flush=True)
        if "Error parsing" in info or "invalid" in info.lower():
            raise ValueError("One of the requested encoder settings was rejected")
    token=check_chapter(pending,cut.width,cut.height,b-a)
    elapsed=time.perf_counter()-clock
    data=dict(first=a,stop=b,file=path.name,begin=started,end=here(),wall=round(elapsed,3),
              picture_time=round(compute,3),positions=b-a,draws=lens.draws-draw_count,samples=dict(samples),
              bytes=pending.stat().st_size,sha256=fingerprint(pending),extradata=token,crc32=checks)
    pending.replace(path)
    write_json(receipt,data)
    print(cut.name,stem,"draws",data["draws"],"seconds",data["wall"],
          "MiB",round(data["bytes"]/2**20,2),flush=True)
    return data


def mux(cut,home,parts):
    guard.budget(ROOT,10)
    if len(set(part["extradata"] for part in parts))!=1:
        raise RuntimeError("H.264 parameter sets differ. Refusing to combine chapters.")
    if any(p["stop"]!=q["first"] for p,q in zip(parts,parts[1:])):
        raise RuntimeError("Chapter boundaries are not contiguous")
    if parts[0]["first"]!=cut.first or parts[-1]["stop"]!=cut.stop:raise ValueError("Missing range")
    playlist=home/"picture.ffconcat"
    rows=["ffconcat version 1.0"]
    for part in parts:
        assert part["positions"]==part["stop"]-part["first"]
        rows.append(f"file {part['file']}")
        rows.append(f"duration {part['positions']/FPS:.12f}")
    playlist.write_text("\n".join(rows)+"\n","ascii")
    sound=BUILDS/("score-"+ARRANGEMENT)/"mix.wav"
    credit=(ROOT/"public.txt").read_text(encoding="utf8").strip()
    if "1000Handz.com" not in credit:raise ValueError("The required artist credit is missing")
    path=home/"screen.mp4"
    pending=home/"screen.staging.mp4"
    note=NAME if cut.name=="master" else NAME+" · "+cut.name.replace("-"," ")
    program=f"atrim=start_sample={cut.first*TICK}:end_sample={cut.stop*TICK},asetpts=PTS-STARTPTS"
    # The short proofs begin and end inside an existing phrase. Remove the
    # cut-edge steps at those two boundaries. The full composition already
    # has its own opening and final release and bypasses this entirely.
    if cut.first>0:
        program+=",afade=t=in:start_sample=0:nb_samples=360:curve=hsin"
    if cut.stop<TOTAL:
        program+=f",afade=t=out:start_sample={(cut.stop-cut.first)*TICK-1152}:nb_samples=1152:curve=hsin"
    cmd=[*FF,"-y",*FLAGS_INPUT,"-f","concat","-safe","1","-i",playlist,
         "-threads","1","-i",sound,"-map_metadata","-1","-map_chapters","-1",
         "-map","0:v:0","-map","1:a:0","-sn","-dn","-c:v","copy","-copytb","1",
         "-af",program,
         "-c:a","aac","-profile:a","aac_low","-threads:a","1","-ar","48000","-ac","2",
         "-b:a","256k","-aac_coder","twoloop",*CHROMA,
         "-metadata","title="+note,"-metadata","comment="+credit,
         "-metadata:s:v:0","handler_name=Picture","-metadata:s:a:0","handler_name=Music and sound",
         "-movflags","+faststart+write_colr","-use_editlist","1","-avoid_negative_ts","disabled",*TIMES,pending]
    proc=execute(cmd)
    if proc.stderr.strip():
        (home/"mux.log").write_bytes(proc.stderr)
        print("mux",proc.stderr.decode("utf8","replace")[-1400:],flush=True)
    file=probe(pending,True)
    if len(file["streams"])!=2:raise ValueError("Unexpected streams")
    v,a=file["streams"]
    n=cut.stop-cut.first
    checks=[
        (v["nb_read_packets"],str(n)),(v["duration_ts"],n*1000),(v["time_base"],"1/60000"),
        (a["duration_ts"],n*TICK),(a["time_base"],"1/48000"),
        (v["start_pts"],0),(a["start_pts"],0),
        (file["format"]["tags"]["title"],note),(file["format"]["tags"]["comment"].strip(),credit),
    ]
    failures=[item for item in checks if item[0]!=item[1]]
    if failures:raise ValueError(("Joined timeline mismatch",failures))
    data=dict(cut=dataclasses.asdict(cut),first=cut.first,stop=cut.stop,duration=cut.duration,
              parts=[{k:v for k,v in p.items() if k!="crc32"} for p in parts],
              scope=home.name,master=path.name,mix=sound.parent.name,mix_sha256=fingerprint(sound),
              bytes=pending.stat().st_size,sha256=fingerprint(pending),time=here(),
              width=cut.width,height=cut.height,frame_rate=FPS,audio_rate=SR)
    pending.replace(path)
    write_json(home/"assembled.json",data)
    write_json(BUILDS/(cut.name+"-current.json"),data)
    print("assembled",cut.name,data["sha256"],data["bytes"],flush=True)
    return path


def render(cut):
    home=cut.serial()
    guard.budget(ROOT,10)
    print(cut.name,here(),home.name,flush=True)
    lens=Camera(cut.width,cut.height,cut.quality,lambda c,t:signature_film(c,t,mode=cut.mode))
    parts=[]
    for a,b in zip(cut.boundaries,cut.boundaries[1:]):
        parts.append(draw_span(cut,lens,home,a,b))
    return mux(cut,home,parts)


def current(name):
    data=read_json(BUILDS/(name+"-current.json"))
    scope=BUILDS/data["scope"]
    path=scope/data["master"]
    if data["sha256"]!=fingerprint(path):raise RuntimeError("The staged master changed")
    return path,data
