import sys, os, time
from pathlib import Path
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent))
import guard
guard.gentle()
guard.budget(p,10)
os.chdir(p)
from PIL import Image
for i in sys.argv[1:]:
    a=Image.open(i)
    print(i,a.size)
    a.thumbnail((1280,790))
    a.convert('RGB').save(Path('ref')/('s_'+Path(i).stem+'.jpg'), quality=93)
