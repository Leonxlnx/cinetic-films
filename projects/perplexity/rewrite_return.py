"""Carry the end of one phrase through the start of the next without overlap."""
from machine import *
src=P/'return_to_subject.py'
base=P/'ref/return-early.txt'
if not base.exists():base.write_text(src.read_text(encoding="utf-8-sig"),encoding='utf-8')
text=base.read_text(encoding='utf-8')
geom='''def origin(f):
    p=curve(f,1862.,1923.,(.39,.02,.22,1.))
    x0=mix(960.-.5*study.FW,ANSWER_X,p)
    y=mix(study.P_Y,ANSWER_Y,p)
    sz=mix(study.PSIZE,AFTER_S,p)
    ls=mix(study.PLS,AFTER_LS,p)
    return x0,y,sz,ls

'''
text=text.replace(geom.split('def origin(f):\n')[1].split('    return x0')[0],'    x0,y,sz,ls=origin(f)\n')
text=text.replace('def signal(f):',geom+'def signal(f):')
text=text.replace('    y0=ANSWER_Y+38.*(1.-before)','''    # Keep one measured space after the clause during its run home.
    if f<1923.:
        start,_,sz,ls=origin(f)
        end=start+width(TERM,sz,AFTER_WT,ls)
        x0+=end-ANSWER_X-width(TERM,AFTER_S,AFTER_WT,AFTER_LS)
    y0=ANSWER_Y+38.*(1.-before)''')
text=text.replace('    reminder(c,note,INK)\n    if f<2077.:','    if f<2077.:')
text=text.replace('    mask=aperture(f)','    reminder(c,note,INK)\n    mask=aperture(f)')
text=text.replace('    phase=','    phase=')
text=text.replace('    if f<2062.:\n        rect(c,CARD.x,CARD.y,CARD.w,CARD.h,HAIR,CARD.r,1.,.8*comp.CARD_Z)','''    if f<2063.:
        rect(c,CARD.x,CARD.y,CARD.w,CARD.h,HAIR,CARD.r,smooth(f,2063.,2052.),.8*comp.CARD_Z)''')
src.write_text(text,encoding='utf-8')
board=P/'boards.py'
b=board.read_text(encoding='utf-8-sig')
if 'def end_b(' not in b:
    b=b.replace('if __name__=="__main__":','''def end_b(ed):
    page(ed,'end-b',series('finale',[2432,2454,2483,2508,2528,2542]),width=624,native=[1,4])
def return_b(ed):
    page(ed,'return-b',series('return_to_subject',[1909,1953,2066,2070]),width=624)
if __name__=="__main__":''')
board.write_text(b,encoding='utf-8')
