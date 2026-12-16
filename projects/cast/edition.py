"""Rebuild, compare with the sealed master and deliver the selected ordering edition.

Use via the studio queue. GOPs not touched by the new line must decode with
exactly their old hashes. Both the compressed music samples and the decoded
track must be identical. The existing poster is checked against the new file.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

import argparse,hashlib
import cv2
cv2.setNumThreads(1)
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import build
from conform import ARCH,OLD,BEFORE,BEFORE_HOME,LOCK,EDITION,ALTERED,protected,original,prepare,source
from encode import (ROOT,REVIEW,BUILDS,FF,FLAGS_INPUT,execute,read_json,write_json,fingerprint,
                    current,cuts,here,render)
from qc import qc,poster,image_at,permanent_report_path

def digest(path,pcm):
    codec=(["-af","atrim=end_sample=2160000","-c:a","pcm_f32le"] if pcm else ["-c:a","copy"])
    args=[*FF,*FLAGS_INPUT,"-i",path,"-map","0:a:0","-vn","-dn","-sn",*codec,"-f","hash","-hash","sha256","pipe:1"]
    return execute(args).stdout.decode("ascii").strip().split("=")[-1]


def packets(path):
    ans=execute(["ffprobe","-v","error","-select_streams","v:0","-show_packets","-show_entries",
                 "packet=pts,data_hash","-show_data_hash","sha256","-of","json",path])
    import json
    raw=json.loads(ans.stdout)["packets"]
    a=sorted((int(p["pts"])//1000,p["data_hash"]) for p in raw)
    if [n for n,h in a]!=list(range(2700)):raise ValueError("Check AVC presentation times")
    return [h for n,h in a]


def source_words(home):
    order=read_json(home/"assembled.json")
    return [s for q in order["parts"] for s in read_json((home/q["file"]).with_suffix(".json"))["crc32"]]


def same(old,new):
    if len(old)!=2700 or len(new)!=2700:raise ValueError("Expected 2700 readings")
    changed=[i for i in range(2700) if new[i]!=old[i]]
    stray=[i for i in changed if protected(i)]
    if not changed:raise ValueError("New phrase missing")
    return dict(first=min(changed),last=max(changed),affected=len(changed),outside=len(stray),
                identical=2700-len(changed))


def compare(movie,meta):
    earlier=original("final.mp4")
    checks=permanent_report_path(movie)
    prior=BEFORE_HOME/"checks"
    reference=read_json(original(prior/"verification.json"))
    report=read_json(checks/"verification.json")
    if meta["sha256"]==LOCK or meta["sha256"]!=report["sha256"]:raise ValueError("Check edition")
    if report["lock"]!=reference["lock"] or report["mix"]!=reference["mix"]:
        # Counts can increase by one after adding the measured fi attack.
        if report["lock"]!=reference["lock"]:raise ValueError("The signature changed")
        for k in ("bitrate","presented_samples","sample_peak","loudness","k_meter","k_meter_dual_mono","anchor_max_ms"):
            if report["mix"][k]!=reference["mix"][k]:raise ValueError("Unexpected mix difference "+k)
    guide={}
    for name,pcm in (("encoded",False),("decoded_f32",True)):
        a,b=digest(earlier,pcm),digest(movie,pcm)
        if a!=b:raise RuntimeError("Audio changed "+name)
        guide[name]=a
    if report["streams"]["comment"]!=reference["streams"]["comment"]:raise RuntimeError("Credit changed")
    old_cues=read_json(original("matches.json"))
    new_cues=read_json(checks/"matches.json")
    baseline=[q for q in new_cues if q["frame"]!=1670]
    if old_cues!=baseline:raise RuntimeError("One of the original contacts changed")
    added=[q for q in new_cues if q["frame"]==1670]
    if len(added)!=1 or added[0]["evidence"]!="match":raise RuntimeError(("Check new contact",added))
    if abs(added[0]["delay_ms"])>1000/60:raise RuntimeError("New contact is more than one frame out")
    monotone=read_json(checks/"sound.json")["contact_results"]
    if any(q["mono"]["evidence"]!="match" for q in monotone):raise RuntimeError("Mono mismatch")
    old_samples=read_json(original(prior/"raw-hashes.json"))
    new_samples=read_json(checks/"raw-hashes.json")
    planes=same(old_samples,new_samples)
    avc=same(packets(earlier),packets(movie))
    art=same(source_words(BEFORE_HOME),source_words(movie.parent))
    if art["first"]<1653 or art["last"]>1788:raise RuntimeError(("Unexpected source movement",art))
    if planes["outside"] or avc["outside"]:raise RuntimeError(("A protected group changed",planes,avc))
    poster_note=poster("master",976,checks/"poster.jpg")
    if (poster_note["sha256"]!=ARCH["files"]["poster.jpg"] or
            fingerprint(ROOT/"poster.jpg")!=poster_note["sha256"]):raise RuntimeError("Poster differs")
    controls={n:fingerprint(ROOT/n) for n in ("credits.md","public.txt","review/preview.mp4")}
    if any(ARCH["files"][n]!=v for n,v in controls.items()):raise RuntimeError("A protected file changed")
    info=dict(timestamp=here(),approved=LOCK,final=meta["sha256"],source=art,video_packets=avc,
              native_planes=planes,protected_frames=sum(protected(i) for i in range(2700)),
              replaced_groups=ALTERED,poster=poster_note,music_hashes=guide,original_contacts=len(baseline),
              additional_contact=added[0],references=controls)
    write_json(checks/"comparison.json",info)
    print("verified exact packet and plane comparison",art,avc,planes,"audio",guide,"new hit",added,flush=True)
    return info


def turning(movie,meta):
    # The twenty presentation frames at full rate, cropped above the two values.
    width,height=425,139
    xpan=(width+7)*4+7
    ypan=(height+30)*5+7
    board=Image.new("RGB",(xpan,ypan),(49,49,50))
    labels=ImageDraw.Draw(board)
    typeface=ImageFont.truetype(str(ROOT/"assets"/"Inter.ttf"),14)
    for row in range(5):
        guard.budget(ROOT,10)
        position=1653+4*row
        sample=image_at(movie,meta,position,rgb=True,count=4)
        for column,frame in enumerate(sample):
            crop=Image.fromarray(frame[:402,345:1575])
            cell=crop.resize((width,height),Image.Resampling.LANCZOS)
            x,y=7+column*(width+7),7+row*(height+30)
            board.paste(cell,(x,y))
            labels.text((x+3,y+height+3),str(position+column),fill=(234,233,229),font=typeface)
        del sample
    board.save(REVIEW/"order-master.png")


def main():
    guard.budget(ROOT,10)
    cut=cuts("master")[0]
    home=cut.serial()
    if not (home/"conform.json").is_file():prepare()
    data=read_json(home/"conform.json")
    source(home)
    if data["previous"]!=LOCK or data["sources"]!=EDITION:raise RuntimeError("Check prepared inputs")
    path=render(cut)
    movie,meta=current("master")
    if movie!=path:raise RuntimeError("Wrong render")
    qc("master",listen=True)
    compare(movie,meta)
    build.studio("master")
    turning(movie,meta)
    build.projection("master")
    build.transfer("master")
    checks=permanent_report_path(movie)
    for name in ("comparison.json","poster.json"):
        build.copy_file(checks/name,ROOT/name)
    if fingerprint(ROOT/"final.mp4")!=meta["sha256"]:raise RuntimeError("Final copy differs")
    print("order edition complete",here(),meta["sha256"],meta["bytes"],flush=True)


if __name__=="__main__":main()
