"""Local private reference study for this film. Never distributed."""
from desk import *
W=ROOT/'work/nine'
sys.path.insert(0,str(W))
import detail
clips={str(x['number']):x['path'] for x in read(W/'sources.json')}
targets={
 '2':([(11,44,4),(92,106,1),(229,252,1),(254,266,3)],6.6),
 '7':([(7,64,5),(65,88,1),(90,146,4)],0),
 '8':([(12,51,3),(57,80,1),(82,103,2)],0),
 '6':([(120,135,2),(135,168,1),(168,213,5)],3.3),
}
if __name__=='__main__':
    for id,(frames,start) in targets.items():
        detail.sheet(id,frames,width=195,cols=7,target=P/f'private-{id}.jpg')
        ff(['-ss',start,'-t',5,'-i',clips[id],'-vn','-ar',16000,'-ac',1,P/f'private-{id}.wav'])
        detail.inspect(id,frames)
    with (P/'private.wav').open('wb') as fp:
        import wave
        with wave.open(fp,'wb') as out:
            out.setnchannels(1)
            out.setsampwidth(2)
            out.setframerate(16000)
            for id in targets:
                with wave.open(str(P/f'private-{id}.wav'),'rb') as f: out.writeframes(f.readframes(f.getnframes()))
