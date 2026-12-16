"""Build the picture, join the 48 kHz score and check the streams."""
from common import *
import subprocess as sp
from argparse import ArgumentParser
from fractions import Fraction
import json,uuid
from restore import check_score

SR=48000

def verify(output,width,fps):
    """Validate streams and each video PTS, including cross-part joins."""
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(output)]))
    v,au=data['streams']
    frames=round(LENGTH*fps)
    if any(abs(float(t.get('start_time',1)))>1e-6 for t in (v,au)):
        raise ValueError(f'Picture and sound must start at zero in {output.name}')
    if v['width']!=width or v['height']!=width*9//16:
        raise ValueError(f'Unexpected dimensions in {output.name}')
    if int(v['nb_frames'])!=frames or v['r_frame_rate']!=f'{fps}/1':
        raise ValueError(f'Unexpected frame rate or count in {output.name}')
    if int(au['sample_rate'])!=SR or au['channels']!=2:
        raise ValueError(f'Expected stereo at {SR} Hz in {output.name}')
    if v['codec_name']!='h264' or v['field_order']!='progressive' or au['codec_name']!='aac':
        raise ValueError(f'Expected progressive H.264 and AAC in {output.name}')
    if abs(float(v['duration'])-LENGTH)>=1e-4 or abs(float(au['duration'])-LENGTH)>=.002:
        raise ValueError(f'Unexpected duration in {output.name}')
    if width==1920 and fps==60:
        expected={'pix_fmt':'yuv420p','color_range':'tv','color_space':'bt709',
                  'color_transfer':'bt709','color_primaries':'bt709','sample_aspect_ratio':'1:1'}
        for key,value in expected.items():
            if v.get(key)!=value:raise ValueError(f'Unexpected {key} in {output.name}')
    if fps==60:
        ticks=1/(Fraction(v['time_base'])*fps)
        if ticks.denominator!=1:raise ValueError('This video timescale cannot represent 60 fps exactly.')
        delta=int(ticks)
        packets=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
                           '-show_packets','-show_entries','packet=pts,duration','-of','json',str(output)]))['packets']
        times=sorted(int(p['pts']) for p in packets)
        if times!=list(range(0,frames*delta,delta)) or any(int(p['duration'])!=delta for p in packets):
            raise ValueError(f'Irregular presentation timestamps in {output.name}')
    print(f'{frames} frames at {fps} fps, {LENGTH:g} s, stereo {SR} Hz',flush=True)

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--fps',type=int,default=60)
    parser.add_argument('--draft',action='store_true')
    parser.add_argument('--quality',type=int,choices=(0,1,2),default=2)
    parser.add_argument('--samples',type=int,default=0)
    parser.add_argument('--vectors',choices=['gl','raster'],default='raster')
    parser.add_argument('--reuse',type=Path)
    sound=parser.add_mutually_exclusive_group()
    sound.add_argument('--mix',action='store_true',help='Use the locally cleared recording edit')
    sound.add_argument('--score',type=Path,help='Existing 45-second 48 kHz stereo movie or PCM mix')
    parser.add_argument('--check',action='store_true',help='Check the finished file without rendering.')
    parser.add_argument('destination',type=Path)
    a=parser.parse_args()
    output=a.destination.resolve()
    if a.check:
        verify(output,a.width,a.fps)
        return
    if output.exists():raise FileExistsError(output)
    score=a.score.resolve() if a.score else S/'master.wav'
    if a.mix or (not a.score and not score.exists()):sp.run([sys.executable,str(ROOT/'mix.py')],check=True)
    stream=check_score(score)
    audio=['-c:a','copy'] if stream['codec_name']=='aac' else ['-c:a','aac','-b:a','320k']
    comment='Independent concept with reconstructed controls and original tennis artwork.'
    if not a.score:
        comment+=' Music by Alejandro Magaña (A. M.) on Mixkit. Effects from Mixkit and Freesound. Full credits in project.'
    source=a.reuse or (S/(output.stem+'.silent.mp4'))
    if not a.reuse:
        job=[sys.executable,str(ROOT/'render.py'),'-o',str(source),'-q','0' if a.draft else str(a.quality),
             '-n',str(a.samples),'--fps',str(a.fps),'-w',str(a.width),'--crf','16' if a.draft else '13','--vectors',a.vectors]
        sp.run(job,check=True)
    # Keep an interrupted mux from claiming the release filename.
    pending=output.with_name(output.stem+'-pending-'+uuid.uuid4().hex[:8]+output.suffix)
    sp.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-i',str(source),'-i',str(score),
            '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-c:v','copy',*audio,'-movflags','+faststart',
            '-metadata','title=Open Court | Smart animate in Figma Design',
            '-metadata','comment='+comment,
            str(pending)],check=True)
    verify(pending,a.width,a.fps)
    if output.exists():raise FileExistsError(output)
    pending.rename(output)
    print(output,output.stat().st_size,flush=True)
if __name__=='__main__':main()
