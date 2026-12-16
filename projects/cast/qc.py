"""Independent delivery checks. Movie decoding always runs in the shared queue."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import struct,re,shutil
import json
from collections import Counter
import zlib,math
from PIL import Image,ImageDraw
from encode import *
from soundcheck import audit


def top_level(path):
    atoms=[]
    size=path.stat().st_size
    with path.open("rb") as f:
        while f.tell()<size:
            pos=f.tell()
            hdr=f.read(8)
            if len(hdr)!=8:raise ValueError("Truncated MP4 header")
            length,name=struct.unpack(">I4s",hdr)
            if length==1:length=struct.unpack(">Q",f.read(8))[0]
            elif length==0:length=size-pos
            if length<8 or pos+length>size:raise ValueError("MP4 box exceeds file length")
            atoms.append(dict(tag=name.decode("ascii"),start=pos,size=length))
            f.seek(pos+length)
    tags=[q["tag"] for q in atoms]
    if tags.index("moov")>=tags.index("mdat"):raise ValueError("Movie is not faststart")
    return atoms


def streams(path,data):
    info=probe(path,True)
    if len(info["streams"])!=2:raise ValueError("Expected one picture and one audio stream")
    v,a=info["streams"]
    n=data["stop"]-data["first"]
    if data["bytes"]!=path.stat().st_size:raise ValueError("Size mismatch")
    if len({piece["extradata"] for piece in data["parts"]})!=1:raise ValueError("Inconsistent AVCC headers")
    timeline=[("video",v,
        {"codec_type":"video","codec_name":"h264","profile":"High","width":data["width"],"height":data["height"],
         "sample_aspect_ratio":"1:1","display_aspect_ratio":"16:9","pix_fmt":"yuv420p",
         "field_order":"progressive","color_range":"tv","color_space":"bt709","color_primaries":"bt709",
         "color_transfer":"bt709","chroma_location":"left","start_pts":0,"time_base":"1/60000",
         "duration_ts":n*1000,"r_frame_rate":"60/1","avg_frame_rate":"60/1",
         "nb_frames":str(n),"nb_read_packets":str(n)}),
        ("audio",a,{"codec_type":"audio","codec_name":"aac","profile":"LC","sample_rate":"48000",
                    "channels":2,"channel_layout":"stereo","start_pts":0,"time_base":"1/48000","duration_ts":n*TICK})]
    wrong=[]
    summary={}
    for key,stream,expected in timeline:
        wrong.extend((key,k,stream.get(k),ex) for k,ex in expected.items() if stream.get(k)!=ex)
        summary[key]={k:stream.get(k) for k in (*expected,"bit_rate","start_time","duration","extradata_hash")}
    if wrong:raise ValueError(("Stream settings",wrong))
    fmt=info["format"]
    if abs(float(fmt["duration"])-n/FPS)>2e-6 or float(fmt["start_time"])!=0:
        raise ValueError("Unexpected player range")
    if int(a["bit_rate"])<180000:raise ValueError("The AAC stream is too small")
    if data["cut"]["name"]=="master" and path.stat().st_size>85*2**20:
        raise ValueError("The delivered master exceeds the agreed size target")
    tags=fmt.get("tags",{})
    if "1000Handz.com" not in tags.get("comment",""):raise ValueError("Missing music attribution")
    if any(item in json.dumps(tags,ensure_ascii=False).lower() for item in ("users","projects/cast","d:/","codex")):
        raise ValueError("Remove private metadata")
    summary.update(title=tags.get("title"),comment=tags.get("comment"),seconds=float(fmt["duration"]))
    return summary


def packet_clock(path,data):
    args=["ffprobe","-v","error","-show_packets","-show_entries",
          "packet=stream_index,pts,dts,duration,flags,side_data_list:packet_side_data=side_data_type,skip_samples,discard_padding",
          "-of","json",path]
    payload=json.loads(execute(args).stdout)["packets"]
    video=[p for p in payload if p["stream_index"]==0]
    audio=[p for p in payload if p["stream_index"]==1]
    n=data["stop"]-data["first"]
    if len(video)!=n or len(audio)<1:raise ValueError("Missing packets")
    if sorted(p["pts"] for p in video)!=list(range(0,n*1000,1000)):
        raise ValueError("H.264 presentation timestamps are not exactly 60 Hz")
    if set(p["duration"] for p in video)!={1000}:raise ValueError("Unequal frame time")
    if set(b["dts"]-a["dts"] for a,b in zip(video,video[1:]))!={1000}:raise ValueError("Discontinuous decode clock")
    keys=sorted(p["pts"]//1000 for p in video if "K" in p["flags"])
    joins=[p["first"]-data["first"] for p in data["parts"]]
    if not set(joins).issubset(keys):raise ValueError("A chapter lacks a key picture")
    gap=max(b-a for a,b in zip(keys,keys[1:]+[n]))
    if gap>120:raise ValueError("Long GOP")
    if any(b["pts"]!=a["pts"]+a["duration"] for a,b in zip(audio,audio[1:])):
        raise ValueError("AAC presentation discontinuity")
    first,last=audio[0],audio[-1]
    leading=max([s.get("skip_samples",0) for s in first.get("side_data_list",[])]+[0])
    if first["pts"]+leading!=0:raise ValueError(("AAC priming is exposed",first))
    tail=last["pts"]+last["duration"]
    if tail!=n*TICK:raise ValueError(("AAC tail",tail,n*TICK))
    return dict(video=len(video),audio=len(audio),picture_stride=1000,maximum_gop=gap,
                keys=keys,chapters=joins,first_dts=video[0]["dts"],priming_samples=leading,
                first_audio_pts=first["pts"],first_audible_pts=first["pts"]+leading,
                audio_end_pts=tail,video_end_pts=n*1000)


def robust_decode(path,data):
    # Decode every AVC frame with strict decoder errors, preserving presentation
    # order and using an unscaled hash of all three native planes.
    args=[*FF,"-err_detect","explode","-threads:v","2","-i",path,"-map","0:v:0","-an","-sn","-dn",
          "-threads:v","1","-c:v","rawvideo","-pix_fmt","yuv420p","-fps_mode","passthrough",
          "-f","framehash","-hash","CRC32","pipe:1"]
    proc=execute(args,timeout=1400)
    if proc.stderr.strip():raise RuntimeError(proc.stderr.decode("utf8","replace")[-1800:])
    text=proc.stdout.decode("ascii")
    if not re.search(r"#tb\s+0:\s+1/60",text):raise ValueError("Decoder changed the time base")
    n=data["stop"]-data["first"]
    size=data["width"]*data["height"]*3//2
    checks=[]
    for row in text.splitlines():
        if not row or row[0]=="#":continue
        stream,dts,pts,duration,packet,checksum=(part.strip() for part in row.split(","))
        if [int(dts),int(pts),int(duration),int(packet)]!=[len(checks),len(checks),1,size]:
            raise ValueError("Raw picture cadence mismatch at "+row[:90])
        checks.append(checksum.lower().removeprefix("0x").zfill(8))
    if len(checks)!=n:raise RuntimeError((len(checks),n,"Wrong decoded count"))
    return checks


def repeat_spans(values):
    out=[]
    start=0
    for i in range(1,len(values)+1):
        if i==len(values) or values[i]!=values[i-1]:
            if i-start>=2:out.append([start,i])
            start=i
    return out


def source_check(home,data,decoded):
    source=[]
    counters=Counter()
    for chunk in data["parts"]:
        receipt=read_json((home/chunk["file"]).with_suffix(".json"))
        source+=receipt["crc32"]
        counters.update({int(k):v for k,v in receipt["samples"].items()})
    if len(source)!=len(decoded):raise ValueError("Encoder input coverage")
    runs=repeat_spans(decoded)
    before=repeat_spans(source)
    ahead=[]
    for i in range(1,len(source)):
        if decoded[i]==decoded[i-1] and source[i]!=source[i-1]:
            ahead.append(i)
    tail=2590-data["first"]
    report=dict(count=len(source),simulation_samples=dict(counters),unique_inputs=len(set(source)),
                unique_decoded=len(set(decoded)),input_holds=before,decoded_holds=runs,
                same_after_quantization=ahead)
    if tail>=0 and data["stop"]==TOTAL:
        if len(set(source[tail:]))!=1:raise ValueError("A moving source position entered the end lock")
        report.update(stationary_start=tail,stationary_frames=len(source)-tail,
                      stationary_decoded_variants=len(set(decoded[tail:])))
    return report


def image_at(path,data,position,rgb=False,count=1):
    w,h=data["width"],data["height"]
    if position<0 or position+count>data["stop"]-data["first"]:raise ValueError("Check the seek target")
    # Seek just below the exact sample time. No timestamp rounding can cross
    # the requested picture. Match its raw hash to the independent linear pass.
    seek=max(0,(position-.19)/FPS)
    filt=[]
    if rgb:
        filt=["-filter:v",
            "zscale=rin=limited:min=1:pin=1:tin=1:chromalin=left:r=full:m=0:p=1:t=1:filter=spline36,"
            "format=gbrp,format=rgb24"]
    args=[*FF,*FLAGS_INPUT,"-ss",f"{seek:.10f}","-err_detect","explode","-i",path,"-map","0:v:0",
          "-an","-sn","-dn","-frames:v",str(count),*filt,"-fps_mode","passthrough","-threads:v","1",
          "-pix_fmt","rgb24" if rgb else "yuv420p","-c:v","rawvideo","-f","rawvideo","pipe:1"]
    proc=execute(args)
    size=w*h*3 if rgb else w*h*3//2
    if len(proc.stdout)!=size*count:raise ValueError(("seek length",len(proc.stdout),size*count))
    if rgb:return np.frombuffer(proc.stdout,np.uint8).reshape(count,h,w,3)
    return np.frombuffer(proc.stdout,np.uint8).reshape(count,size)


def verify_seeks(path,data,checks,samples):
    status=[]
    seen=set()
    for pos in samples:
        if pos in seen:continue
        if pos<0 or pos>=len(checks):continue
        seen.add(pos)
        raw=image_at(path,data,pos)[0]
        link=f"{zlib.crc32(raw):08x}"
        ok=checks[pos]==link
        status.append(dict(frame=pos,hash=link,decoded=checks[pos],equal=ok))
        if not ok:raise RuntimeError(("seek mismatch",status[-1]))
        if len(seen)%7==0:guard.budget(ROOT,10)
    return status


def lock(path,data,checks):
    if data["stop"]!=TOTAL:return {}
    w,h=data["width"],data["height"]
    f=2590-data["first"]
    if f<0:return {}
    first=image_at(path,data,f)[0]
    end=image_at(path,data,len(checks)-1)[0]
    def footprint(raw):
        y=raw[:w*h].reshape(h,w)
        u=raw[w*h:w*h+w*h//4].reshape(h//2,w//2)
        v=raw[w*h+w*h//4:].reshape(h//2,w//2)
        bg=np.array([np.median(n[:20,:20]) for n in (y,u,v)])
        yy,xx=np.nonzero(y>float(bg[0])+20)
        l,t,r,d=int(xx.min()),int(yy.min()),int(xx.max())+1,int(yy.max())+1
        center=[(l+r-w)/2,(t+d-h)/2]
        return dict(box=[l,t,r,d],offset=center,background_codes=bg.astype(int).tolist(),
                    ink_pixels=len(yy))
    reports=[footprint(item) for item in (first,end)]
    for rep in reports:
        if max(map(abs,rep["offset"]))>1.:raise ValueError(("Brand offset",rep))
    # Confirm the complete span on all planes. In normal delivery every
    # position in the final hold has exactly one raw YUV checksum.
    variants=sorted(set(checks[f:]))
    detail=dict(first=f,last=len(checks)-1,count=len(checks)-f,geometry=reports,variants=len(variants))
    if len(variants)>1:
        examined=set()
        deviations=[]
        for i,k in enumerate(checks[f:],start=f):
            if k in examined:continue
            examined.add(k)
            alt=image_at(path,data,i)[0]
            dif=cv2.absdiff(first,alt)
            deviations.append(dict(frame=i,max_delta=int(np.max(dif)),samples_over_two=int(np.count_nonzero(dif>2))))
            if len(examined)%10==0:guard.budget(ROOT,10)
        detail["deviations"]=deviations
    return detail


def header_colors(path):
    # The first coded SPS and the MP4 colr atom must both declare limited-range
    # Rec.709. The checkpoint writer compares the remaining AVCC configurations.
    cmd=["ffmpeg","-v","trace","-nostdin","-hide_banner","-threads","1","-i",path,
         "-map","0:v:0","-frames:v","1","-c:v","copy","-an","-bsf:v","trace_headers","-f","null","-"]
    log=execute(cmd).stderr.decode("utf8","replace")
    mp4=re.search(r"nclx:\s+pri\s+(\d+)\s+trc\s+(\d+)\s+matrix\s+(\d+)\s+full\s+(\d+)",log)
    if mp4 is None:raise ValueError("Missing MP4 nclx values")
    box=[int(x) for x in mp4.groups()]
    sps=[]
    for field in ("colour_primaries","transfer_characteristics","matrix_coefficients","video_full_range_flag"):
        m=re.search(r"trace_headers @ [^\n]+\]\s+\d+\s+"+field+r"\s+[01]+\s+=\s+(\d+)",log)
        if m is None:raise ValueError(("Missing SPS field",field))
        sps.append(int(m[1]))
    if box!=[1,1,1,0] or sps!=[1,1,1,0]:raise ValueError(("Color mismatch",box,sps))
    return dict(order=["primaries","transfer","matrix","full_range"],nclx=box,sps=sps)


def permanent_report_path(path):
    folder=path.parent/"checks"
    folder.mkdir(exist_ok=True)
    return folder


def qc(name,listen=True):
    path,data=current(name)
    home=path.parent
    folder=permanent_report_path(path)
    guard.budget(ROOT,10)
    report=dict(name=name,sha256=data["sha256"],bytes=data["bytes"],
                boxes=top_level(path),streams=streams(path,data),colors=header_colors(path))
    report["packets"]=packet_clock(path,data)
    checks=robust_decode(path,data)
    write_json(folder/"raw-hashes.json",checks)
    report["cadence"]=source_check(home,data,checks)
    full=data["first"]==0 and data["stop"]==TOTAL
    last=len(checks)-1
    targets=report["packets"]["chapters"]+[last]
    if full:targets+=[103,362,738,970,1162,1637,1663,1670,1922,1934,2054,2357,2371,2588]
    else:targets+=[len(checks)//2,last-2,122-data["first"],1932-data["first"]]
    report["seeks"]=verify_seeks(path,data,checks,targets)
    report["lock"]=lock(path,data,checks)
    print("verified strict picture",name,len(checks),"frames",len(report["seeks"]),"seeks",
          "lock variants",report["lock"].get("variants"),flush=True)
    sound=audit(path,folder,BUILDS/data["mix"],data["first"],data["stop"],full,listen)
    report["mix"]={k:sound[k] for k in ("bitrate","presented_samples","counts","mono_counts","measured_max_ms",
                                        "anchor_max_ms","sample_peak","loudness","k_meter","k_meter_dual_mono") if k in sound}
    write_json(folder/"verification.json",report)
    return report


def poster(name,frame,target):
    path,data=current(name)
    pos=frame-data["first"]
    if name!="master":raise ValueError("Choose the exact final master")
    proof=read_json(permanent_report_path(path)/"raw-hashes.json")
    seek=verify_seeks(path,data,proof,[pos])
    arr=image_at(path,data,pos,rgb=True)[0]
    pic=Image.fromarray(arr)
    pic.save(target,quality=96,subsampling=0,optimize=True)
    result=dict(frame=frame,position=pos,crc32=seek[0]["hash"],bytes=target.stat().st_size,
                sha256=fingerprint(target),file=target.name,source_sha256=fingerprint(path))
    write_json(permanent_report_path(path)/"poster.json",result)
    return result
