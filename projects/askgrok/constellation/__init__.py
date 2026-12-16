"""The independently directed Grok Bot conversation shot, 60 Hz, f675 through f1068."""
from .ink import BACK,START,STOP,ENTER,LEAVE

def render(c,f):
    from .shot import render as draw
    return draw(c,float(f))

def draw_question(c):
    return render(c,START)

def draw_answer(c):
    from .shot import answer
    return answer(c)

def draw_reply(c,text='',**kw):
    from .shot import editor
    return editor(c,text,**kw)
