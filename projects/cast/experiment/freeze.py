"""Make one immutable byte-checked working copy before the selected change."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
PROJECT=EX.parent
sys.path.insert(0,str(PROJECT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(PROJECT))
sys.path.insert(0,str(EX))

import hashlib,shutil,json
from datetime import datetime,timezone

DEST=PROJECT/"earlier"
EXPECTED={
    "final.mp4":"650fc482fef2d52528a987ec85ab4f6a7b814d8dfd7cae666d074af5d708ec1e",
    "poster.jpg":"3f55d1e0411d8cb7cbeb5cd043718b003369d57af6b6e98e3d0fe979da609dbb",
    "review/preview.mp4":"59f1c93a2677a1858f79a92f602a929d340109940c892b2a317a8fc92668b972",
    "edit.json":"ec28aabe0002587554b9284172b82b4e2016df151e98cf54397e4088410bddd2"
}

def sha(p):
    with p.open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()


def freeze():
    if DEST.exists() and (DEST/"FROZEN.json").exists():raise RuntimeError("Archive sealed")
    guard.budget(PROJECT,10)
    frozen=json.loads((PROJECT/"build/master-7725f9afb976/picture.json").read_text("utf8"))
    for name,value in {**EXPECTED,**frozen["picture"]["assets"]}.items():
        if sha(PROJECT/name)!=value:raise RuntimeError(name)
    files=[f for f in PROJECT.iterdir() if f.is_file()]
    files+=[PROJECT/"audio"/name for name in ("master-key.mp3","page.mp3","sticks.mp3")]
    for rel in ("assets","review","build/score-H","build/master-7725f9afb976"):
        files.extend(p for p in (PROJECT/rel).rglob("*") if p.is_file())
    files.append(PROJECT/"build/master-current.json")
    total=0
    records={}
    for i,src in enumerate(sorted(set(files))):
        if i%80==0:guard.budget(PROJECT,10)
        name=src.relative_to(PROJECT).as_posix()
        dst=DEST/name
        dst.parent.mkdir(exist_ok=True,parents=True)
        if not dst.resolve().is_relative_to(DEST.resolve()) or src.is_symlink():raise RuntimeError("Unexpected path")
        code=sha(src)
        if not dst.exists():
            shutil.copyfile(src,dst)
        if sha(dst)!=code:raise RuntimeError("Archive mismatch "+name)
        records[name]=code
        total+=dst.stat().st_size
    data=dict(utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),files=records,bytes=total,approved=frozen["key"])
    (DEST/"FROZEN.json").write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n","utf8")
    (DEST/"REPLAY.md").write_text(
        "# Approved earlier edition\n\n"
        "This is the byte-verified 14 December master before the extra ordering sentence. "
        "FROZEN.json records the original source, program inputs, score, checkpoints, review files and delivery hashes. "
        "Keep the archive unchanged. To reproduce it, copy the contents into a new peer project folder directly under "
        "projects on the studio workstation. Follow README.md with that folder in the commands so the shared guard and "
        "studio paths resolve from their original depth. The source audio and font remain private. "
        "Music attribution and usage notes are in credits.md.\n",
        "utf8")
    print("sealed",len(records),"files",total,"bytes",data["utc"],flush=True)


if __name__=="__main__":freeze()
