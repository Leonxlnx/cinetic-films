"""Directional occlusion lookups in the local coordinates of all four parts."""
from core import *

class Contact:
    def __init__(self,ctx,program,source=None):
        self.p=p=program
        self.maps=[]
        self.live=False
        if source is None:
            source=HERE/'presence.npz'
            if not source.exists():source=HERE/'presence-b.npz'
        if not source.exists():return
        with np.load(source) as volume,np.load(ASSETS/'airpods.npz') as data:
            if str(data['sha'])!=str(volume['sha']):raise ValueError('Occlusion probes use a different model')
            self.center=volume['center'].copy()
            self.extent=volume['extent'].copy()
            p['occCenter'].write(self.center.tobytes())
            p['occExtent'].write(self.extent.tobytes())
            for i in range(4):
                q=volume['part'+str(i)]
                dims=tuple(map(int,q.shape[2::-1]))
                tx=ctx.texture3d(dims,4,q.tobytes(),alignment=1)
                tx.repeat_x=tx.repeat_y=tx.repeat_z=False
                tx.filter=(gl.LINEAR,gl.LINEAR)
                self.maps.append(tx)
            p['presence'].value=(8,9,10,11)
        self.live=True
    def use(self,view,poses,gain):
        p=self.p
        if not self.live or gain<=0. or len(poses)<2:
            p['contactGain'].value=.0
            return
        stack=np.repeat(np.eye(4,dtype='f4')[None],4,axis=0)
        live=np.zeros(4,dtype='i4')
        for i,m in poses.items():
            stack[i]=np.linalg.inv(view@m).T
            live[i]=1
        p['toLocal'].write(stack.tobytes())
        p['activeObject'].value=tuple(live)
        p['contactGain'].value=gain
        for i,tx in enumerate(self.maps):tx.use(8+i)
