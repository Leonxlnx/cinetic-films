"""Clock face in the exact same optical size and weight as the confirmation."""
from studio import *
from desktop import sample
from docket import shape, text
from courtesy import CONFIRM
def clock():
    def layout(c):
        text(c,CONFIRM,128,14,14,422,0xffffff,.5)
        for k,s in enumerate('0123456789:'):
            text(c,s,10+19*k,42,14,422,0xffffff,.5)
        text(c,'AM',230,42,12.25,441,0xFFFFFF,.5,k=-.023)
        text(c,'Thursday',128,70,14,422,0xffffff,.5)
        text(c,'9:00 AM',128,98,14,422,0xffffff,.5)
        text(c,'9:00 AM ET',128,126,14,422,0xffffff,.5)
    z=sample(layout,256,140,14)
    d=sdf(z[:,:,3],14,.72)
    texture('eastern',pack_dist(cv.resize(d,(3072,1680),interpolation=cv.INTER_AREA)/5.))
    for sampleText in [CONFIRM,'Thursday','8:57 AM','9:00 AM','AM']:
        run=shape(sampleText,14,422)
        print(sampleText,run.ink,run.baseline)
if __name__=='__main__':clock()
