"""All exchanges of paint routines at continuous edges, and selected frame edits."""
from joins import *
from pathlib import Path
FPS=60.
def boundaries():
    marks=transitions()+[2.214,2.77,(conversation.CHOOSE-.5)/FPS,conversation.CHOOSE/FPS,
           (conversation.CONFIRMED-.5)/FPS,conversation.CONFIRMED/FPS,7.804,
           (conversation.SEND-.5)/FPS,conversation.SEND/FPS,9.151,9.42,
           12.455,12.538,12.881,14.084,mint.FORM[0],mint.FORM[1],*mint.SPIN_A,*mint.SPIN_B,
           15.412,17.211,17.979,18.272,18.575,19.017,19.882,(recall.ENTER-.5)/FPS,
           21.511,22.241,23.508,23.592,23.806,24.073,
           25.18,25.327,25.53,27.86,30.228,33.632,34.82,34.989,36.462,36.626,36.671,
           37.176,38.163,(2304-.5)/FPS,38.4,39.919,39.972,39.997,40.04,40.123,40.201,40.742,41.529,42.19]
    return sorted(set(marks))
def survey(w=480):
    folder=S/f'branches-{w}'
    folder.mkdir(exist_ok=True)
    data=[]
    for t in boundaries():
        a=image(film.draw,t-.0000001,w)
        b=image(film.draw,t+.0000001,w)
        delta=cv.absdiff(a,b).max(axis=2)
        d=cv.dilate(delta,np.ones((3,3),np.uint8))
        _,high,_,focus=cv.minMaxLoc(cv.boxFilter(delta,cv.CV_32F,(w//15,w//15),normalize=True))
        row={'time':round(t,7),'mean':round(delta.mean().item(),5),
             'above_12':int((delta>12).sum()),'above_48':int((delta>48).sum()),
             'maximum':int(delta.max()),'block':round(high,4),'where':focus}
        data.append(row)
        if high>.12 or row['maximum']>=10:
            key=f'{t:.4f}'.replace('.','_')
            print(key,row,flush=True)
            stack=np.concatenate((a,b,np.repeat((np.minimum(delta.astype(np.float32)*5.,255.)).astype(np.uint8)[:,:,None],3,axis=2)),axis=0)
            encode(folder/f'{key}.png',stack)
    (folder/'statistics.json').write_text(json.dumps(data,indent=2))
if __name__=='__main__':survey(480)
