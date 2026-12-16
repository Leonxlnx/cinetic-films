from registration import *
import entry,live
def ride():
    from PIL import ImageDraw
    c=Camera(FORMATS['final'])
    runs=[(0.,.086,-.104),(.188,.231,-.041),(.106,.39,-.038)]
    labels=['A   current','B   lower','C   projected']
    motions=[(17,1172,750),(21,1172,750),(24,1172,750),(31,1197,726),
             (1181,1316,634),(1188,1332,614),(1193,1327,592),(1202,1378,566),(1210,1432,548)]
    t=Image.new('RGB',(480*len(runs),len(motions)*235),'#171b2a')
    g=ImageDraw.Draw(t)
    for col,test in enumerate(runs):
        entry.INCLINE,live.APPROACH,live.BOW=test
        for row,(f,x,y) in enumerate(motions):
            room()
            pic=c.picture(f)
            out=pic.crop((x-336,y-150,x+335,y+150)).resize((480,215),Image.Resampling.LANCZOS)
            t.paste(out,(col*480,row*235))
            g.text((col*480+8,row*235+216),f'{f}   {labels[col]}',fill='white')
    c.finish()
    t.save(H/'review'/'ride.jpg',quality=96,subsampling=0)
if __name__=='__main__':ride()
