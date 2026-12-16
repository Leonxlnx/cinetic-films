from press_study import *
from delivery import *

class Stage(Lab):
    def __init__(self,width=960,study=True,samples=4):
        super().__init__(width,study,samples)
        self.delivery=Delivery(self.c,self.src,self.flat,self.r)
        self.pieces.append(self.delivery)
    def sample(self,t):
        if t<1518.:return super().sample(t)
        return self.delivery.sample(t)
if __name__=='__main__':
    d=Stage(int(sys.argv[1]) if len(sys.argv)>1 else 960)
    d.paper([456,902,925,1519,1551,1609,1702,1753,1796],name='feed')
    d.paper([1814,1891,2007,2050,2113,2215,2231,2284,2353],name='tilt')
    d.release()
