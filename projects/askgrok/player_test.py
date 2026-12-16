from live import *
from page import guard
import soundfile as sf
guard.budget(ROOT,10)
assert sf.info(AUDIO).frames==(STOP-START)*800
for k in (460,473,508,749,783,1084,1289):
    b=Page(rate=.375)
    draw(b.canvas,k)
    assert b.ready()[:,:,:3].max()>142 and b.ready()[:,:,3].min()==255
print('Seven key poses from first ask through second prompt passed at 720px.')
