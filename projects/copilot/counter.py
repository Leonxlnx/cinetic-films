"""One local comparison camera. Keep production choices separate until screening."""
from film import *
from unittest.mock import patch
from press import Press
import press,sculpt,saddle,linger
from register_test import variant
from register import PRESS
from signet import HERO
import register,signet
from guard import report

class Counter(Film):
    def __init__(self,width=768,scale=1.5,number=5,swivel=2,finish=4):
        super().__init__(width,scale,0)
        self.number,self.swivel,self.finish=number,swivel,finish
        st=self.stage
        st.normal=st.press
        st.numeral=sculpt.Numeral(self.lens)
        with patch.object(press,'source',variant):st.test=Press(self.lens)
        with patch.object(press,'source',saddle.write_test):st.rise=Press(self.lens)
        with patch.object(press,'source',linger.source_at):st.seam=Press(self.lens)
    def expose(self,t,tm):
        st=self.stage
        q=t*60.
        k=round(tm*60.)
        st.press=st.normal
        if k<traverse.LAND:return super().expose(t,tm)
        if k<PRESS+236:return sculpt.release(st,q,self.number)
        if k<HERO:
            if not self.swivel:return register.press_motion(st,q)
            st.press=st.rise
            strength,ripple=saddle.MODES[self.swivel]
            f=q-PRESS
            send(st.press.p,ctrl=(f,strength*ramp(f,236.,263.),ripple*ramp(f,236.,263.)))
            with patch.object(register,'view',saddle.framing(f)):register.press_motion(st,q)
        else:
            if k<2186 or not self.finish:return signet.signature(st,q,0)
            st.press=st.seam
            linger.show(st,q,self.finish)
    def frame(self,k,samples=4):
        count=time_samples(k,samples)
        if 1591<=k<1607 and samples>1:count=round(samples*3.35)
        if 1834<=k<1936 and samples>1:count=samples+1
        if 2355<=k<2405 and samples>1:count=max(2,samples//2)
        return self.lens.output(self.expose,k/60.,count,span=shutter(k))

def lineup(keys,width=512,tag='check-b',opts=None):
    lens=Counter(width,1.5,**(opts or {}))
    h=width*9//16
    board=Image.new('RGB',(3*(width+4),((len(keys)+2)//3)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for i,k in enumerate(keys):
        budget(ROOT)
        data=lens.frame(k,1)
        x,y=i%3*(width+4),i//3*(h+18)
        board.paste(Image.fromarray(data),(x,y));pen.text((x+1,y+h+1),str(k),(170,188,216))
    board.save(ROOT/'research'/(tag+'.png'))
if __name__=='__main__':lineup([925,1401,1592,1598,1603,1608,1898,2344,2388,2454,2504,2560],384)
