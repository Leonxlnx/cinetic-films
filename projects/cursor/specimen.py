from ink import *
def sheet():
    b=Board(1120,.815)
    c=b.c
    for i,k in enumerate(['geist','onest','inter','plus','dmsans']):
        y=105+i*310
        label(c,k,22,32,y-62)
        q=shape('Make the words jump over the cursor.',k,460,-.035)
        size=q.fit(114,1640)
        q.stamp(c,q.locate(size,960,y),size,DARK,1)
        p=shape('plain English.',k,485,-.04)
        p.stamp(c,p.locate(113,571,y+133),113,DARK,1)
        r=shape('Agent finds the files',k,432,-.029)
        r.stamp(c,r.locate(83,1395,y+135),83,DARK,1)
        print(k,size,round(q.width*size))
    b.save('proofs/shaping.jpg')
if __name__=="__main__":sheet()
