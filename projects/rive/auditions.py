"""Private matched-score listening tests for one shared shot. No visual outputs."""
from mix import *
START=620
END=1218
CONTACT=697
def alternative():
    # The central press receives a new downbeat from a 128 BPM house piece.
    # Limit the decoder to the excerpt, +100 ms for the initial synthesis window.
    first=225.270-(CONTACT-START)/60
    n=F(END-START)
    cmd=['-ss',first-.10,'-t',(n/FS)+.25,'-i',M/'h0.mp3','-vn','-ar',FS,'-ac',2,'-f','f32le','pipe:1']
    raw=ff(cmd,stdout=subprocess.PIPE).stdout
    song=np.frombuffer(raw,'<f').reshape(-1,2)[J(.1):J(.1)+n].copy()
    foley=designed()
    region=position(np.zeros((LEN,2),'f'),foley)[F(START):F(END)]
    layer=cue_gain(foley)[F(START):F(END)]
    mix=song*float(g(-16.42-loud(song)))*layer+region
    return mix
def trial():
    source=sf.read(M/'master.wav',dtype='float32')[0][F(START):F(END)]
    rows=[]
    for name,p in [('coming-home',source),('black-light',alternative())]:
        fade(p,.042,.053)
        wave,metrics=normalize(p,-15.0,-2.62)
        write24('try-'+name,wave)
        metrics.update(name=name,cue=CONTACT,in_point=START,out_point=END)
        rows.append(metrics)
        print(name,metrics['out'])
    save(N/'audition-proof.json',rows)
if __name__=='__main__':trial()
