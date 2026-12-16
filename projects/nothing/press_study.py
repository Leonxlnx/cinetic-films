from binding import *

class Lab(Desk):
    def __init__(self,width=960,study=True,samples=4):
        super().__init__(width,study,samples)
        self.binding=Binding(self.c,self.src,self.flat,self.r,self.b,self.archive)
        self.pieces.append(self.binding)
    def sample(self,t):
        if t<900.:return self.opening.sample(t)
        return self.binding.sample(t)
if __name__=='__main__':
    d=Lab(int(sys.argv[1]) if len(sys.argv)>1 else 960)
    d.paper([112,435,458,902,925,978,1018,1033,1072],name='paper')
    d.paper([1103,1138,1168,1205,1232,1280,1331,1377,1498],name='glass')
    d.release()
