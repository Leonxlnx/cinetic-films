"""Verify the assembled phone review and bind its local credits and edit source."""
from inputs import *
from receipt import jsonread,save
from argparse import ArgumentParser
import subprocess as sp

def measure(o):
    name=o.key
    path=V/(name+'.mp4')
    times=jsonread(V/(name+'-timings.json'))
    cue=V/(name+'-cues.json')
    assert digest(path)==times['sha256']
    assert [row[0]for row in times['samples']]==list(range(2610))
    assert digest(cue)==digest(V/(o.score+'-cues.json'))
    rate=jsonread(C/(o.score+'-mix.json'))
    assert digest(C/(o.score+'-mix.wav'))==rate['sha256']
    cmd=['ffprobe','-v','error','-show_streams','-of','json',str(path)]
    streams=json.loads(sp.check_output(cmd))['streams']
    assert len(streams)==2
    v=next(x for x in streams if x['codec_type']=='video')
    a=next(x for x in streams if x['codec_type']=='audio')
    p=list(map(int,[v['width'],v['height']]))
    assert p==[960,540]
    expected=dict(codec_name='h264',pix_fmt='yuv420p',avg_frame_rate='60/1',r_frame_rate='60/1',
                  field_order='progressive',sample_aspect_ratio='1:1',color_space='bt709',color_primaries='bt709',
                  color_transfer='bt709',color_range='tv',start_pts=0,nb_frames='2610',time_base='1/15360',duration_ts=668160)
    assert all(v.get(k)==value for k,value in expected.items()),v
    assert a['channels']==2 and a['sample_rate']=='48000' and a['codec_name']=='aac'
    assert a['start_pts']==0 and abs(a['duration_ts']-2088000)<=48
    with path.open('rb') as f:
        atom=f.read(4096)
        assert atom.count(b'moov')==1 and b'mdat'not in atom[:atom.index(b'moov')]
    home=ROOT/'snapshots'/o.source
    assert (home/'movie.py').is_file()
    picture={str(file.relative_to(home)):digest(file)for file in sorted(home.iterdir())if file.suffix in ('.vert','.glsl','.py')}
    fields=dict(sha256=digest(path),name=path.name,bytes=path.stat().st_size,seconds=43.5,size=p,frames=int(v['nb_frames']),
                frame_rate=v['avg_frame_rate'],render_seconds=times['seconds'],credits=digest(ROOT/'credits.md'),cues=digest(cue),
                streams=streams,score_before_AAC=rate,source=str(home.relative_to(ROOT)),files=picture)
    save(V/(name+'-receipt.json'),fields)
    print(path,digest(path),path.stat().st_size,'bytes',times['seconds'],'render seconds',flush=True)
if __name__=='__main__':
    p=ArgumentParser()
    p.add_argument('--key',default='mobile1')
    p.add_argument('--source',default='mobile1b')
    p.add_argument('--score',default='a2')
    measure(p.parse_args())

