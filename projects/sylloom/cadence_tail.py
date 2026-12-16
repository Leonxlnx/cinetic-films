"""Private closing alternatives. Preserve the actual recording and the exact joint."""
from soundcheck import *

def room(age,edition):
    if edition=='D':return np.ones(len(age))
    if edition=='G':
        return np.interp(age,[86,87.10,87.42,87.68,87.84,87.93,88],dbv([0,0,-1.7,-8,-14,-13,0]))
    return np.interp(age,[86,87.10,87.42,87.68,87.84,87.93,88],
        dbv([0,0,-1,-5,-9,-7,0] if edition=='E'else [0,0,-2,-10,-20,-16,0]))

def close():
    x=colors(dry_cut('D'),'D')
    finish(x)
    fx,fxlist=accents('D')
    row=fxlist[-1]
    samples=np.arange(len(x),dtype=np.float64)
    beat0=(samples-FIRST)/BEAT
    book=[]
    for take in ('D','G','F'):
        control=room(beat0,take)
        control=signal.sosfiltfilt(signal.butter(2,56,'low',fs=R,output='sos'),control)
        part=fx.copy()
        if take=='G':
            a,b=row['start'],row['end']
            part[a:b]*=dbv(1.5)
        data=x*control[:,None]+part
        clip=isolated(*row['recipe'])
        marker=int(np.argmax(np.max(abs(clip),axis=1)))
        lo=max(0,marker-12*48)
        hi=min(len(clip),marker+54*48)
        print(take,locate(data,clip[lo:hi],row['start']+lo,marker-lo,row['attack_frame']))
        if take=='G':sf.write(P/'study'/'closing-stereo.wav',signal.resample_poly(data[sm(84):]*.8,1,2,axis=0),24000)
        y=data[sm(84):].mean(1)
        y[:2000]*=ramp(2000)
        book.extend([y,np.zeros(11520)])
    full=np.concatenate(book)
    full*=.86/np.max(abs(full))
    sf.write(P/'study'/'closing-comparison.wav',signal.resample_poly(full,1,2),24000)
if __name__=='__main__':close()
