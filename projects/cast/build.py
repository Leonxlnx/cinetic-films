"""Assemble, check and stage the local studio deliverables.
Run from the shared queue. No network operations. See README.md.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import argparse,re,shutil
from encode import *
from qc import qc,poster,permanent_report_path
from soundcheck import audit


SCRIPT=ROOT.parent.parent/"cinetic-studio"/"scripts"/"review.py"
CANDIDATES=(181,565,649,976,1348,1665,2017,2449)


def placement(name):
    if name=="master":return ROOT/"final.mp4"
    return REVIEW/(name+".mp4")


def copy_file(source,target):
    if source.resolve()==target.resolve():return
    if not target.resolve().is_relative_to(ROOT):raise ValueError("Check local destination")
    target.parent.mkdir(exist_ok=True,parents=True)
    if target.exists() and fingerprint(source)==fingerprint(target):return
    staging=target.with_name(target.stem+".copying"+target.suffix)
    shutil.copyfile(source,staging)
    if fingerprint(staging)!=fingerprint(source):raise RuntimeError("Copy verification failed")
    staging.replace(target)


def studio(name):
    path,data=current(name)
    checks=permanent_report_path(path)
    details=read_json(ROOT/"details.json")
    if len(details) not in range(10,16):raise ValueError("Choose 10–15 native details")
    full=data["first"]==0 and data["stop"]==TOTAL
    title=name+"-report"
    folder=REVIEW/title
    args=[sys.executable,"-B","-X","utf8",SCRIPT,path,"--out",folder,"--fps","60","--seconds",
          f"{data['duration']:.10f}","--size",f"{data['width']}x{data['height']}","--web","--strict-cadence",
          "--max-peak","-1.2","--auto","--html","--radius","5","--width","288",
          "--cues",checks/"matches.json"]
    pins=[]
    if full:
        args+=["--launch","--edit",ROOT/"edit.json"]
        if name=="master":
            for f,x,y in details:
                if not 0<=f<TOTAL or not 0<=x<1920 or not 0<=y<1080:raise ValueError((f,x,y))
                args+=["--detail",str(f),str(x),str(y)]
            pins=[16,102,122,163,315,592,648,729,972,1053,1244,1295,1498,1518,1580,1601,1654,1663,1669,1672,1746,1750,
                  1902,1912,1922,1943,2064,2266,2357,2388,2509,2590]
        else:
            pins=[8,90,118,146,238,346,405,586,642,662,742,870,937,1002,1158,1244,1372,
                  1458,1502,1585,1635,1750,1882,1922,1933,1943,2055,2247,2357,2371,2497,2578,2590]
    elif data["first"]==0:
        pins=[6,78,88,100,111,122,139,145,151,156,163,204]
    else:
        pins=[k-data["first"] for k in (1749,1841,1866,1882,1902,1912,1922,1928,1933,1938,1943,2055,2064)]
    if pins:args+=["--frame",*map(str,pins)]
    guard.budget(ROOT,10)
    folder.mkdir(exist_ok=True,parents=True)
    report=folder/"report.json"
    with (checks/"studio.log").open("wb") as stream:
        r=sp.run(args,stdout=stream,stderr=sp.STDOUT,cwd=ROOT,creationflags=FLAGS)
    if r.returncode or not report.is_file():
        print((checks/"studio.log").read_text(encoding="utf8",errors="replace")[-3300:],flush=True)
        raise RuntimeError(f"Studio inspection failed for {name}")
    measured=read_json(report)
    proof=dict(sha256=data["sha256"],report=fingerprint(report),utc=here(),errors=measured.get("errors",[]))
    write_json(checks/"studio.json",proof)
    print("studio",name,"errors",proof["errors"],"audio",measured.get("audio"),flush=True)
    return measured


def transfer(name):
    path,data=current(name)
    home=permanent_report_path(path)
    report=read_json(home/"verification.json")
    studio_result=read_json(home/"studio.json")
    if report["sha256"]!=data["sha256"] or studio_result["sha256"]!=data["sha256"]:
        raise RuntimeError("Inspection no longer matches picture")
    if studio_result["errors"]:raise RuntimeError(studio_result["errors"])
    target=placement(name)
    copy_file(path,target)
    if name=="master":
        copy_file(home/"cues.json",ROOT/"cues.json")
        copy_file(home/"matches.json",ROOT/"matches.json")
        copy_file(home/"verification.json",ROOT/"verification.json")
    print("local file",str(target.relative_to(ROOT)),data["bytes"],data["sha256"],flush=True)


def choose(pos):
    key="master"
    src,d=current(key)
    if fingerprint(placement(key))!=d["sha256"]:
        raise RuntimeError("Poster source must be the delivered file")
    dest=ROOT/"poster.jpg"
    record=poster(key,pos,dest)
    print("poster",record,flush=True)
    return record


def projection(name):
    """Review exact encoded key positions at a handheld reading size."""
    from readback import review
    review(name)
    if name=="master":
        from loupe import make
        # Rebuild the comparison cells with this exact creative revision.
        make()
        make(name)
        from brandcheck import validate
        validate(name)


def perform(args):
    guard.budget(ROOT,10)
    if args.target=="poster":return choose(args.poster)
    for cut in cuts(args.target):
        key=cut.name
        if args.step in ("all","picture"):
            render(cut)
        if args.step in ("all","checks"):
            qc(key,listen=True)
        if args.step in ("all","studio"):
            studio(key)
        if args.step in ("all","transfer"):
            transfer(key)
            if key=="master":choose(args.poster)
        if args.step in ("all","projection"):projection(key)
        guard.budget(ROOT,10)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("target",choices=("proof","preview","study","master","poster"))
    p.add_argument("--step",choices=("all","picture","checks","studio","transfer","projection"),default="all")
    p.add_argument("--poster",type=int,default=976)
    perform(p.parse_args())
