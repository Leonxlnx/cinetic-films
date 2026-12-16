from layout import *
class Study(Editing):
    def stage(self,t):
        self.clear()
        q=self.ui
        f=self.fields
        self.crystal(f)
        opening=self.gap
        if not opening:
            px,py=f['pos'][:2]
            press=float(f['act'][0])
            k=f['pos'][2]
            t=.507-.231*press
            x=px+(t-.23*press)*k
            y=py+(.367-.116*press)*k
            q.pointer(x,y,104.,hand=False,press=.0)
        else:
            q.line('Point to it in Codex.',h=77.,track=-.023,ink=NIGHT)
        self.flush()
def rows(gap,models=(7,8,9),n=6):
    items=[]
    for m in models:
        if gap:
            for gate,angle,scale in ((.8,11.,1094.),(.966,-28.,795.),(1.18,26.,930.)):
                f=pose(1.,scale,rot=(13.,-7.,angle),n=n,model=m,finish=4,gesture=(.0,gate,.0,.0),wave=.4)
                items.append((f'{m}   {gate}',f))
        else:
            for k in (.0,.54,1.):
                f=pose(k,411.,rot=(-16.*k,-12*k,7.-19*k),n=n,model=m,finish=4,gesture=(.42*k,.0,-.05,.25),wave=.2)
                items.append((f'{m}   {k}',f))
    return items
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--key',default='gate')
    p.add_argument('--models',type=int,nargs='+',default=[7,8,9])
    args=p.parse_args()
    scene=Study(args.width,1.425)
    for k in [0,1]:
        scene.gap=k
        sheet(scene,rows(k,args.models),args.key+str(k))
