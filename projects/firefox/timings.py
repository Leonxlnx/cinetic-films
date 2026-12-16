"""CPU profiling and measured local exposure budget."""
from screen import *
import pstats,cProfile,io
def sample(fn,t,w,head=14):
    still(fn,t,w)
    pr=cProfile.Profile()
    pr.enable();still(fn,t,w);pr.disable()
    s=io.StringIO()
    pstats.Stats(pr,stream=s).strip_dirs().sort_stats('tottime').print_stats(head)
    print(t,w,s.getvalue(),flush=True)
if __name__=='__main__':
    func=importlib.import_module(sys.argv[1]).act
    for tk in sys.argv[3:]:
        guard.budget(ROOT,10); sample(func,int(tk),int(sys.argv[2]))

