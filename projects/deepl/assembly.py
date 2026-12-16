"""Which you? 0-based picture clock. Every exposure is at a real fractional frame."""
import front, tongue, preferences, register_page, agreement, alternatives, gift, callback, decision
from paper import *

DURATION=2700
FPS=60
HARD_CUTS=(0,427,1200,1467,2559)
HOLD=decision.LAND
SECTIONS=(
 (0,front.frame),
 (299,tongue.frame),
 (521,preferences.frame),
 (793,register_page.frame),
 (986,preferences.frame),
 (1185,agreement.frame),
 (1425,alternatives.frame),
 (1701,gift.frame),
 (1964,callback.frame),
 (2293,decision.frame))
def shot(t):
 for first,subject in reversed(SECTIONS):
  if t>=first:return subject
 return SECTIONS[0][1]
def frame(c,t):
 t=max(0.,min(float(t),DURATION-1.))
 shot(t)(c,t)

