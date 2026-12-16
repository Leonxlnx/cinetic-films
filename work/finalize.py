from pathlib import Path
import sys,subprocess as sp, json
sys.path.insert(0,str(Path('film').resolve()))
import build
folder=Path('work/final')
folder.mkdir(exist_ok=True)
base=Path('work/polished-4K.mp4')
v=folder/'picture.mp4'
out=folder/'Codex-Persistent-4K.mp4'
hd=folder/'Codex-Persistent-1080p.mp4'
def run(*a, report=None):
    cmd=list(map(str,a))
    print("Running",*cmd[:4],flush=True)
    if report:
        with (folder/report).open('w',encoding='utf-8') as log:
            sp.run(cmd,check=True,stdout=log,stderr=sp.STDOUT)
    else:
        sp.run(cmd,check=True)
if not v.exists():
    run(sys.executable,'work/conform.py',base,'work/reel-send-v2.mp4',v)
build.inspect(v,3840)
if not out.exists():
    run(*build.FF,'-i',v,'-i',base,'-map','0:v:0','-map','1:a:0','-c','copy',
        *build.TAGS,'-movflags','+faststart',out)
build.inspect(out,3840)
for movie,res,name in [(out,3840,'uhd'),(hd,1920,'hd')]:
    if not movie.exists() and name=='hd':
        run(*build.FF,'-i',out,'-map','0:v:0','-map','0:a:0','-vf',
           'scale=1920:1080:flags=lanczos+accurate_rnd:out_color_matrix=bt709',
           '-pix_fmt','yuv420p','-c:v','libx264','-crf',16,'-threads',9,
           '-preset','slow','-tune','film','-colorspace','bt709','-color_trc','bt709',
           '-color_primaries','bt709','-c:a','copy','-movflags','faststart',hd)
    build.inspect(movie,res)
    extra=['--frame',198,745,752,897,1719,1755,2194,'--auto'] if name=='hd' else []
    run(sys.executable,'cinetic-studio/scripts/review.py',movie,'--fps',60,'--seconds',40,
        '--width',220,'--out',folder/name,*extra,report=f'{name}.txt')
    report=json.loads((folder/name/'report.json').read_text(encoding="utf-8"))
    inspect=report['inspect']
    assert not report['errors'] and not inspect['irregular_timestamps'] and not inspect['local_flashes_xy'] and not inspect['possible_doubled_frames'],report
    print(name,inspect,report['audio'],flush=True)
run(sys.executable,'film/sheet.py',hd,'-o',folder/'Storyboard.jpg')
run('ffmpeg','-hide_banner','-v','error','-y','-i',folder/'Storyboard.jpg','-vf','scale=1080:-2','-frames:v','1',folder/'small.jpg')
print("Conform and inspection complete.",flush=True)

