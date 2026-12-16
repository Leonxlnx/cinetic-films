"""Give the answer its own register while keeping the permission easy to read."""
from proofs import *
import approval
from approval import Vote
from reader import ordinates

SHIFTS=(Vote(0.,0.,0.,1049.),Vote(.29,4.2,.53,1049.),Vote(.47,.0,.68,1050.),
        Vote(.64,10.,.79,1054.))
def view(c,a,f):
    c.start(f)
    approval.edit_plate(c,f)
    return c.image()

def study(tag):
    c=Canvas(W)
    a=Spectrum(c)
    saved=approval.VOTE
    regions,frames,light=[],[],[]
    try:
        for vote in SHIFTS:
            approval.VOTE=vote
            guard.budget(ROOT,10)
            summary=[]
            for f in (1021,1078,1101):
                pic=view(c,a,f)
                s=pic.resize((422,237),Image.Resampling.LANCZOS)
                frames.append(s)
                x,y=approval.edit_pose(f)(approval.LEFT+54.,approval.TOP+553.)
                xx,yy=round(x),round(y)
                crop=pic.crop((xx-31,yy-147,xx+383,yy+99))
                regions.append(crop)
                a1=ordinates(crop)[96:156,148:298]
                a2=ordinates(crop)[169:229,148:298]
                bright,dark=map(lambda x:round(float(np.quantile(x,.946)),1),(a1,a2))
                summary.append([f,bright,dark])
            light.append(dict(vote=vote,decision=summary))
            print(vote,summary)
    finally:
        approval.VOTE=saved
        c.gpu()
        c.release()
    exportjson('test/'+tag+'.json',light)
    make_grid(regions,3).save('proof/'+tag+'-native.png',compress_level=2)
    make_grid(frames,3).save('proof/'+tag+'-wide.png',compress_level=2)
if __name__=='__main__':study(sys.argv[1])
