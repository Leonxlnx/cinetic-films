"""Contact boards and checks for the three-station edit and the arrival handoff."""
from projection import *
import siding as B
def cut(c,f):
    T.resolve(c,f)
def mask(c,f):
    c.clear(col(E.PAPER))
    # test at the actual baseline and a compact 1.65x blow-up
    c.scale(1.48,1.48);c.translate(-311,37)
    E.station_names(c,f);E.answer(c,f)
def cards():
    ff=[699,714,724,733,739,745,750,756,762,768,774,781]
    contact([(f,cut) for f in ff],'layout-actions',544,3)
    ff=[789,795,801,807,813,819,824,829,833,837,842,847,851,852,874,903,922,936]
    contact([(f,cut) for f in ff],'layout-trials',512,3)
    ff=[2289,2294,2296,2298,2300,2303,2306,2320,2418,2424,2429,2432,2435,2438,2441,2445,2449,2455]
    contact([(f,mask) for f in ff],'layout-names',464,3)
    still(lambda c:cut(c,1219),'layout-review',1280)
    still(lambda c:cut(c,534),'layout-threads',1280)
    for f in [784,805,818]:still(lambda c:cut(c,f),'layout-'+str(f),1280)
if __name__=='__main__':
    cards()
    import runpy,spacing,registration
    runpy.run_path(str(P/'edit.py'),run_name='__main__')
    spacing.run_check()
    registration.inspect()
    import signaling
    signaling.verify(P/'proof'/'preview.mp4')

