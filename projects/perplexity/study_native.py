from machine import *
import numpy as np,soundfile as sf
from PIL import Image
folder=P.parents[1]/"work"/"nine"
sys.path.insert(0,str(folder))
import detail
ranges={
 '1':[(189,207,1),(920,935,1),(958,963,1),(2699,2703,1)],
 '6':[(127,142,1),(301,305,1),(319,323,1),(349,357,1),(398,405,1)],
 '7':[(67,84,1),(143,153,1),(342,351,1),(537,541,1)],
 '8':[(91,98,1),(278,289,1),(393,403,1),(410,423,1)]
}
for k,r in ranges.items():
    heartbeat()
    data=detail.view(k)
    print(k,data['info']['fps'])
    detail.sheet(k,r,width=212,cols=6,target=P/f'ref/read-{k}.jpg')
    x=np.load(folder/k/"mono.npy")
    sr=round(len(x)/data['data'][-1][1])
    print("Audio duration at 24k",len(x)/24000,"expected",data['data'][-1][1],max(x),sr)
    sf.write("ref/private-"+k+".wav",x,24000)
