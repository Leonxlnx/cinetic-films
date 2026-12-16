"""Two native text runs meet twice in the edit. Preserve their shared ink."""
from studio import *
from desktop import sample
from docket import text,shape
from courtesy import REVISION
def press():
    # Coordinate x = 0 is the optical center of the message.
    def setting(c):
        c.translate(192,48);c.scale(169/80.5,169/80.5)
        text(c,REVISION,0,0,14,421,0xFFFFFF,.5)
    alpha=sample(setting,384,96,10)[:,:,3].copy()
    mat=sdf(alpha,10,.849)
    texture("byhand",pack_dist(cv.resize(mat,(3072,768),interpolation=cv.INTER_AREA)/9.))
    cols=[]
    for row,text0 in enumerate(("You’re invited, Mia","You make the call")):
        def render(c):
            z=write(c,text0,320,56+(4.7585 if row==0 else .1248),73,501,-.018,INTER,i=0xFFFFFF)
            print(text0,z.ink,z.baseline,[(m.text,round(m.ink[0]-320,2),round(m.ink[2]-320,2)) for m in z.clusters])
        im=sample(render,640,112,4)[:,:,3]
        cols.append(pack_dist(sdf(im,4,.621)/15.))
    texture('decision',np.concatenate(cols,axis=0))
if __name__=='__main__':press()
