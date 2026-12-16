from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import instrument as inst
from instrument import *
import threads
from PIL import ImageDraw
native=(D/'revision/lineup-B')
def source(name):
    old=native/name
    return (old if old.is_file() else D/name).read_text('utf8')
vert=source('cloth.vert');frag=source('cloth.glsl')
vert=vert.replace('out vec3 local;','flat out vec3 openings;\nout vec3 local;')
vert=vert.replace(' if(variant>0){',' openings=vec3(.0);\n if(variant>0){',1)
vert=vert.replace('    broaden=ease((localAge+.031)/.324);','''    // Give each crossing one clock. Its aperture cuts the vertical band
    // and lets light onto all the horizontal strips directly beneath it.
    vec3 widths;
    for(int col=0;col<3;col++)
        widths[col]=ease((clock-28.912-.135*float(col)+.031)/.324);
    openings=smoothstep(.073,.476,widths);
    broaden=warp?widths[j]:ease((localAge+.031)/.324);''')
frag=frag.replace('in vec3 local;','flat in vec3 openings;\nin vec3 local;')
frag=frag.replace('float aperture=smoothstep(.073,.476,spread);','float aperture=openings[j];')
where='    partnerArrival=smoothstep(onset-.083-.069*float(j),onset+.079-.069*float(j),clock);'
uniform=frag.replace(where,where+'\n    partnerArrival*=1.-openings[i];')
soft=frag.replace(where,where+'''
    // Integrate the open interval across the penumbra of the strip above.
    // The blurred edges move apart with the real aperture. At full width
    // the whole cell is clear and the contact shadow is gone.
    float part=openings[i];
    float ext=(.5*body.y+12.)*part;
    float pen=mix(34.,11.,part);
    float y=local.y-across.z-float(j)*across.y;
    float lit=smoothstep(-pen,pen,y+ext)-smoothstep(-pen,pen,y-ext);
    partnerArrival*=1.-lit;''')
def preview():
    alternate={'old':(source('cloth.vert'),source('cloth.glsl')),'straight':(vert,uniform),'spread':(vert,soft)}
    W=576;w=241;h=117
    times=[1754,1755,1756,1757,1758,1763]
    board=Image.new('RGB',(3*w,(h+17)*len(times)),(20,25,32))
    pen=ImageDraw.Draw(board);s=Stage(W)
    get=inst.glsource
    for j,(kind,(v,g)) in enumerate(alternate.items()):
        def lookup(name):
            return v if name=='cloth.vert' else g if name=='cloth.glsl' else get(name)
        inst.glsource=threads.glsource=lookup
        s.bank.pop('warp',None)
        for i,k in enumerate(times):
            guard.budget(D);s.frame()
            threads.expose(s,k/60.);s.resolve(1.)
            img=Image.fromarray(s.read())
            board.paste(img.crop((335,117,335+w,117+h)),(j*w,i*(h+17)))
            pen.text((j*w+6,(i+1)*(h+17)-16),f'{k}   {kind}',fill=(220,221,233))
    board.save(D/'cache/light-options.png')
    (D/'cache/soft.vert').write_text(vert,'utf8')
    (D/'cache/soft.glsl').write_text(soft,'utf8')
if __name__=='__main__':preview()

