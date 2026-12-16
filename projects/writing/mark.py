"""Short native optical test, no frame rate conversion or proxy interpolation."""
import movie as m
from receipt import probe,save
from master import picture
import soundfile as sf
from guard import report,budget
from argparse import ArgumentParser

def test(sound,name,first,last):
    src=m.C/(sound+'-mix.wav')
    out=m.C/(name+'-snippet.wav')
    movie=m.V/(name+'.mp4')
    assert first>=0 and 0<last-first<=240 and last<=m.LENGTH
    with sf.SoundFile(src) as f:
        assert f.samplerate==48000
        f.seek(first*800)
        sf.write(out,f.read((last-first)*800,dtype='float32'),48000,subtype='PCM_24')
    files=picture()
    scene=m.Film(1920,2)
    print('Native strip',first,last,report(m.ROOT),flush=True)
    records=[]
    start=m.clock()
    with m.sp.Popen(m.command(1920,1080,out,movie,last-first,14.85),stdin=m.sp.PIPE,cwd=m.ROOT) as p:
        for i in range(first,last):
            budget(m.ROOT)
            before=m.clock()
            times=m.shutter(i)
            pixels=scene.expose(times)
            p.stdin.write(pixels)
            records.append([i,len(times),round(m.clock()-before,5)])
        p.stdin.close()
        if p.wait()!=0:raise ValueError('Encode')
    elapsed=m.clock()-start
    info=probe(movie,last-first,True)
    save(movie.with_suffix('.json'),dict(begin=first,end=last,inputs=files,samples=records,seconds=elapsed,movie=info))
    print(movie,elapsed,'s',info['sha256'],flush=True)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--key',default='mark1')
    p.add_argument('--sound',default='a2')
    p.add_argument('--first',type=int,default=1694)
    p.add_argument('--last',type=int,default=1806)
    o=p.parse_args()
    test(o.sound,o.key,o.first,o.last)

