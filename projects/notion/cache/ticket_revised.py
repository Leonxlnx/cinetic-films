"""Track actual, bent brass eyelet contact and the trailing thread at the right gate."""
from optical import *
from signoff_revision import *
class Thread(Probe):
    def mesh(self,points,plate=None,color=W,o=1.,uv=None,**kw):
        if not plate or plate.name!='closing-ticket' or points.shape[1]!=23:return
        x=(710.-234.)/536.*22
        y=123./243.*4
        i=int(x);j=int(y)
        tx=x-i;ty=y-j
        assert tx+ty<1
        g=(1.-tx-ty)*points[j,i]+tx*points[j,i+1]+ty*points[j+1,i]
        self.hole=xf3(g,self.M)
    def line(self,a,width,col=INK,**kw):
        if abs(width-7.15)>.001:return
        self.curve=self.project(xf3(np.array(a),self.M))
        self.marker=self.curve[-1]
    def inspect(self):
        hole=self.project(self.hole[None,:])[0]
        if self.curve[:,0].min()<1919.<self.curve[:,0].max():
            j=np.flatnonzero(self.curve[:,0]<1919.)[0]
            a,b=self.curve[j-1:j+1]
            y=a[1]+(b[1]-a[1])*(1919.-a[0])/(b[0]-a[0])
        else:y=-1
        return float(np.linalg.norm(self.marker-hole)),float(y)
def review():
    s=Thread();rows=[]
    for i in range(number(73.08),number(75.64)):
        guard.budget(D)
        b=beat(i/60.)
        s.start();signoff(s,b)
        err,y=s.inspect()
        rows.append((i,round(b,3),round(err,2),round(y,1)))
    print('Maximum eyelet error in pixels',max(rows,key=lambda x:x[2]))
    values=[(p,q,round(q[3]-p[3],1)) for p,q in zip(rows,rows[1:]) if min(p[3],q[3])>=0]
    print('Maximum speed at right edge',max(values,key=lambda x:abs(x[2])))
    for item in rows:
        if 74.4<item[1]<74.73:print(item)
if __name__=='__main__':review()

