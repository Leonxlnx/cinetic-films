"""Carry the caption through the cut without shifting the optical contact."""
from machine import *
root=P/'ref/early-fields'
def edit(name,what):
    before=root/(name+'-third.txt')
    if not before.exists():before.write_bytes((P/name).read_bytes())
    original=before.read_text(encoding="utf-8-sig")
    revised=what(original)
    (P/name).write_text(revised,encoding="utf-8")
def change_opening(x):
    x=x.replace('''            elif f>=145:align=max(align,measured)''','''            elif k==3:
                # The last words wait on their mark as the noun opens a
                # gap. A smooth minimum removes a 67 px switch on the
                # first fractional sample of the inserted phrase.
                under=max(0.,54.-abs(C-measured))
                align=min(C,measured)-under*under/216.''')
    x=x.replace('''            align=align
            alpha=''','''            alpha=''')
    x=x.replace('''def still_photo(c,s):''','''def home_field(c,s,f):
    # The focus glow changes only in value. Keep its exact native sample
    # underneath the moving words, which expose at a shorter shutter.
    k=int(round(f))
    cache=s.assets.get('focus_base')
    if cache is None or cache[0]!=k:
        sheet=sk.Surface(s.w,s.h)
        cc=sheet.getCanvas()
        cc.clear(color(PAPER))
        cc.scale(s.z,s.z)
        compose_home(cc,k)
        cache=(k,sheet.makeImageSnapshot())
        s.assets['focus_base']=cache
    c.save()
    c.resetMatrix()
    c.drawImage(cache[1],0.,0.)
    c.restore()
def still_photo(c,s):''')
    x=x.replace('''        compose_home(c,f)
        phrase(c,f,INK,x)
        perimeter''','''        home_field(c,s,f)
        phrase(c,f,INK,x)
        perimeter''')
    return x
def change_study(x):
    # Match the pulse's two-dimensional position exactly on the inner cut.
    return x.replace('POLISH=0.','POLISH=1.72').replace('mix(751.,635.,q),','mix(783.923,635.,q),').replace('mix(386.,526.,q),','mix(464.361,526.,q),')
def change_film(x):
    x=x.replace("261,275,.186,7","261,275,.139,6")
    return x
edit('opening.py',change_opening)
edit('study.py',change_study)
edit('film.py',change_film)
