"""Internal editorial prints, keeping the image and audio on the same clock."""
from music import *
from sequence import render
def proof(name,width,start,last,shutter,mode=()):
    picture=D/'cache'/f'{name}.mp4'
    if 'audio' not in mode:
        render(picture,width,start,last,shutter,15,'fine' in mode)
    for extra in (False,True) if 'both' in mode else (False,):
        n=name+('-other' if extra else '')
        s=compose(last/FPS,extra)
        y=s.finish()[start*T:last*T]
        fade(y,.018,.193)
        sf.write(D/'out'/f'{n}.wav',y,FS,subtype='PCM_24')
        (D/'prev'/f'{n}-cues.json').write_text(json.dumps(s.cues,indent=2),'utf8')
        sp.run(['ffmpeg','-nostdin','-v','error','-y','-threads','1','-i',str(picture),
                '-i',str(D/'out'/f'{n}.wav'),'-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart',
                '-ar','48000','-threads','2',str(D/'prev'/f'{n}.mp4')],check=True)
if __name__=='__main__':
    proof(sys.argv[1],*map(int,sys.argv[2:6]),sys.argv[6:])
