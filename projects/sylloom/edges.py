"""Private text-boundary proof. One narrow crop per edge of each read."""
from camera import Raster, P, cv2, guard
import json
from PIL import Image, ImageDraw, ImageFont

def boundaries(cut=None):
    lines=[x for x in json.loads((P/'edit.json').read_text('utf-8-sig')) if 'line' in x]
    ys=(540,540,540,463,213,540,304,304,318,298,540,540,540)
    assert len(lines)==len(ys)
    sheet=Image.new('RGB',(975,len(lines)*123+5),(22,18,31))
    script=ImageDraw.Draw(sheet)
    face=ImageFont.truetype(str(P/'assets'/'Onest.ttf'),13)
    for i,(line,y) in enumerate(zip(lines,ys)):
        for q,k in enumerate([line['readable'],line['read_until']-1]):
            height=384
            dst=y-height//2
            if line['role']=='reuse' and q:dst-=106
            if cut is None:
                camera=Raster(480,height//4,.25,0,dst)
                pic=cv2.cvtColor(camera.frame(k),cv2.COLOR_BGRA2RGB)
            else:
                path=P/'proof'/(cut.name+'-frames')/f'frame-{k:04}.png'
                frame=cv2.imread(str(path))
                assert frame.shape==(cut.height,cut.width,3)
                a=round(cut.height*dst/1080)
                b=round(cut.height*(dst+height)/1080)
                piece=cv2.resize(frame[a:b],(480,height//4),interpolation=cv2.INTER_AREA)
                pic=cv2.cvtColor(piece,cv2.COLOR_BGR2RGB)
            x0,y0=5+q*485,5+i*123
            sheet.paste(Image.fromarray(pic),(x0,y0))
            tag='last' if q else 'first'
            script.text((x0+2,y0+98),f"{k:04}   {tag}     "+line['role'],font=face,fill=(229,218,250))
    part='' if cut is None else cut.name+'-'
    sheet.save(P/'proof'/(part+'read-edges.png'),compress_level=3)

def mechanics():
    from design_checks import audit
    from soundcheck import sf, contacts, C
    from onsets import measure
    from performance import inspect
    from typecheck import audit as reading_test
    from tag_check import audit as tag_audit
    reading_test()
    tag_audit()
    audit()
    inspect()
    x=sf.read(C/'program.wav',dtype='float32')[0]
    print(contacts(x,False))
    print(measure(x,'program',False))

def poses():
    from boards import sheet
    from film import film
    sheet(film,[429,432,442,457,1316,1328,1335,1348,2338,2343,2346,2400],
        'contact-revisions.png',412,4)
    sheet(film,[353,358,398,426,442,457,494,499,551,558,562,565,568,579,615,649,
                654,658,661,664,666,669,672,810,2505,2509,2512,2517],
        'cue-revisions.png',384,4)

if __name__=='__main__':
    import sys
    guard.budget(P,10)
    boundaries()
    if 'poses' in sys.argv:poses()
    if 'inspect' in sys.argv:mechanics()
