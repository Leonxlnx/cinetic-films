"""Small proof boards for the hardest contacts. Run via projects/queue_run.py."""
from boards import board
from draw import *
def exchange(c,t):
    from opening import intro
    intro(c,t%100,t>100)
def lettering():
    board('desk.exchange',[51,53,55,57,59,61,63,65,151,153,155,157,159,161,163,165],'exitIdeas',416,4)
    board('hold.legato',[120,184,301,328,440,551,619,672,975,1127,1267,1395],'read',392,4,1920)
def sound():
    from score import Window,level_for_audition,sf,signal
    for lo,hi,tag in [(528,1009,'drums'),(1030,1511,'hold'),(2226,2700,'coda')]:
        audition=Window(lo,hi).mix()
        y=level_for_audition(audition)
        sf.write(OUT/(tag+'.wav'),signal.resample_poly(y.mean(axis=1),1,2),24000)
if __name__=='__main__':
    for job in sys.argv[1:]:globals()[job]()
