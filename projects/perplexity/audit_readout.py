"""Tiny unit checks for reporting. No film or audio data is opened."""
from machine import *
import numpy as np
from media import PIXEL_FILTER,TRACK_INFO
from cadence import Meter,summary
from monitor import LOCK,silhouette
from guide import EDITS
from film import STILLS
import json
a=np.zeros((8,16,3),dtype='u1')
b=a.copy()
b[2:6,6:10,:]=248
c=Meter()
c.add(0,a)
c.add(6,b)
c.add(12,b)
c.add(18,a)
print(json.dumps(summary(c.rows)))
assert c.rows[0][2]==12.5 and c.rows[1][2]==0
assert silhouette(b)['offset']==[0.,0.]
assert EDITS[-1]['readable']==LOCK==STILLS[-1][0]
assert 'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709' in PIXEL_FILTER
assert 'out_range=tv:out_color_matrix=bt709' in PIXEL_FILTER
print('correct broadcast tags after conversion, close frame',LOCK)
