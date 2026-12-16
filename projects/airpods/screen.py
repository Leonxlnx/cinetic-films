"""One bounded production queue slot, including optional picture checkpoints.

The runner releases the slot between batches. Each completed stage keeps an
individual record that refers to the same movie hash and review code.
"""
from pathlib import Path
import sys,time,json,subprocess,argparse
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from guard import gentle,budget
gentle()
from masterplan import valid,file_hash,save,inputs

def run(step,*args):
    print('Executing',step,*args,flush=True)
    subprocess.run([sys.executable,str(BASE/(step+'.py')),*map(str,args)],check=True)

def main(name,limit):
    first=time.monotonic()
    def left():return limit-(time.monotonic()-first)
    version=valid(name)
    if not 120<=limit<=1440:raise ValueError(limit)
    movie=BASE/(name+'.mp4')
    receipt=BASE/'parts'/version/'state.json'
    if not receipt.exists():raise FileNotFoundError('Start production with master.py first.')
    state=json.loads(receipt.read_text('utf8'))
    if not state.get('output'):
        run('master','--name',version,'--seconds',min(1260,int(left()-25)))
        state=json.loads(receipt.read_text('utf8'))
        if not state.get('output'):
            print('Ready to resume picture with screen.py',flush=True)
            return
    budget(BASE)
    digest=file_hash(movie)
    assert digest==state['output']['sha256']
    assert inputs()[0]==state['render']
    proof='audit-'+version
    folder=BASE/proof
    folder.mkdir(exist_ok=True,parents=True)
    record=folder/'screen.json'
    log=json.loads(record.read_text('utf8')) if record.exists() else {'sha256':digest,'stages':{}}
    if log['sha256']!=digest:raise ValueError('Previous evidence is for a different movie.')
    args=['--name',name,'--proof',proof]
    commands=[
      ('cover',35,['--choose','G','--width',2560],BASE/'art'/'cover-G.jpg'),
      ('audit',510,[movie,'--size','1920x1080','--fps',60,'--web','--strict-cadence','--minimum',40,
               '--max-peak',-1,'--auto','--html','--radius',5,'--width',288,
               '--detail',430,923,466,'--detail',615,1450,464,
               '--detail',985,955,525,'--detail',2404,963,429,
               '--cues',BASE/'cues.json','--out',folder],folder/'report.json'),
      ('joints',230,args,folder/'joints.json'),
      ('vision',100,args,folder/'overview.jpg'),
      ('readability',125,args+['--width',1920],folder/'readability.json'),
      ('soundmap',90,args,folder/'sound.json'),
      ('audit_mix',140,args,folder/'source-matches.json'),
      ('cue_controls',160,args,folder/'source-controls.json'),
    ]
    for step,estimate,options,witness in commands:
        budget(BASE)
        previous=log['stages'].get(step)
        code=file_hash(BASE/(step+'.py'))
        if (previous and witness.exists() and previous['code']==code and
                previous['witness']==file_hash(witness)):
            continue
        if left()<estimate:
            print('Ready to resume',step,'with screen.py',flush=True)
            return
        tick=time.monotonic()
        run(step,*options)
        log['stages'][step]=dict(code=code,witness=file_hash(witness),name=witness.name,
                                  seconds=round(time.monotonic()-tick,3))
        save(record,log)
        print('Recorded',step,log['stages'][step],'remaining',round(left()),flush=True)
    print('All checks completed',record,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='master-a')
    p.add_argument('--seconds',type=int,default=1280)
    a=p.parse_args()
    main(a.name,a.seconds)
