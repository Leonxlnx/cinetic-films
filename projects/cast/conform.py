"""Conform the selected title to the two consecutive closed picture groups.

The approved movie, source and soundtrack are sealed under earlier. The
approved experimental change spans two groups of pictures and leaves the
surrounding encoded picture samples and AAC track intact. This is a fixed
edition renderer. For further creative changes use build.py.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

import json
from collections import Counter
import shutil
import numpy as np
import soundfile as sf
from encode import (ROOT,BUILDS,cuts,read_json,write_json,fingerprint,execute,FF,CHROMA,
                    TIMES,FLAGS_INPUT,check_chapter,here,SR,FPS)
from qc import robust_decode
from exposure import resting,plan

OLD=ROOT/"earlier"
ARCH=read_json(OLD/"FROZEN.json")
BEFORE=read_json(OLD/"build"/"master-current.json")
BEFORE_HOME=OLD/"build"/BEFORE["scope"]
SCORE=BUILDS/"score-H"
ALTERED=((1618,1727),(1727,1847))
EDITION={
    "encode.py": "a284891ca4b2f6f2b5424a924bc9304fecb29b60388fab8f4b20029f565f58e9",
    "plates.py": "89cc9cfee372afc1b027e7af2e33c502ee79c5b4f333c58a4cfad059e38b40b6",
    "invite.py": "8b2e436e243a9965f7878d60a3f79d9c86e2fec9f0a71f800c92e8eaec4fb0a2",
    "exposure.py": "4a847716ced13354596c238b286be0e7caec4e81291bb24ea8ae479aa97e3619",
    "recent.py": "9833e8d88d5f86dae5e4b3f8bf619624a7b9d0d7b7499234239cc9966073eecd",
    "assembly.py": "5ed7d38ca43aea13df46d214a95be6f668475aef49607d849f8db217a9df09fa",
    "edit.json": "1801209665136bddd9ff7ff2c3819c7cfc8f8374a3fabbedb626439fda77da84",
    "details.json": "8258a226a9e94c03dfcdb3bf7f09bbfdc27c4e3f1aeeffb74fd773ea4bae57a6",
    "public.txt": "b7462284751379ce1514d4e93f6279e4426550b31cc99abfb193e0f830068231"
}
LOCK="650fc482fef2d52528a987ec85ab4f6a7b814d8dfd7cae666d074af5d708ec1e"


def protected(f):
    return not any(a<=f<b for a,b in ALTERED)


def original(name):
    item=OLD/name
    if fingerprint(item)!=ARCH["files"][item.relative_to(OLD).as_posix()]:
        raise RuntimeError("Archive mismatch "+str(name))
    return item


def source(home):
    if fingerprint(original("final.mp4"))!=LOCK:raise ValueError("Check approved edition")
    for name,value in EDITION.items():
        if fingerprint(ROOT/name)!=value:raise RuntimeError("Use build.py with revised source "+name)
    current=read_json(home/"picture.json")["picture"]
    prior=read_json(original(BEFORE_HOME/"picture.json"))["picture"]
    for k,item in current["assets"].items():
        if item!=EDITION.get(k,prior["assets"].get(k)):
            raise ValueError("Unexpected rendering input "+k)
    for k,v in current["config"].items():
        if k!="boundaries" and v!=prior["config"][k]:raise ValueError("Codec setting changed")
    if current["ffmpeg"]!=prior["ffmpeg"]:raise ValueError("Use build.py for another FFmpeg release")
    if fingerprint(SCORE/"mix.wav")!=BEFORE["mix_sha256"]:
        raise ValueError("Keep the approved program unchanged")
    return current


def sample_counts(a,b):
    # Both reused cuts start in live motion. No static run crosses the boundary.
    stop=None
    counts=Counter()
    for f in range(a,b):
        ready=resting(f)
        taps=0 if ready is not None and stop==ready else plan(f,1.,"master").samples
        counts[taps]+=1
        stop=ready
    return dict(counts)


def trim(home,old,a,b,m,hashes):
    """Stream-copy a clean closed group at its original access picture."""
    stem=f"part_{a:04d}_{b:04d}"
    text=home/(stem+".json")
    out=home/(stem+".mp4")
    pending=home/(stem+".staging.mp4")
    jump=a-m["first"]
    if jump not in (0,120):raise ValueError("Access location")
    pre=[] if jump==0 else ["-ss",f"{jump/60:.12f}"]
    execute([*FF,"-y",*FLAGS_INPUT,*pre,"-i",old,"-map_metadata","-1","-map_chapters","-1",
          "-map","0:v:0","-sn","-an","-dn","-frames:v",str(b-a),"-c:v","copy","-copytb","1",
          *CHROMA,"-movflags","+write_colr","-use_editlist","1","-avoid_negative_ts","disabled",
          *TIMES,pending])
    header=check_chapter(pending,1920,1080,b-a)
    if header!=m["extradata"]:raise RuntimeError("GOP header changed")
    raw=robust_decode(pending,dict(width=1920,height=1080,first=a,stop=b))
    if raw!=hashes[a:b]:raise RuntimeError("GOP decode changed")
    receipt=read_json(original(old.with_suffix(".json")))
    counts=sample_counts(a,b)
    entire=sample_counts(m["first"],m["stop"])
    recovered={int(k):v for k,v in receipt["samples"].items()}
    if entire!=recovered:raise ValueError(("Sample clocks differ",entire,recovered))
    data=dict(first=a,stop=b,file=out.name,begin=m["begin"],end=m["end"],
              wall=0.,picture_time=0.,positions=b-a,draws=sum(k*v for k,v in counts.items()),
              samples=counts,bytes=pending.stat().st_size,sha256=fingerprint(pending),extradata=header,
              crc32=receipt["crc32"][jump:jump+b-a],
              preserved_from=m["sha256"],method="closed group stream copy",copied=here())
    pending.replace(out)
    write_json(text,data)
    print("verified closed group",a,b,data["draws"],flush=True)


def preserve(home):
    original_hashes=read_json(original(BEFORE_HOME/"checks"/"raw-hashes.json"))
    before=BEFORE["parts"]
    cut=cuts("master")[0]
    for a,b in zip(cut.boundaries,cut.boundaries[1:]):
        if (a,b) in ALTERED:continue
        guard.budget(ROOT,10)
        m=next(p for p in before if p["first"]<=a and b<=p["stop"])
        old=original(BEFORE_HOME/m["file"])
        if m["first"]!=a or m["stop"]!=b:
            trim(home,old,a,b,m,original_hashes)
            continue
        for item in (old,original(old.with_suffix(".json"))):
            dst=home/item.name
            if dst.exists() and fingerprint(dst)==fingerprint(item):continue
            if dst.exists():raise RuntimeError("Unexpected existing chapter "+dst.name)
            shutil.copyfile(item,dst)
            if fingerprint(dst)!=fingerprint(item):raise RuntimeError("Copy verification failed")
    print("preserved",sum(protected(i) for i in range(2700)),"positions",flush=True)


def reference():
    """Add only an isolated reference. Never regenerate or replace the program WAV."""
    import assembly
    from score import stage
    old=SCORE.relative_to(ROOT)
    report=read_json(original(old/"report.json"))
    previous={int(r["frame"]):r for r in report["contacts"]}
    music,effects,takes=assembly.perform("H",inspect=True)
    del music,effects
    contact=[r for r in takes if r[0]==1670]
    if len(contact)!=1 or len(takes)!=len(previous)+1:raise RuntimeError("Check the score changes")
    for f,label,kind,x,h,offset in takes:
        if f==1670:continue
        rec=previous[f]
        path=original(old/rec["reference"])
        saved,rate=sf.read(path,dtype="float32",always_2d=True)
        if not (rate==SR and h==rec["hit"] and rec["kind"]==kind and label==rec["action"]
                and np.array_equal(saved,x.astype(np.float32))):
            raise RuntimeError(("Reference changed",f))
    f,label,kind,take,h,offset=contact[0]
    output=SCORE/f"contact-{f:04d}.wav"
    sf.write(output,take,SR,subtype="FLOAT")
    paired,rate=sf.read(output,dtype="float32",always_2d=True)
    sample=dict(frame=f,action=label,reference=output.name,hit=h,kind=kind,source_attack_ms=round(offset/48,3))
    mix,sr=sf.read(SCORE/"mix.wav",dtype="float32",always_2d=True)
    if rate!=SR or sr!=SR:raise ValueError("Source rate")
    hit=stage.find_hit(mix,paired,f/FPS,h/SR)
    report["contacts"]=sorted(report["contacts"]+[sample],key=lambda q:q["frame"])
    report["check"]=sorted(report["check"]+[[f,hit]],key=lambda q:q[0])
    write_json(SCORE/"report.json",report)
    if fingerprint(SCORE/"mix.wav")!=BEFORE["mix_sha256"]:raise RuntimeError("Program changed")
    print("verified all archived takes and program. New isolated cue",f,offset/48,hit,flush=True)
    return dict(approved=BEFORE["mix_sha256"],isolated=sample,mix_check=hit)


def prepare():
    guard.budget(ROOT,10)
    home=cuts("master")[0].serial()
    source(home)
    preserve(home)
    info=reference()
    import separation,preflight
    preflight.copy_check()
    preflight.registration()
    preflight.handoff()
    preflight.logos()
    preflight.clocks()
    gap=separation.run()
    if gap["contacts"] or gap["minimum"][0]<10 or gap["top"][0]<38:raise ValueError("Check fi clearance")
    write_json(home/"conform.json",dict(utc=here(),sources=EDITION,previous=LOCK,
              rebuilt=ALTERED,spacing=gap,audio=info))
    print("prepared",home.name,flush=True)
    return home

if __name__=="__main__":prepare()
