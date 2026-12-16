"""Six graphic crossing proposals. The stamps are approximate editorial intent."""
from mention_depth import *

def mask(pg):stage(pg,2)
def side(pg):stage(pg,4)
def tap(pg):
    pg.clear(BLACK)
    scale=2.89
    x=960.-scale*actions_size()*.5
    with pg.clip(0.,0.,1920.,432.):
        pg.area(0.,0.,1920.,432.,WHITE)
        with pg.group(x,194.-201.*scale,scale):
            approval(pg,0.,0.,1.,.04)
    with pg.group(x,194.,scale):
        pointer(pg,choice_width('Allow once')-20.,47.,1.26,.1)
    pg.center(DONE,84.,960.,624.,'message',WHITE)

def pick(pg,k):
    (mask,side,reply_span,two_values,inward_proposal,tap)[k](pg)
if __name__=='__main__':
    guard.budget(P,10)
    sheet('proof/six.jpg',pick,['8.5','8.8','12.0','15.2','28.6','35.4'],2,649)
