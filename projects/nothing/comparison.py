"""Scored-review adjuncts. Run in the same gate as the first picture test."""
from common import *
from PIL import Image,ImageDraw
import json

def print_contact():
    view=D/'print'
    card=json.loads((view/'print.json').read_text(encoding='utf8'))
    sheet=Image.new('RGB',(4*357,3*244),(25,31,42))
    labels=ImageDraw.Draw(sheet)
    for i,name in enumerate(card['files']):
        with Image.open(view/name) as image:
            assert image.size==(1740,1074) and image.mode=='RGB'
            image.draft('RGB',(352,217))
            rgb=image.resize((355,219),Image.Resampling.LANCZOS)
        x=357*(i%4);y=244*(i//4)
        sheet.paste(rgb,(x,y))
        labels.text((x+5,y+223),f'{i+1:02d}   {22.78-43.*i/11.:+.2f} deg',fill=(215,226,242))
    sheet.save(P/'print-twelve.jpg',quality=97,subsampling=0)
    print('Checked twelve stills',flush=True)

def compare_frames(ex):
    words=ex.film.words
    stamp=ex.film.seal
    rows=[
        (451,'outer windows'),(489,'glyph widths'),
        (589,'stop leaves the baseline'),(598,'under the letters'),(611,'arrival'),
        (2363,'the printed eye'),(2381,'trajectory'),(2396,'arrival at the symbol')
    ]
    w=608;h=342;line=h+23
    sheet=Image.new('RGB',(w*2,line*len(rows)),(25,31,42));labels=ImageDraw.Draw(sheet)
    try:
        for i,(frame,cue) in enumerate(rows):
            for col in [0,1]:
                words.carry_stop=bool(col)
                words.separate=bool(col)
                stamp.eye_match=bool(col)
                rgb=ex.rgb(frame)
                tile=Image.fromarray(rgb)
                tile.save(P/f'variant-{frame}-{col}.jpg',quality=97,subsampling=0)
                tile=tile.resize((w,h),Image.Resampling.LANCZOS)
                sheet.paste(tile,(col*w,i*line))
                label=('A','B')[col]
                labels.text((col*w+5,i*line+h+4),f'{label}   f{frame}   {cue}',fill=(216,225,240))
            guard.budget(D,10)
    finally:
        words.carry_stop=True
        words.separate=True
        stamp.eye_match=True
    sheet.save(P/'gesture-options.jpg',quality=97,subsampling=0)

def compositions(ex):
    assignments=[
        (438,'time slices'),(456,'registration'),(491,'letter widths'),
        (618,'first notch'),(623,'screen'),(754,'review'),
        (1517,'leading edge'),(1518,'slot lip'),(1735,'feed complete'),
        (1837,'turning'),(1932,'return'),(2015,'wing up'),
        (2286,'pair'),(2358,'last print'),(2444,'three vanes')]
    w=468;h=263
    sheet=Image.new('RGB',(w*3,(h+25)*5),(25,31,42));pen=ImageDraw.Draw(sheet)
    for i,(f,label) in enumerate(assignments):
        tile=Image.fromarray(ex.rgb(f))
        tile.save(P/f'choice-{f}.jpg',quality=97,subsampling=0)
        x=(i%3)*w;y=(i//3)*(h+25)
        sheet.paste(tile.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+5,y+h+4),f'{f}   {label}',fill=(214,226,240))
        guard.budget(D,10)
    sheet.save(P/'twelve-in-context.jpg',quality=97,subsampling=0)

def sounds():
    import mix
    for a,b,name in [(0,189,'entrance'),(442,695,'letters'),(1779,2242,'angle')]:
        p=mix.score(a,b); x,m=mix.produce(a,b,p)
        mix.wave_audition(x,'focus-'+name+'.wav')
        guard.budget(D,10)
