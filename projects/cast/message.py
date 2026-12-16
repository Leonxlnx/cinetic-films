"""The active insertion, trigger and resulting two lines.
The simulated composition uses centered display text. A keyword consists of three
literal lowercase letters with immediate expansion enabled in the demonstration.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from desk import *
from positions import KEYS

MAIN_G=Style(445,24,-.018)
MAIL_BODY=Style(448,24,-.013)
INSERT=0x1374F3
REDINK=LETTER_RED


def when(second=False):
    return KEYS[1+int(second)][2]


def nkeys(t,second=False):
    return sum(t>=j for j in KEYS[1+int(second)])


@lru_cache(4)
def key_run(n=3):
    text="g"*n
    size=251
    l=width(text,size,MAIN_G)
    return origin(text,size,960-l*.5,697,MAIN_G)


@lru_cache(2)
def out_text(second=False):
    dt,place=values(second)
    text=("Join us at "+place,"this "+dt+".")
    return tuple(words(s,154,960,583+201*i,MAIL_BODY,1602,.5,True) for i,s in enumerate(text))


@lru_cache(2)
def parts(second=False):
    dt,site=values(second)
    a,b=out_text(second)
    return a.part("Join us at"),a.part(site),b.part("this"),b.part(dt),b.span(len(b.text)-1)


def arc_insert(c,t,second=False,size=251,alpha=1):
    q=key_run(nkeys(t,second))
    if q.text:q.draw(c,INK,alpha)
    caret(c,q.end+1,611,size,6.11,alpha,INSERT)


def marker(c,q,alpha=1):
    if alpha>.001:caret(c,q.end+1.25,q.baseline-.352*q.size,q.size,4.4,alpha,INSERT)


def destination(c,t,second=False,marker_gain=1):
    a,b=out_text(second)
    a.draw(c,INK)
    b.draw(c,INK)
    # The insertion point follows the actual second line.
    f=t-when(second)
    off=smooth(f,51,54)-smooth(f,80,83)
    marker(c,b,(1-off)*marker_gain)
