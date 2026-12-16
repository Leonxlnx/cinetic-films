"""Editorial plates and their mix stems. Every frame spans exactly 800 stereo samples."""
from gate import *
import soundfile as sf
def amplitudes(path,f):
    fs=48000
    t=f*800
    # Hold a 20-frame window, including ten frames of lead.
    x,sr=sf.read(H/path,start=t-8000,stop=t+8000,dtype='float32')
    assert sr==fs and x.shape==(16000,2)
    a=np.sqrt(np.mean(x.reshape(320,50,2)**2,axis=(1,2)))
    db=np.clip(20.*np.log10(a+1.e-9),-53.,-7.)
    return (db+53.)/46.
def draw():
    lens=Camera(FORMATS['final'])
    anchors=(17,326,394,529,635,1184,1543,1937,2211,2503)
    place={r['frame']:r for r in load(H/'decoded-aac-trial.json')['events']}
    paper=Image.new('RGB',(320*3,245*4),'#141927')
    pen=ImageDraw.Draw(paper)
    face=font(11);sub=font(12)
    for i,f in enumerate(anchors):
        room()
        item=place[f]
        pic=lens.picture(f)
        small=pic.resize((320,180),Image.Resampling.LANCZOS)
        x=(i%3)*320;y=(i//3)*245
        paper.paste(small,(x,y))
        # Two lanes use a common dB scale.
        for k,name in enumerate(('music.wav','effects.wav')):
            lane=amplitudes(name,f)
            offset=y+180+18*k
            ink='#7089b4' if not k else '#78dbfc'
            for j,v in enumerate(lane):
                h=round(v*15.)
                if h:pen.line((x+j,offset+16-h,x+j,offset+16),fill=ink)
        for j in (0,80,240):
            pen.line((x+j,y+181,x+j,y+217),fill='#3a4351')
        pen.line((x+160,y+181,x+160,y+217),fill='#ffb357')
        label='F'+str(f)+'    '+item['action']
        pen.text((x+8,y+220),label,font=face,fill='white')
    pen.text((342,789),'Point to it.   /   Codex desktop app',font=font(24,'Display'),fill='#eef2fe')
    pen.text((343,844),'Each still sits above its own 20-frame audio window.',font=sub,fill='white')
    pen.text((343,866),'The amber line is the gesture. Both traces use the same level scale.',font=sub,fill='white')
    pen.text((343,900),'Music',font=sub,fill='#90aadd');pen.text((440,900),'Contact and motion',font=sub,fill='#78dbfc')
    lens.finish()
    paper.save(V/'contacts.jpg',quality=96,subsampling=0)
if __name__=='__main__':draw()
