"""Candidate viewpoints for the instant before the first printing contact."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import press
from press import *
def views():
    return [
    (-.40,-.682,-.374,-.636,-.418,20.,41.),
    (-.584,-.892,-.477,-.651,-.357,-15.,48.),
    (-.19,-.71,-.531,-.60,-.437,8.,34.),
    (-.23,-.522,-.422,-.60,-.47,-9.,46.),
    (-.80,-.71,-.395,-.73,-.37,1.,52.),
    (-.35,-.84,-.518,-.64,-.39,22.,49.),
    (-.60,-.48,-.658,-.64,-.357,-22.,44.),
    (-.57,-1.47,-.718,-.67,-.039,-8.,42.),
    (-.11,-.62,-.52,-.65,-.28,23.,53.),
    (-.758,-1.33,-.74,-.70,-.06,5.,34.),
    (-.432,-.355,-.497,-.628,-.37,16.,42.),
    (-.968,-.685,-.410,-.61,-.412,0.,64.),
    ]
def view(i):
    x,y,z,a,b,roll,lens=views()[i]
    e=V(x,y,z);aim=V(a,b,-.133)
    return dict(**camera(e,aim,lens,roll),focus=float(np.linalg.norm(aim-e))-.021,lens_blur=.72)
ctx=gl.create_standalone_context(require=430)
bed=Typebed(ctx,0)
act=press.print_action
def stub(t):
    s,h=act(.1);s[0]=(-.005,.0);h[0]=.067
    return s,h
press.print_action=stub
press.print_view=view
folder=S/'first-lens'
folder.mkdir(exist_ok=True)
bed.test(432,range(len(views())),folder)
