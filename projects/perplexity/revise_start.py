"""Compare a dry cut and a physically wet cut to the photo attachment."""
from machine import *
o=P/'opening.py'
base=P/'ref/early-title.txt'
if not base.exists():base.write_bytes(o.read_bytes())
x=base.read_text(encoding="utf-8-sig")
x=x.replace('from frame import *','from frame import *\nimport rim\nMENISCUS=0.\nNEGATIVE=0.')
x=x.replace('''    why=(x,y,smooth(f,8,19),smooth(f,25,32))''','''    if NEGATIVE>0.:
        # Tilt the opaque gobo on its support. The physical domain of
        # vanishing reflectance now wipes across, revealing letters in turn.
        landing=smooth(f,-2.,24.)
        aim=(aim[0]-.042*(1.-landing),aim[1]+NEGATIVE*.112*(1.-landing))
        why=(x,y,1.,smooth(f,25.,32.))
    else:
        why=(x,y,smooth(f,8,19),smooth(f,25,32))''')
x=x.replace('''        mask=closed_spline(aperture_pts(f))''','''        perimeter=aperture_pts(f)
        mask=closed_spline(perimeter)''')
x=x.replace('''        if a>0:
            drawpath''','''        if MENISCUS:
            rim.stripe(c,perimeter,f,MENISCUS)
        elif a>0:
            drawpath''')
o.write_text(x,encoding='utf-8')
f=P/'build.py'
text=f.read_text(encoding='utf-8-sig')
if "'rim.py'" not in text:
    text=text.replace("'paper.py','frame.py'","'paper.py','rim.py','frame.py'")
    f.write_text(text,encoding='utf-8')
