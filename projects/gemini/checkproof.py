"""One serial turn for the 960-pixel preview and its audible and visible checks."""
from pathlib import Path
import reels as r
import sys,os,re,argparse,subprocess as sp
def local_screen():
    # The shared helper folder also contains screen.py. Load the renderer
    # by its full filename before checking the local entry point.
    import importlib.util
    spec=importlib.util.spec_from_file_location('gemini_screen',r.D/'screen.py')
    screen=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(screen)
    if screen.D!=r.D or not callable(screen.run):raise RuntimeError('Incorrect preview module.')
    return screen
def dry_run(screen,args):
    movie=r.D/'cache'/(args.name+'-single.mp4')
    s=screen.Stage(args.width)
    count=screen.exposure(0,args.public)
    picture=screen.frame(s,0,count)
    cmd=screen.video_cmd(args.width,args.crf,movie)
    sp.run(cmd,input=picture.tobytes(),check=True)
    r.inspect(movie,args.width,1)
    print('Dry run confirmed',screen.__file__,args.width,count,1,r.digest(movie),flush=True)
def levels(file):
    log=sp.run(['ffmpeg','-hide_banner','-nostats','-threads','1','-filter_threads','1',
            '-i',str(file),'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null',os.devnull],
            stderr=sp.PIPE,check=True,encoding='utf8',errors='replace').stderr
    def number(pattern):
        q=re.findall(pattern,log)
        if not q:raise ValueError('Missing decoded measurement '+pattern)
        return float(q[-1])
    return dict(integrated_lufs=number(r'I:\s+([-\d.]+)\s+LUFS'),
                true_peak_dbtp=number(r'Peak:\s+([-\d.]+)\s+dBFS'),
                range_lu=number(r'LRA:\s+([-\d.]+)\s+LU'))
def verify(name):
    import balance,sources
    folder=r.D/'prev'
    rec=r.read(folder/(name+'.json'))
    y=folder/rec['file']
    if not y.is_file() or r.digest(y)!=rec['sha256']:raise ValueError('Movie did not match its receipt.')
    met=levels(y)
    print('Decoded',y.name,met,rec['sha256'],flush=True)
    current=r.validate_mix()
    cue=folder/(name+'-cues.json')
    if rec['mix']['sha256']!=current['sha256'] or r.digest(cue)!=current['cues_sha256']:
        raise ValueError('Score or contact sheet changed after screening.')
    data=dict(movie=y.name,sha256=rec['sha256'],score=current['sha256'],levels=met,balance=balance.report(current))
    filename=r.D/'sources.json'
    r.dump(filename,sources.manifest());sources.verify(filename)
    data['source_receipt']=r.digest(filename)
    r.dump(folder/(name+'-checks.json'),data)
    if not(-15.<=met['integrated_lufs']<=-14. and met['true_peak_dbtp']<=-1.2):
        raise ValueError('Review the audio level before screening.')
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('name')
    p.add_argument('--check-only',action='store_true')
    p.add_argument('--dry-run',action='store_true')
    p.add_argument('--crf',type=float,default=15.8)
    args=p.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',args.name):raise ValueError('Use a short name.')
    if not args.check_only:
        screen=local_screen()
        args.width=960;args.public=True;args.audio_ready=False
        if args.dry_run:return dry_run(screen,args)
        screen.run(args)
    verify(args.name)
if __name__=='__main__':main()
