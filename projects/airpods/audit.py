"""Invoke the workspace edition of Cinetic review with local process limits."""
from pathlib import Path
import runpy,sys,subprocess
HERE=Path(__file__).resolve().parent
PROJECTS=HERE.parent
sys.path.insert(0,str(PROJECTS))
from guard import gentle,budget
gentle()
budget(HERE)
SCRIPT=PROJECTS.parent/'cinetic-studio'/'scripts'/'review.py'
if not SCRIPT.is_file():raise FileNotFoundError(SCRIPT)
Popen=subprocess.Popen
class Bounded(Popen):
    def __init__(self,args,*a,**kw):
        if isinstance(args,list) and args[0]=='ffmpeg':
            args=args[:1]+['-threads','2','-filter_threads','2']+args[1:]
        super().__init__(args,*a,**kw)
subprocess.Popen=Bounded
runpy.run_path(str(SCRIPT),run_name='__main__')
