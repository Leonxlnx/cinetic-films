"""Launch a dedicated headless factory process for this project only."""
from pathlib import Path
import sys, os, subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
guard.budget(P,10)
BIN=Path(os.environ.get('BLENDER52','C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'))
if not BIN.exists():sys.exit('Point BLENDER52 at a Blender 5.2 LTS executable')
script=(P/'studio'/sys.argv[1]).resolve()
if script.parent!=P/'studio' or script.suffix!='.py':sys.exit('Expected a project scene script')
env=os.environ.copy()
for key in ('TMP','TEMP','BLENDER_USER_CONFIG','BLENDER_USER_SCRIPTS','BLENDER_USER_EXTENSIONS'):
    d=P/'frames'/('tmp' if key in ['TMP','TEMP'] else key.lower())
    d.mkdir(exist_ok=True)
    env[key]=str(d)
env['PYTHONDONTWRITEBYTECODE']='1'
subprocess.run([str(BIN),'--background','--factory-startup','--offline-mode','--disable-autoexec','--threads','3',
                '--python-exit-code','1','--python',str(script),'--',*sys.argv[2:]],check=True,cwd=P,env=env)

