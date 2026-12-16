"""Resumable final validation. Run inside the shared serial queue."""
from pathlib import Path
from argparse import ArgumentParser
import sys,json,subprocess as sp,time
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from segments import digest,guard
S=root/'scratch'
review=Path(__file__).resolve().parents[3]/'cinetic-studio'/'scripts'/'review.py'
a=ArgumentParser()
a.add_argument('stem')
a.add_argument('--cap',type=float,default=1050.)
a.add_argument('--only',nargs='+')
args=a.parse_args()
folder=S/args.stem
movie=S/(args.stem+'.mp4')
out=S/(args.stem+'-proof')
player=S/(args.stem+'-check')
out.mkdir(exist_ok=True)
ledger=out/'proof.json'
started=time.monotonic()
sha=digest(movie)
receipt=json.loads((folder/'receipt.json').read_text(encoding='utf-8'))
if sha!=receipt['master_sha256']:raise ValueError('No valid render receipt.')
def read(path):return json.loads(path.read_text(encoding='utf-8'))
record=read(ledger) if ledger.exists() else {'movie':movie.name,'sha256':sha,'steps':{}}
if record['sha256']!=sha:raise ValueError('Movie changed since the previous proof.')
def run(*items):
    guard.budget(root)
    sp.run([sys.executable,*map(str,items)],check=True)
def stage(key,primary,minutes,func,script=None):
    if args.only and key not in args.only:return
    if key in record['steps']:
        if digest(primary)!=record['steps'][key]['sha256']:raise ValueError(f'Changed result at {key}.')
        return
    elapsed=time.monotonic()-started
    if args.cap and elapsed>30 and args.cap-elapsed<minutes*60:
        print(f'Resume at {key} with the same arguments.',flush=True)
        raise SystemExit(0)
    print(f'{key} starts at {elapsed:.1f} s',flush=True)
    t=time.monotonic()
    func()
    if not primary.is_file():raise FileNotFoundError(primary)
    row={'result':primary.name,'sha256':digest(primary),'seconds':round(time.monotonic()-t,2)}
    if script:row.update(script=script.name,script_sha256=digest(script))
    record['steps'][key]=row
    ledger.write_text(json.dumps(record,indent=2),encoding='utf-8')
    print(key,row,flush=True)
def formal():
    gates=[0,58,112,180,314,351,422,477,519,586,675,759,844,918,963,1069,1076,
           1181,1200,1236,1266,1350,1417,1478,1521,1575,1632,1717,1825,
           1978,2013,2036,2099,2204,2296,2349,2445,2516,2699]
    focus=[(58,959,948),(722,1009,552),(844,1012,400),(963,1010,707),(1183,473,480),
           (1350,966,539),(1417,734,700),(1521,1014,914),(2036,1224,507),
           (2099,961,546),(2445,791,820),(2699,788,382)]
    cmd=[review,movie,'--web','--strict-cadence','--minimum',40,'--seconds',45,'--fps',60,
         '--size','1920x1080','--max-peak',-1.2,'--html','--auto','--width',280,
         '--radius',6,'--out',player,'--cues',root/'cues.json','--frame',*gates]
    for f,x,y in focus:cmd.extend(['--detail',f,x,y])
    run(*cmd)
    report=read(player/'report.json')
    assert report['frames']==2700 and not report['errors']
    assert len(report['contacts'])==len(read(root/'cues.json'))
def phone():
    target=out/'phone.mp4'
    if target.exists():raise FileExistsError(target)
    vf='scale=384:216:flags=lanczos:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    af='pan=mono|c0=0.5*c0+0.5*c1,highpass=f=180,lowpass=f=7600,volume=-12dB'
    sp.run(['ffmpeg','-hide_banner','-v','error','-n','-threads','2','-i',str(movie),'-map','0:v:0','-map','0:a:0',
            '-filter_threads','1','-vf',vf,'-af',af,'-c:v','libx264','-preset','fast','-threads','3',
            '-crf','13','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)],check=True)
    checks=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(target)]))['streams']
    assert int(checks[0]['nb_frames'])==2700 and checks[1]['channels']==1
def main():
    run(root/'build.py','--check',movie)
    stage('boundaries',out/'comparison'/'boundaries.json',4.,
          lambda:run(S/'material_test.py',folder,movie,out/'comparison'),S/'material_test.py')
    stage('matches',out/'audio'/'matches.json',1.5,
          lambda:run(root/'match_audio.py',movie,out/'audio'),root/'match_audio.py')
    stage('board',out/'board.jpg',2.,lambda:run(root/'board.py',movie,out/'board.jpg'),root/'board.py')
    stage('review',player/'report.json',5.,formal,review)
    stage('controls',out/'interaction'/'interaction.json',2.,
          lambda:run(S/'read_controls.py',movie,out/'interaction'),S/'read_controls.py')
    stage('absolute',out/'absolute.json',1.5,
          lambda:run(S/'absolute_check.py',folder,out/'absolute.json'),S/'absolute_check.py')
    stage('phone',out/'phone.mp4',2.,phone)
    print('Completed steps',list(record['steps']),flush=True)
if __name__=='__main__':main()
