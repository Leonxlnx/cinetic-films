"""Local-only study of timing in private reference material. No reference enters the film."""
from pathlib import Path
import sys,json,subprocess
from base64 import b64encode
P=Path(__file__).resolve().parent
cache=P.parents[1]/"work"/"nine"
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
sys.path.insert(0,str(cache))
import detail
cuts={
 "1":([[157,173,184,186],(187,212,1),[217,224,234]],2.20,2.5),
 "3":([[99,112,119,124],(126,154,1),[155,157,160,169]],2.9,3.2),
 "7":([[48,58,65],(67,85,1),[90,97,105]],.55,1.8),
 "9":([[526,544,553,561],(562,582,1),[585,588,595,606]],17.35,3.45),
}
if __name__=="__main__":
 for n,(ranges,offset,duration) in cuts.items():
  pic=P/"refs"/f"timing-{n}.jpg"
  detail.inspect(n,ranges)
  detail.sheet(n,ranges,width=172,cols=4,target=pic)
  orig=next(o for o in json.loads((cache/"sources.json").read_bytes()) if str(o["number"])==n)
  outfile=P/"refs"/f"timing-{n}.wav"
  subprocess.run(["ffmpeg","-v","error","-nostdin","-y","-threads","1","-ss",str(offset),"-i",orig["path"],"-vn","-t",str(duration),"-map","0:a:0","-ac","1","-ar","16000","-acodec","pcm_s16le",str(outfile)], check=True)
  print(f"{n} {offset} to {offset+duration}s",flush=True)
