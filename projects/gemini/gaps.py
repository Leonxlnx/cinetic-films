"""Inspect the nearest neighboring outlines in the concert typography.
Distances are in artwork pixels before the oblique. Negative means overlap.
"""
from typecase import *
import lettering as letters
import acts
import threads
import json

def pair(a0,b0):
    def depth(group,test):
        g=a(group);q=a(test)
        q=np.vstack((q,.5*(q+np.roll(q,-1,axis=0))))
        return max(cv.pointPolygonTest(g,(float(x),float(y)),True) for x,y in q)
    return -max(depth(a0,b0),depth(b0,a0))

def study(text,family,weight,width,tracking,size=None,span=None,height=None):
    spec=(family,weight,width,tracking)
    outlines=letters.outlines(text,*spec)
    if size is not None:
        p,em,advance=shape(text,family,weight,tracking,width)
        box=p.computeTightBounds()
        scale=a([box.width()*size/em,box.height()*size/em])
    else:scale=a([span,height])
    glyphs=[(txt,max(g,key=lambda p:abs(letters.area(p)))*scale)
            for txt,g in zip(text,outlines) if g]
    return [dict(letters=glyphs[i][0]+glyphs[i+1][0],gap=round(float(pair(glyphs[i][1],glyphs[i+1][1])),3))
            for i in range(len(glyphs)-1)]
def widths(i):
    w,h=acts.GATE[i]
    words=ROWS[i][ACT].split(' ')
    def tight(word):
        q,em,advance=shape(word,acts.FAMILIES[i],900,acts.TRACK[i],acts.WIDTHS[i])
        return q.computeTightBounds().width()/em
    weight=[tight(word) for word in words]
    return [(word,(w-(75.,94.,84.)[i])*k/sum(weight),h) for word,k in zip(words,weight)]
def report():
    table={}
    for i,(time,words,place) in enumerate(ROWS):
        for text,w,h in widths(i):
            table['poster '+text]=study(text,acts.FAMILIES[i],900,acts.WIDTHS[i],acts.TRACK[i],span=w,height=h)
        table['room '+place]=study(place,WIDE,770,112,ROOM_TRACKS[i],103.)
        table['row '+place]=study(place,WIDE,741,110,ROOM_TRACKS[i],126.)
        for k,text in enumerate((time,words,place)):
            w,h,weight,family,width,track,slant=threads.types()[i][k]
            table['cell '+text]=study(text,family,weight,width,track,span=w,height=h)
            table['sheet '+text]=study(text,CELL,434,100,.0,13.83*5.17)
    for t,weight,width,track in [('Three acts.',819,101,-.017),('One sheet.',815,104,-.019)]:
        table[t]=study(t,WIDE,weight,width,track,span=1570.,height=229.)
    return table
if __name__=='__main__':
    data=report()
    for key,items in data.items():
        worst=min(items,key=lambda q:q['gap'])
        print(key,worst['letters'],worst['gap'])
    (D/'cache'/'type-gaps.json').write_text(json.dumps(data,indent=2),'utf8')
