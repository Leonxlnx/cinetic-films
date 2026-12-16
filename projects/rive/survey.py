"""Isolated UI stress points and small format editorial proof. No video."""
from film import *
from plates import board
from PIL import Image,ImageDraw
def crop(name,times,W0=720,H0=352):
    R=Renderer(1080)
    out=Image.new('RGB',(W0*2+9,H0*math.ceil(len(times)/2)+3*(math.ceil(len(times)/2)+1)),'#525357')
    for j,(f,x,y) in enumerate(times):
        a,b=max(0,min(W-W0,round(x-W0/2))),max(0,min(H-H0,round(y-H0/2)))
        q=R.exposed(f)[b:b+H0,a:a+W0]
        area=Image.fromarray(q).convert('RGB')
        out.paste(area,(3+(j%2)*(W0+3),3+(j//2)*(H0+3)))
    out.save(P/(name+'.png'),compress_level=2)
def first():
    crop('editor-forms',[(472,1155,657),(591,359,857),(591,1561,871),
                         (892,380,912),(1313,1204,731),(1345,1327,636)])
    crop('letter-forms',[(69,659,537),(151,955,517),(324,826,539),(827,771,546),
                         (1153,1306,510),(2515,926,536)],686,312)
def lines():
    speech=read(D/'edit.json')
    board('film','tones',4,390,[b['sample'] for b in speech if 'line' in b])
if __name__=='__main__':
    first();lines()
