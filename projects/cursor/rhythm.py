"""A private score of overlapping copy, material handoffs and recorded contacts.
One horizontal measure is fifteen seconds. No movie frames are generated.
"""
from common import *
from html import escape
from math import floor
MEASURE=900
FPS=60
LENGTH=2700
ACTIONS=(
(0,51,'Load'),(51,98,'Transfer'),(98,145,'Select'),(145,191,'Next line'),
(191,235,'Letterforms'),(235,295,'Pull'),(295,378,'Request'),(378,481,'Agent'),
(481,537,'Find'),(537,593,'Files'),(593,667,'Function'),(667,716,'Verb'),
(716,768,'Start'),(768,818,'Jump'),(818,903,'Clear'),(903,942,'Ask'),
(942,1020,'Higher'),(1020,1086,'Select'),(1086,1101,'Type'),(1101,1138,'Pair'),
(1138,1173,'Copy'),(1173,1207,'Fold'),(1207,1224,'Ghost'),(1224,1260,'Tab'),(1260,1310,'Rise'),
(1310,1350,'Roll'),(1350,1440,'Focus'),(1440,1502,'Design'),(1502,1580,'Aim'),
(1580,1629,'Span'),(1629,1683,'Select'),(1683,1740,'Paint'),
(1740,1789,'Land'),(1789,1857,'Submit'),(1857,1946,'Condition'),
(1946,1999,'Extract'),(1999,2034,'Leap'),(2034,2076,'Impact'),
(2076,2118,'Fold'),(2118,2168,'Diff'),(2168,2256,'Review'),
(2256,2339,'Choice'),(2339,2391,'Keep'),(2391,2460,'New line'),
(2460,2512,'Draw'),(2512,2543,'Load'),(2543,2592,'Reveal'),(2592,2700,'Signature'))
W,H=2070,993
X0=144
SX=2.06
COLORS={'paper':'#f7f7f4','ink':'#26251e','faint':'#dfdfdc','comment':'#656760',
        'shift':'#e9b483','read':'#1f4382','cue':'#ca4709','music':'#17448a','area':'#e7ebee'}
def run():
    edit=load('edit.json')
    cues=load('cues.json')
    music={q['frame'] for q in load('refs/mix-log.json')['music']}
    assert ACTIONS[0][0]==0 and ACTIONS[-1][1]==LENGTH
    assert all(a[1]==b[0] for a,b in zip(ACTIONS,ACTIONS[1:]))
    words=[]
    spans=[0]*LENGTH
    lane_ends=[]
    for item in edit:
        if 'line' not in item:continue
        start,readable,end=item['frame'],item['readable'],item['read_until']
        for f in range(readable,end):spans[f]+=1
        lane=next((i for i,f in enumerate(lane_ends) if f<=start),len(lane_ends))
        if lane==len(lane_ends):lane_ends.append(end)
        else:lane_ends[lane]=end
        words.append(dict(start=start,first=readable,end=end,text=item['line'],lane=lane))
    gaps=[]
    start=None
    for i,n in enumerate(spans+[1]):
        if not n and start is None:start=i
        elif n and start is not None:gaps.append([start,i]);start=None
    summary=dict(clauses=len(words),written_words=sum(len(x['text'].split()) for x in words),
         readable_seconds=round(sum(n>0 for n in spans)/60.,3),
         concurrent_seconds=round(sum(n>1 for n in spans)/60.,3),
         spaces=[q for q in gaps if q[1]-q[0]>28],lanes=len(lane_ends),
         visual_boundaries=ACTIONS,cues=len(cues),music=len(music))
    print({k:v for k,v in summary.items() if k!='visual_boundaries'})
    save('proofs/rhythm.json',summary)
    doc=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
         '<style>text{font-family:Arial,sans-serif;font-kerning:normal}</style>']
    def band(x,y,w,h,tone):
        doc.append(f'<rect x="{x:.2f}" y="{y}" width="{w:.2f}" height="{h}" fill="{COLORS[tone]}"/>')
    def word(s,x,y,tone='ink',size=16):
        doc.append(f'<text x="{x:.2f}" y="{y}" font-size="{size}" fill="{COLORS[tone]}">{escape(str(s))}</text>')
    def short(s,w):
        k=max(1,int((w-10.)/7.9))
        if len(s)<=k:return s
        return s[:max(1,k-1)].rstrip()+'…'
    band(0,0,W,H,'paper')
    word('Cursor · Make It Jump',40.,49,'ink',31)
    word('Editorial rehearsal  /  60 frames per second',40.,78,'comment',18)
    for i,(label,col) in enumerate((('Motion in','shift'),('Readable','read'),('Recorded effect','cue'),('Musical attack','music'))):
        x=1260.+i*198.
        band(x,37,8.,21,col)
        word(label,x+18.,54,'comment')
    for section in range(3):
        base=116+284*section
        a=section*MEASURE
        b=a+MEASURE
        def pos(frame):return X0+(max(a,min(frame,b))-a)*SX
        for f in range(a,b+1,60):
            x=pos(f)
            band(x,base+8,1.,217,'faint')
            word(str(f//FPS)+'s',x+2.,base,'comment',15)
        for label,y in [('Copy',base+46),('Picture',base+127),('Sound',base+188)]:
            word(label,40.,y,'comment',17)
        for row in words:
            if row['start']>=b or row['end']<a:continue
            y=base+17+29*row['lane']
            x,read,end=map(pos,(row['start'],row['first'],row['end']))
            if read>x:band(x,y,read-x,26,'shift')
            if end>read:band(read,y,end-read,26,'read')
            if end-read>46.:word(short(row['text'],end-read),read+6.,y+18,'paper',14)
        for low,high,name in ACTIONS:
            if high<=a or low>=b:continue
            x0,x1=pos(low),pos(high)
            band(x0,base+107,max(0.,x1-x0-1.),30,'area')
            if x1-x0>38.:word(short(name,x1-x0),x0+5.,base+127,'ink',14)
        for shot in cues:
            f=shot['frame']
            if f<a or f>=b:continue
            col='music' if f in music else 'cue'
            x=pos(f)
            band(x,base+154,3.8,43,col)
            word(f,x+5.,base+176,col,14)
        if b<LENGTH:band(40,base+241,W-85,1,'faint')
    word('The line breaks here follow the clock. Each label begins on a real onset or a change in the image.',40.,974,'comment',15)
    doc.append('</svg>')
    Path('proofs/rhythm.svg').write_text('\n'.join(doc),encoding='utf8')
if __name__=='__main__':run()
