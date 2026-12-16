from studio import *
def example(m,f):
    return [(f'{m} / {f} at {k}',pose(k,model=m,rot=(13.-28.*k,11.-28*k,-4.-11.*k),spin=.144,n=6,radius=443.,finish=f,wave=.19))for k in (.0,.52,1.)]
def proof(v):
    if v<3:return [rec for m in (4,5,6)for rec in example(m,v+3)]
    def test(m,f,k,n):
        return pose(k,model=m,rot=(-41.,-26.,8.),radius=966.,x=886.,y=730.,spin=.06,n=n,night=float(v==4),finish=f,wave=.14,gesture=(.53,.0,.68,.39))
    return [(f'{m} / {f}',test(m,f,.847,7 if v==4 else 6))for m in (4,5,6)for f in (3,4,5)]
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--look',type=int,nargs='+',default=[0,1,2,3])
    p.add_argument('--key',default='glass')
    args=p.parse_args()
    scene=Lens(args.width,1.25)
    for k in args.look:sheet(scene,proof(k),args.key+str(k))
