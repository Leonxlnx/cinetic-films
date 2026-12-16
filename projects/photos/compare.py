"""Compact editorial reference for the two replacement sections. Queue only."""
from optics import *
from conform import PROOF
import cv2 as cv
cv.setNumThreads(1)
SETS={
 'order': [1153,1155,1157,1159,1161,1163,1165,1166,1167,1168,1169,1171,1173,1175,1179,1183,1187,1192,1198,1205],
 'track': [1305,1326,1366,1387,1414,1468,1484,1487,1489,1491,1493,1495,1497,1499,1502,1506,1513,1528,1556,1596],
 'match': [1598,1602,1606,1610,1614,1618,1622,1626,1630,1634,1644,1654,1664,1673,1683,1691,1699,1701,1707,1718],
 'copy':  [2261,2266,2299,2339,2364,2369,2380,2395,2411,2430,2434,2442,2467,2495,2513,2523,2532,2536,2547,2558],
}
def frames(path,start):
    got={}
    target=set(k for arr in SETS.values() for k in arr)|{1166,1173,1492,1541,1609,2495}
    src=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    assert src.isOpened()
    index=0
    while src.grab():
        f=index+start
        if f in target:
            ok,img=src.retrieve()
            assert ok
            got[f]=img
        index+=1
    src.release()
    return got
def sequences():
    first=frames(PROOF/'second-middle.mp4',1054)
    first.update(frames(PROOF/'second-close.mp4',2220))
    earlier=frames(PROOF/'rough.mp4',0)
    for k,index in SETS.items():
        pile=[]
        row=[]
        for i,j in enumerate(index):
            still=first[j]
            plate=np.empty((236,390,3),np.uint8)
            plate[:]=23
            plate[:216,:384]=cv.resize(still,(384,216),interpolation=cv.INTER_AREA)
            cv.putText(plate,str(j),(5,231),cv.FONT_HERSHEY_DUPLEX,.45,(219,219,219),1,cv.LINE_AA)
            row.append(plate)
            if (i+1)%5==0:
                pile.append(np.concatenate(row,1))
                row=[]
        cv.imwrite(str(PROOF/f'compare-{k}.jpg'),np.concatenate(pile),[cv.IMWRITE_JPEG_QUALITY,96])
    compare=[]
    for f in [1166,1173,1492,1541,1609,2495]:
        compare.append(np.concatenate([cv.resize(s[f],(480,270),interpolation=cv.INTER_AREA) for s in (earlier,first)],1))
    cv.imwrite(str(PROOF/'revisions.jpg'),np.concatenate(compare),[cv.IMWRITE_JPEG_QUALITY,96])
if __name__=='__main__':sequences()

