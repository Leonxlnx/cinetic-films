"""Neutral tones for separating the two triangles once paired."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import ledger,squares,mint,crossing,measure,film
from paper import *
import types
original=ledger.slat
plate=[
  (None,.027,.782),
  (None,.056,.893),
  ([(0x1B1B1B,0x444445),(0x19191A,0x030304),(0x080809,0x202021),(0x414142,0x212122)],.031,.798),
  ([(0x181818,0x424243),(0x1F1F20,0x080809),(0x080809,0x1F1F20),(0x404041,0x202021)],.048,.914),
  ([(0x242425,0x5D5D5E),(0x19191A,0x030304),(0x080809,0x202021),(0x5B5B5C,0x272728)],.055,.951),
  ([(0x0B0B0C,0x161617),(0x232324,0x030304),(0x1B1B1C,0x383839),(0x3B3B3C,0x1F1F20)],.045,.944),
]
@lru_cache(None)
def edit(i):
    if i==0:return original
    colors,weight,opacity=plate[i]
    code=(PROJECT/'ledger.py').read_text(encoding='utf-8')
    code=code[code.index('def slat('):code.index('def register(')]
    if colors is not None:
        a=code.index('    dark=')
        b=code.index('    light=')
        code=code[:a]+f'    dark={colors!r}\n'+code[b:]
    code=code.replace('.027*u,key,.782',f'{weight}*u,key,{opacity}')
    code=code.replace('.051*u,fill',f'{weight+.022}*u,fill')
    scope=types.ModuleType(f'palette{i}')
    exec('from ledger import *\n'+code,scope.__dict__)
    return scope.slat
def render(c,event):
    i,t=event
    ledger.slat=mint.slat=edit(i)
    try:film.draw(c,t)
    finally:ledger.slat=mint.slat=original
