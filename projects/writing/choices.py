"""Read the four visual decisions against the same taken frames of the final film."""
from inputs import ROOT,budget,V
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import argparse

ROWS=[
 (183,'Reverse the page','turn2-0305','turn3-0305',
  'The page turns dark on “back”. A deeper color on the sides defines the edge of each white letter as it turns.'),
 (1267,'Put space back into 5 PM','note1-0380','note2-0380',
  'A hair more room beside the M keeps the two stems apart. We tip the line down towards the period.'),
 (1730,'Let the dot pass through','pts1-0255','pts2-0259',
  'We follow Friday’s period into the d. The closer view gives us a quarter of a second to see the rim of white paper around it.'),
 (2207,'Break the line','sig1-3678','sig3-3678',
  'The line break gives “point.” its own beat. The dot on its i comes from the pause after “Right.”')
]
def font(size,bold=False):
    return ImageFont.truetype(str(ROOT.parent/'assets'/('Semibold.ttf'if bold else 'Text.ttf')),size)
def print_sheet(name):
    if name:
        from smalltype import decoded
        movie=V/(name+'.mp4')
        def latest(f):return decoded(movie,f)
    else:
        from movie import Film,shutter
        scene=Film(768,2)
        def latest(f):return Image.frombytes('RGB',scene.sz,scene.expose(shutter(f)))
    paper=(240,241,245)
    ink=(20,21,24)
    muted=(85,87,97)
    width=448
    height=width*9//16
    inset=44
    left=[inset+j*(width+12)for j in range(3)]
    edge=left[-1]+width
    out=Image.new('RGB',(edge+inset,1630),paper)
    pen=ImageDraw.Draw(out)
    def write(x,y,s,size=18,b=False,color=ink,anchor='lt'):
        pen.text((x,y),s,font=font(size,b),fill=color,anchor=anchor)
    write(inset,36,'Right to the point.',52,True)
    write(edge,45,'Writing Tools   /   Apple Intelligence',19,True,anchor='rt')
    write(edge,76,'Motion study    •    Four decisions',16,color=muted,anchor='rt')
    for j,k in enumerate(('Study A','Study B','Final frame')):
        write(left[j],133,k,17,True)
    pen.line((inset,164,edge,164),fill=(115,117,127),width=1)
    for i,(frame,reason,first,second,how)in enumerate(ROWS):
        budget(ROOT)
        y=189+i*354
        write(left[0],y,reason,24,True)
        write(edge,y+3,'F'+str(frame)+'    /    '+format(frame/60.,'.3f')+' s',16,False,muted,'rt')
        for j,file in enumerate((first,second,None)):
            panel=Image.open(V/(file+'.png')).convert('RGB')if file else latest(frame)
            resized=panel.resize((width,height),Image.Resampling.LANCZOS)
            out.paste(resized,(left[j],y+38))
        assert pen.textlength(how,font=font(18))<edge-left[0]
        write(left[0],y+306,how,18,False,muted)
    dst=V/((name+'-'if name else '')+'choices.png')
    out.save(dst)
    print(dst)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--movie')
    print_sheet(p.parse_args().movie)

