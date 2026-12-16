"""Create streamable copies and draft the public notes. This does not publish."""
from pathlib import Path
import json,sys,hashlib,subprocess as sp, tempfile, re, os
work=Path(__file__).parent.resolve()
public=work/'public-films'
edition=int(os.getenv("CINETIC_VOLUME","2"))
assert edition in (2,3,4,5)
db=work/f'mobile-v{edition}'
notes_name={2:'screening-two.md',3:'screening-three.md',4:'screening-four.md',5:'screening-five.md'}[edition]
db.mkdir(exist_ok=True)
repo='Leonxlnx/cinetic-films'
site='https://leonxlnx.github.io/cinetic-films/'
scope='Independent motion design studies for review. The product interfaces are animated reconstructions. The example content and cinematic effects are illustrative. No brand commissioned or endorsed these films. Third-party marks belong to their owners.'
def inspect(p):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,avg_frame_rate,nb_frames,width,height,duration,channels,pix_fmt,sample_rate:format_tags=title,comment','-of','json',str(p)]))
    v,a=data['streams']
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['avg_frame_rate']=='60/1' and float(v['duration'])>=40
    assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000' and abs(float(v['duration'])-float(a['duration']))<.03
    assert abs(int(v['nb_frames'])/60-float(v['duration']))<.01
    return data
def packet_hashes(p):
    return sp.check_output(['ffprobe','-v','error','-show_packets','-show_data_hash','SHA256','-show_entries','packet=stream_index,data_hash','-of','csv=p=0','-i',str(p)])
def add(slug,source,sha,name,title,feature,credits,notes,final=False,archive=False,stream=False):
    for text in [name,title,feature,credits,notes]:
        assert not any(b in text.casefold() for b in ['c:/','d:/','e:/','users\\','mixkit.co','private review','token=','cookie=','secret=','localhost'])
    assert re.fullmatch(r'[A-Za-z0-9-]+\.mp4',name) and re.fullmatch(r'[a-z]+',slug)
    src=Path(source).resolve(strict=True)
    assert hashlib.sha256(src.read_bytes()).hexdigest()==sha
    before=inspect(src)
    assert not archive or (final and not stream)
    parent=work/'mobile-masters'/f'v{edition}' if archive else public
    parent.mkdir(exist_ok=True,parents=True)
    path=parent/name
    state=(parent if archive else db)/(slug+'.json')
    item=json.loads(state.read_text(encoding="utf-8")) if state.exists() else {}
    if path.exists():assert item and item['name']==name and hashlib.sha256(path.read_bytes()).hexdigest()==item['sha']
    v=before['streams'][0]
    if edition>=4:
        assert archive and final and int(v["nb_frames"])==2700 and float(v["duration"])==45
    if final:assert (v['width'],v['height'])==(1920,1080)
    else:assert v['width']>=960 and v['height']>=540
    label='Web' if stream else ('Master' if final else 'Preview')
    full=title+' | '+feature+' | '+label
    msg=scope+' '+credits
    with tempfile.TemporaryDirectory(dir=work) as td:
        tmp=Path(td)/name
        sp.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(src),'-map','0:v:0','-map','0:a:0','-map_metadata','-1','-map_chapters','-1','-c','copy','-movflags','+faststart','-metadata','title='+full,'-metadata','comment='+msg,str(tmp)],check=True)
        after=inspect(tmp)
        assert before['streams']==after['streams']
        assert after["format"]["tags"]==dict(title=full,comment=msg)
        size=tmp.stat().st_size
        assert size<100*1024**2 or archive
        if not archive:
            total=sum(p.stat().st_size for p in public.glob('*.mp4') if p!=path)+size
            print('MP4 total',total,flush=True)
            assert total < 994000000
        video=tmp.read_bytes()
        assert video.index(b'moov')<video.index(b'mdat')
        assert packet_hashes(src)==packet_hashes(tmp)
        record=dict(name=name,title=title,product=feature,notes=notes,credits=credits,release=label,width=v['width'],height=v['height'],frames=int(v['nb_frames']),bytes=size,sha=hashlib.sha256(video).hexdigest(),source_sha=sha)
        print(name,v['height'],v['nb_frames'],size,record['sha'],flush=True)
        if path.exists() and item==record and hashlib.sha256(path.read_bytes()).hexdigest()==record['sha']:
            return
        tmp.replace(path)
        state.write_text(json.dumps(record,indent=2,ensure_ascii=False),encoding='utf-8')
def notes():
    if edition>=4:
        raise ValueError("Build current volume notes from the mobile branch verification.")
    sequence=['gemini','writing','mindmap','study','copilot'] if edition==3 else ['lightroom','lens','shazam','framer','stellarium']
    entries=[json.loads(p.read_text(encoding='utf-8')) for p in sorted(db.glob("*.json"),key=lambda f:sequence.index(f.stem))]
    rev=sp.check_output(['git','-C',str(public),'rev-parse','--short','HEAD'],text=True).strip()
    links=[]; info=[]
    for e in entries:
        file=public/e['name']
        assert hashlib.sha256(file.read_bytes()).hexdigest()==e['sha']
        url=site+e['name']+'?v='+rev
        links.append(f"[▶ {e['title']} · {e['product']}]({url}) · {e['height']}p60 · {e['frames']/60:.2f} s · {round(e['bytes']/1e6)} MB")
        info.append("### "+e['title']+'\n\n'+e['notes'])
    more=[f'[Volume I · Six films](https://github.com/{repo}/releases/tag/volume-one)']
    if edition==3:more.insert(0,f'[Volume II · Five films](https://github.com/{repo}/releases/tag/volume-two)')
    result='\n\n'.join(links)+'\n\n'+' · '.join(more)+'\n\n'+scope+'\n\n## Film credits\n\n'+'\n\n'.join(info)+'\n'
    (work/notes_name).write_text(result,encoding='utf-8')
    print('\n'.join(links))
if __name__=="__main__":
    sys.stdout.reconfigure(encoding='utf-8')
    notes()
