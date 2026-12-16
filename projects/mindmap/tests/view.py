from silk import *
if __name__=='__main__':
    rows=[]
    for b in (29.094,29.35,29.549,29.737,29.89,30.034,30.186,30.339):
        rows.append(np.hstack([material(b,3,368,0.,i) for i in range(3)]))
    cv.imwrite(str(F/'silkE.png'),np.vstack(rows),[cv.IMWRITE_PNG_COMPRESSION,1])
