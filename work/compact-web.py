"""Produce a local, captioned, small web copy from an existing approved MP4.
No repo writes, no uploads. Preserve every compressed audio packet and check frame rate.
"""
from pathlib import Path
import os,json,sys,subprocess as sp,tempfile,re
sys.path.insert(0,"projects")
import guard; guard.gentle()
from stream_encode import digest, probe, packet_probe, measure, work, root
from identity import packet_data
from mobile2 import inspect
def load(p):return json.loads(p.read_bytes())
def inspect_ledger(slug):
    receipted=load(work/'packet-library.json')
    if slug=='ableton':
        m=receipted[slug]
        online=work/'public-films'/m['file']
        orig=root/'delivery'/m['file']
        assert digest(online)==m['online']['sha256'] and digest(orig)==m['film']['sha256']
        idx=work/'mobile-masters'/'v5'
        idx.mkdir(exist_ok=True,parents=True)
        src=idx/m['file']
        if not src.is_file():
            assert m['online']['audio']==m['film']['audio']
            with tempfile.TemporaryDirectory(dir=idx) as td:
                movie=Path(td)/src.name
                sp.run(['ffmpeg','-nostdin','-v','error','-n','-i',str(orig),'-i',str(online),'-map','0:v:0','-map','0:a:0','-map_metadata','1','-map_chapters','-1','-c','copy','-movflags','+faststart',str(movie)],check=True)
                assert packet_data(movie)=={k:m['film'][k] for k in ('video','audio')}
                assert inspect(movie)['format']['tags']==inspect(online)['format']['tags']
                movie.replace(src)
        stamp=idx/'ableton-source.json'
        if stamp.exists():
            val=load(stamp)['master']
            assert load(stamp)['orig']==m['film']['sha256'] and load(stamp)['tags']==m['online']['sha256']
        else:
            assert packet_data(src)=={k:m['film'][k] for k in ('video','audio')}
            assert inspect(src)['format']['tags']==inspect(online)['format']['tags']
            val=digest(src)
            stamp.write_bytes(json.dumps(dict(master=val,orig=m['film']['sha256'],tags=m['online']['sha256'])).encode())
    elif slug in receipted:
        m=receipted[slug]
        src=work/'public-films'/m['file']; val=m['online']['sha256']
        if not m['same_video']:
            saved=m.get('release')
            assert saved and saved['video']==m['film']['video'] and saved['audio']==m['film']['audio'],slug+' needs a verified native input'
            assert saved['audio']==m['online']['audio']
            src=work/'mobile-masters'/'v2'/m['file']; val=saved['sha256']
            approved=inspect(work/'public-films'/m['file'])['format']['tags']
            original=inspect(src)['format']['tags']
            assert original['comment']==approved['comment']
            assert original['title'].removesuffix(' | Master')==approved['title'].removesuffix(' | Web')
    else:
        if slug in ('air','photos','firefox','blender','spotify'):
            idx=work/'mobile-masters/v4'
        else:
            assert slug in ('procreate','raycast','nothing','logic','perplexity','linear','resolve','zero')
            idx=work/'mobile-masters/v5'
        rec=load(idx/(slug+'.json'))
        src=idx/rec['name'];val=rec['sha']
    assert digest(src)==val
    return src, val
def start(slug,crf,task):
    src,val=inspect_ledger(slug)
    assert 13<=crf<=20 and task in ('encode','measure','verify')
    fp=f'{slug}-{val[:12]}-q{crf:g}'
    folder=work/'compact'/fp
    folder.mkdir(parents=True,exist_ok=True)
    screen=folder/src.name
    quality=folder/'ready.json'
    if quality.exists():
        rec=load(quality)
        assert rec['sha']==digest(screen) and rec['source']==val
        print('Previously complete',slug,screen.stat().st_size,rec['stats']['mean']);return
    v,a=probe(src)
    tags=inspect(src)['format']['tags']
    assert 'title' in tags and 'comment' in tags
    print(slug,val,v['nb_frames'],src.stat().st_size,crf,flush=True)
    if task=='encode':
        if screen.exists():raise FileExistsError(screen)
        with tempfile.TemporaryDirectory(dir=folder) as temp:
            temp=Path(temp)
            out=temp/src.name
            guard.budget(folder)
            args=['ffmpeg','-nostdin','-v','warning','-n','-threads','2','-filter_threads','1','-i',str(src),'-map','0:v:0','-map','0:a:0','-map_chapters','-1','-map_metadata','0','-c:v','libx264','-preset','medium','-threads:v','4','-x264-params','keyint=120:min-keyint=24:aq-mode=3:aq-strength=0.9:rc-lookahead=36:deblock=-1,-1','-crf',str(crf),'-maxrate:v','40M','-bufsize:v','62M','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.2','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-fps_mode:v','passthrough','-c:a','copy','-movflags','+faststart','-movie_timescale','48000',str(out)]
            sp.run(args,check=True)
            print('encode',out.stat().st_size,flush=True)
            assert inspect(out)['format']['tags']==tags
            test=probe(out)
            assert v['nb_frames']==test[0]['nb_frames'] and a['nb_frames']==test[1]['nb_frames']
            assert packet_probe(src)==packet_probe(out)
            assert digest(src)==val
            out.replace(screen)
            (folder/'source.json').write_text(json.dumps(dict(source=val,file=screen.name,frame=v['nb_frames'],sha=digest(screen),crf=crf,video_bytes=screen.stat().st_size),indent=2))
    else:
        log=load(folder/'source.json')
        assert digest(screen)==log['sha'] and val==log['source']
        assert inspect(screen)['format']['tags']==tags and packet_probe(src)==packet_probe(screen)
        check=packet_data(screen);original=packet_data(src)
        assert check['audio']==original['audio'] and check['video']['frames']==original['video']['frames']
        assert all(not x['dts_outliers'] for x in check.values())
        guard.budget(folder)
        stats=measure(screen,src,folder/'quality.json')
        assert digest(src)==val
        print(slug,log['video_bytes'],stats,flush=True)
        quality.write_text(json.dumps(dict(**log,stats=stats,source_bytes=src.stat().st_size,slug=slug,verified=check),indent=2))
if __name__=="__main__":start(sys.argv[1],float(sys.argv[2]),sys.argv[3])
