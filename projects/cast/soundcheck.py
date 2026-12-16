"""Independent decode and onset checks for the mixed AAC program.
A direct match always compares the decoded track with the isolated, edited
gesture or a separate excerpt of the arranged music before summation.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,math
from encode import *
from score import meter,amp,level,stage
import soundfile as sf
from scipy import signal


def decode_sound(path,samples):
    args=[*FF,*FLAGS_INPUT,"-i",path,"-map","0:a:0","-vn","-sn","-dn","-threads:a","1",
          "-ar","48000","-ac","2","-c:a","pcm_f32le","-f","f32le","pipe:1"]
    raw=np.frombuffer(execute(args).stdout,np.float32).reshape(-1,2)
    if not samples<=len(raw)<=samples+1024:raise ValueError((len(raw),samples,"AAC samples"))
    x=raw[:samples]
    if not np.isfinite(x).all():raise ValueError("Non-finite sound")
    return x,dict(decoded_samples=len(raw),presented_samples=len(x),codec_tail=len(raw)-len(x))


def loudness(path,samples):
    meas=f"atrim=end_sample={samples},loudnorm=I=-14.5:TP=-1.2:LRA=10:print_format=json"
    cmd=["ffmpeg","-v","info","-hide_banner","-nostats","-nostdin",*FLAGS_INPUT,
         "-i",path,"-map","0:a:0","-vn","-sn","-dn","-af",meas,"-f","null","-"]
    log=execute(cmd).stderr.decode("utf8","replace")
    k=log.rindex("{")
    data=json.JSONDecoder().raw_decode(log[k:])[0]
    return {k:float(v) for k,v in data.items() if k.startswith("input_")}


def listens(path,x):
    folder=path/"listen"
    folder.mkdir(exist_ok=True)
    stereo=signal.resample_poly(x,1,2,axis=0).astype(np.float32)
    mono=stereo.mean(axis=1)
    peak=max(1,float(np.max(np.abs(stereo))))
    for word,y,step in (("stereo",stereo,180000),("mono",mono,360000),("quiet",mono*.19953,360000)):
        for i,k in enumerate(range(0,len(y),step)):
            sf.write(folder/f"{word}_{i}.wav",y[k:k+step]/peak,24000,subtype="PCM_16")
    return {"rate":24000,"attenuation_db":round(-20*math.log10(peak),3),
            "quiet_additional_db":-14,"mono":"arithmetic mean of the two channels"}


def rhythm(program,score_home,first,details=False):
    """Preserve weak and ambiguous evidence. Never promote a hit based on a grid."""
    direct=[]
    prompt=[]
    extra=[]
    stop=first+len(program)//TICK
    if details:
        scalar=program.mean(axis=1)
        thin=np.stack([scalar,scalar],axis=1)
    notes=read_json(score_home/"report.json")
    for item in notes["contacts"]:
        f=item["frame"]
        if not first<=f<stop:continue
        take,sr=sf.read(score_home/item["reference"],dtype="float32",always_2d=True)
        assert sr==SR
        actual=stage.find_hit(program,take,(f-first)/FPS,item["hit"]/SR)
        action=dict(frame=f-first,action=item["action"])
        row=dict(**action,delay_ms=actual["delay_ms"],correlation=actual["correlation"],evidence=actual["evidence"])
        direct.append(row)
        prompt.append(action)
        metric=dict(**item,decoded=actual)
        if details:
            # Mono is a second, more stringent test. It is never substituted for
            # the results of the primary stereo comparison.
            signal_mono=take.mean(axis=1)
            comp=np.stack([signal_mono,signal_mono],axis=1)
            metric["mono"]=stage.find_hit(thin,comp,(f-first)/FPS,item["hit"]/SR)
        extra.append(metric)
    assert direct==sorted(direct,key=lambda q:q["frame"])
    return prompt,direct,extra


def anchors(program,start,source):
    """Detect any whole-track shift against independent pre-AAC centers."""
    before,sr=sf.read(source,dtype="float32",always_2d=True)
    assert sr==SR
    out=[]
    for loc in sorted(set([.15,min(.901,len(program)/SR*.43),len(program)/SR-.25]+list(np.arange(3,len(program)/SR-.4,4.0)))):
        index=round(loc*SR)
        source_i=start*TICK+index
        lead=.088
        ref=before[source_i-round(lead*SR):source_i+round(.291*SR)]
        m=stage.find_hit(program,ref,float(index/SR),lead,.07)
        out.append(dict(second=round(float(loc),5),**m))
    return out


def stereo_check(arr):
    pairs=[]
    for start in range(0,len(arr),SR):
        frag=arr[start:start+SR]
        left=frag[:,0].astype(np.float64)
        right=frag[:,1].astype(np.float64)
        coh=left.dot(right)/max(1e-14,math.sqrt(left.dot(left)*right.dot(right)))
        fold=level(.5*(left+right))-level(frag)
        pairs.append(dict(second=start//SR,correlation=round(float(coh),4),mono_change_db=round(float(fold),3)))
    low=min(row["correlation"] for row in pairs)
    worst=min(row["mono_change_db"] for row in pairs)
    return dict(minimum=low,max_fold_loss_db=-worst,seconds=pairs)


def edges(x):
    # Channel peaks and RMS in actual last milliseconds, no playback normalization.
    n=len(x)
    rows=[]
    for left,right in ((0,.009),(0,.030),(.03,.100),(0,.20),(0,1.0)):
        a,b=round(left*SR),round(right*SR)
        row=dict(start_ms=round(left*1000),end_ms=round(right*1000))
        for word,z in (("head",x[a:b]),("tail",x[n-b:n-a])):
            row[word]=dict(peak_dbfs=round(float(amp(z)),3),rms=round(float(level(z)),3))
        rows.append(row)
    recent=[]
    for k in range(18):
        w=x[n-(k+1)*4800:n-k*4800]
        recent.append(round(float(level(w)),3))
    return dict(intervals=rows,last_18_tenths_dbfs=recent[::-1])


def audit(path,folder,score_home,first=0,stop=TOTAL,full=True,listen=True):
    guard.budget(ROOT,10)
    folder.mkdir(exist_ok=True,parents=True)
    samples=(stop-first)*TICK
    x,counts=decode_sound(path,samples)
    sound=probe(path)["streams"]
    a=next(item for item in sound if item.get("codec_type")=="audio")
    if a["codec_name"]!="aac" or a["sample_rate"]!="48000" or a["channels"]!=2:raise ValueError(a)
    if a["start_pts"]!=0 or a["duration_ts"]!=samples:raise ValueError("Bad audio timing")
    cue,matches,metrics=rhythm(x,score_home,first,full)
    source=score_home/"mix.wav"
    alignment=anchors(x,first,source)
    results=collections.Counter(o["evidence"] for o in matches)
    mono=collections.Counter(o["mono"]["evidence"] for o in metrics) if full else {}
    shifted=[o["delay_ms"] for o in matches if o["evidence"]=="match"]
    delta=max(map(abs,shifted),default=None)
    align=max(abs(o["delay_ms"]) for o in alignment)
    report=dict(file=path.name,sha256=fingerprint(path),codec=a["codec_name"],profile=a["profile"],
                bitrate=int(a["bit_rate"]),**counts,source_sha256=fingerprint(source),
                counts=dict(results),mono_counts=dict(mono),measured_max_ms=delta,anchor_max_ms=align,
                anchors=alignment,sample_peak=round(float(amp(x)),4),stereo=stereo_check(x),
                edges=edges(x),contact_results=metrics)
    if full:
        assert (first,stop)==(0,TOTAL)
        report["loudness"]=loudness(path,samples)
        report["k_meter"]=round(meter(x),4)
        report["k_meter_dual_mono"]=round(meter(np.repeat(x.mean(axis=1)[:,None],2,axis=1)),4)
    if listen:report["audition"]=listens(folder,x)
    write_json(folder/"cues.json",cue)
    write_json(folder/"matches.json",matches)
    write_json(folder/"sound.json",report)
    missing=[o["frame"] for o in matches if o["evidence"]!="match"]
    print("AAC",path.name,report.get("loudness"),"contacts",dict(results),"delay",delta,"no direct",missing,
          "mono",dict(mono),"whole track shift",align,flush=True)
    if align>.125:raise RuntimeError("The AAC track is not sample-aligned to the mix")
    if full:
        p=report["loudness"]
        if not -15<=p["input_i"]<=-14 or p["input_tp"]>-1.2:raise ValueError(p)
    return report


def audition_aac(version):
    home=BUILDS/("score-"+version)
    target=home/"monitor"
    target.mkdir(exist_ok=True)
    m4a=target/"check.m4a"
    execute([*FF,"-y",*FLAGS_INPUT,"-i",home/"mix.wav","-vn","-sn","-dn","-map_metadata","-1",
             "-c:a","aac","-profile:a","aac_low","-threads:a","1","-ar","48000","-ac","2","-b:a","256k",
             "-aac_coder","twoloop","-movflags","+faststart","-movie_timescale","60000",
             "-use_editlist","1","-avoid_negative_ts","disabled",m4a])
    return audit(m4a,target,home,full=True,listen=True)


if __name__=="__main__":
    for key in sys.argv[1:]:
        assert key in ("C","D","E","F","G","H")
        if not (BUILDS/("score-"+key)/"mix.wav").exists():
            import assembly
            assembly.perform(key)
        audition_aac(key)
