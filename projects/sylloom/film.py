from link import build
from exchange import bridge
from stress import middle
from rewrite import after_hold
from take import perform
from readout import hush
from reprise import reprise
from finishline import release
def film(c,t):
    if t<805:build(c,t)
    elif t<1019:bridge(c,t)
    elif t<1374:middle(c,t)
    elif t<1716:after_hold(c,t)
    elif t<1941:perform(c,t)
    elif t<2199:hush(c,t)
    elif t<2429:reprise(c,t)
    else:release(c,t)
