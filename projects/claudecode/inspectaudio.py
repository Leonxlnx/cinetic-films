from groove import *
from bs4 import BeautifulSoup
def strict(path):
    r=subprocess.run(['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-i',str(path),'-vn','-f','null','-'],capture_output=True)
    if r.returncode==0:print(path,'clean');return True
    print(path,'decoder issue',r.stderr.decode('utf-8','replace')[:150]);return False
def resolve():
    for path in [Path(TRACK)]+sorted(Path('foley').glob('*.mp3')):
        if strict(path):continue
        if path.parent.name=='music':raise ValueError('Check published source')
        html=BeautifulSoup(path.with_suffix('.html').read_bytes(),'html.parser')
        for el in html.find_all(['source','a']):
            src=el.get('src') or el.get('href') or ''
            if '.ogg' in src and path.stem in src:
                from urllib.parse import urljoin
                try:
                    src=urljoin('https://bigsoundbank.com/',src)
                    alt=path.with_suffix('.ogg')
                    fetch(src,alt)
                    if strict(alt):break
                except Exception as exc:print(exc)
        else:print(path,'licensing or decoder checks pending. Omit.')
def calls():
    y=music()
    for k in [508,512,516,520]:
        private(f'voice-{k}',segment(y,k,4))
    # Locate the sound by measuring differences in a two-bar phrase.
    q=[]
    for k in [508,516,524,532]:
        q.append(segment(y,k,8)[:185805])
    n=min(len(a) for a in q)
    dif=np.array([a[:n] for a in q])
    z=dif[0]-dif[1]
    private('delta',z)
    print([(a,round(float(np.max(np.abs(b))),3)) for a,b in enumerate(np.array_split(z,16))])
if __name__=='__main__':resolve();calls()

