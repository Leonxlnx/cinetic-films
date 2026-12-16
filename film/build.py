"""Build a new edit from this folder. Run with --draft for a fast 960x540 render."""
import argparse, json, subprocess as sp, sys, tempfile
from pathlib import Path
from fractions import Fraction

ROOT=Path(__file__).resolve().parent
PROJECT=ROOT.parent
FF=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-n']
TAGS=['-metadata','title=Give it time | Persistent mode in Codex',
      '-metadata','comment=Independent concept film. Illustrative workflow. Earth imagery from NASA Earth Observatory. '
      'Earth Clouds by Solar System Scope (https://www.solarsystemscope.com/textures/), animated and relit, '
      'CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/).']
ORIGINAL_SCORE='Music by Michael Ramir C. and sound effects from Mixkit.'


def inspect(movie, width):
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_streams','-of','json',str(movie)]))['streams']
    vid=streams[0]
    if (vid['width'],vid['height'],int(vid['nb_frames']),Fraction(vid['avg_frame_rate']))!=(width,width*9//16,2400,60):
        raise ValueError(f'Expected a {width}-pixel wide 40-second 16:9 movie at 60 fps.')


def audio_settings(score):
    """Keep the original mix untouched. A replacement WAV is encoded once."""
    path=score.resolve(strict=True)
    if path.suffix.lower() not in ('.wav','.mp4','.m4a'):
        raise ValueError('Use a stereo 48 kHz WAV, or AAC in MP4 or M4A.')
    probe=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_streams','-of','json',str(path)]))
    if not probe.get('streams'):raise ValueError('Score has no audio track.')
    track=probe['streams'][0]
    duration=int(track['duration_ts'])*Fraction(track['time_base'])
    if (track['channels']!=2 or int(track['sample_rate'])!=48000 or abs(duration-40)>Fraction(1,48000)
        or abs(Fraction(track.get('start_time','0')))>Fraction(1,48000)):
        raise ValueError('Use a 40.000-second, stereo 48 kHz score starting at zero.')
    if track['codec_name']=='aac':return ('-c:a','copy')
    if path.suffix.lower()=='.wav' and track['codec_name'].startswith('pcm_'):
        return ('-c:a','aac','-b:a','320k')
    raise ValueError('Use linear PCM in WAV or AAC in MP4 or M4A.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--draft',action='store_true',help='Use 540p with a single exposure sample.')
    p.add_argument('--reuse-picture',type=Path,help='Mux an existing matching silent picture after an audio edit.')
    sound=p.add_mutually_exclusive_group()
    sound.add_argument('--local-score',type=Path,help='Replace soundtrack with a complete local 40 s stereo WAV, MP4 or M4A.')
    sound.add_argument('--rebuild-mix',action='store_true',help='Recreate the original score using the verified local session.')
    p.add_argument('--score-credit',help='Credit for a replacement soundtrack in the video metadata.')
    p.add_argument('--hd',type=Path,help='Also write a downsampled 1080p version of the 4K master.')
    p.add_argument('output',type=Path,help='New MP4 path.')
    a=p.parse_args()
    outputs=[a.output]
    if a.hd:
        if a.draft:p.error('HD downsampling needs a 4K master.')
        if a.hd.resolve()==a.output.resolve():p.error('Choose separate files.')
        outputs.append(a.hd)
    for name in outputs:
        if name.exists() or name.suffix.lower()!='.mp4':p.error(f'Choose a new .mp4 filename for {name}.')
        name.parent.mkdir(exist_ok=True,parents=True)
    width=960 if a.draft else 3840
    run=lambda *x:sp.run(list(map(str,x)),check=True)
    (PROJECT/'work').mkdir(exist_ok=True)
    if a.rebuild_mix:
        run(sys.executable, ROOT/'prepare.py')
        run(sys.executable, ROOT/'mix.py')
        score=PROJECT/'work/master.wav'
    else:
        score=a.local_score or PROJECT/'delivery/Codex-Persistent-1080p.mp4'
        if not score.is_file():p.error('No existing score found. Use --local-score with cleared local media.')
        if not a.reuse_picture:run(sys.executable, ROOT/'prepare.py','--picture-only')
    options=audio_settings(score)
    tags=TAGS.copy()
    credit=a.score_credit or ('' if a.local_score else ORIGINAL_SCORE)
    if credit:tags[-1]+=' '+credit
    with tempfile.TemporaryDirectory(dir=PROJECT/'work') as temp:
        pic=a.reuse_picture or Path(temp)/'picture.mp4'
        if not a.reuse_picture:
            run(sys.executable, ROOT/'render.py','-w',width,'-q',0 if a.draft else 2,'--crf',14,
                '--fps',60,'-o',pic)
        inspect(pic,width)
        mux=Path(temp)/'candidate.mp4'
        run(*FF,'-i',pic,'-i',score.resolve(),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
            '-c:v','copy',*options,*tags,'-movflags','+faststart',mux)
        inspect(mux,width)
        audio_settings(mux)
        if a.output.exists():raise FileExistsError(a.output)
        mux.rename(a.output)
    if a.hd:
        run(*FF,'-i',a.output,'-map','0:v:0','-map','0:a:0','-vf',
           'scale=1920:1080:flags=lanczos+accurate_rnd:out_color_matrix=bt709,format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
           '-pix_fmt','yuv420p','-c:v','libx264','-crf',16,'-threads',6,
           '-preset','slow','-tune','film','-colorspace','bt709','-color_trc','bt709',
           '-color_primaries','bt709','-c:a','copy','-movflags','faststart',a.hd)
        inspect(a.hd,1920)


if __name__=='__main__':main()
