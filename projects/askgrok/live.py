"""Private key-pose sampler for the current opening."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from handoff import second_turn as opening
from page import Page,sk,rectangle,np
START=0
STOP=1290
AUDIO=ROOT/'audition'/'live-turn.wav'

def draw(canvas,f):
    if isinstance(canvas,Page):return opening(canvas,float(f))
    rate=max(.125,min(2.,float(canvas.getTotalMatrix().getScaleX())))
    pg=Page(rate=rate)
    opening(pg,float(f))
    canvas.drawImageRect(pg.surface.makeImageSnapshot(),rectangle(0.,0.,1920.,1080.),
                          sk.SamplingOptions(sk.FilterMode.kLinear),sk.Paint())
