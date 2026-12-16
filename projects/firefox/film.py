"""The complete 45 second edit. Frame numbers are zero based."""
import opening,lift,lookup,pair,lower,buttons,entry
BLOCKS=((298,opening),(828,lift),(1429,lookup),(1883,pair),(2114,lower),(2367,buttons),(2700,entry))
def act(c,t):
    for frame,scene in BLOCKS:
        if t<frame-.5:return scene.act(c,t)
    return entry.act(c,t)

