"""Private measurement of direct match window lengths before encoding.

A broad musical event and a short cloth snap should not necessarily have
identical reference intervals. Use the same rule for all sounds in a class.
"""
from soundcheck import *

def study():
    tape=sf.read(C/'program.wav',dtype='float32')[0]
    fx=json.loads((C/'effects.json').read_text('utf-8'))
    measures=[]
    for row in fx:
        x=isolated(*row['recipe'])
        impulse=np.max(abs(x),axis=1)
        if row['name']=='cloth':mark=int(np.argmax(impulse))
        else:mark=int(np.argmax(impulse>=impulse.max()*.1))
        choices=[]
        for a,b in [(30,82),(12,54),(8,36),(5,26),(4,16)]:
            k=max(0,mark-a*48);e=min(len(x),mark+b*48)
            hit=locate(tape,x[k:e],row['start']+k,mark-k,row['attack_frame'])
            choices.append(dict(before=a,after=b,**hit))
        measures.append(dict(name=row['name'],frame=row['attack_frame'],windows=choices))
    emit(P/'study'/'onset-windows.json',measures)
    for name in ['kick','clap','cloth']:
        ss=[r for r in measures if r['name']==name]
        print(name,len(ss),'sources')
        for q in range(5):
            out=[r['windows'][q]for r in ss]
            print(out[0]['before'],out[0]['after'],sum(r['evidence']=='match'for r in out),
                  'exact',sum(abs(r['alignment_samples'])<=12 for r in out),
                  'min/med/max correlation',np.round(np.percentile([r['correlation']for r in out],[0,50,100]),3))
    print('release cloth',[(r['correlation'],r['alignment_samples'],r['evidence'])for r in measures[-1]['windows']])

if __name__=='__main__':study()
