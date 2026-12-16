"""One capped ticket for the revised shot checks, master and launch audit."""
from desk import *

def rehearsal():
    from film import Renderer,gate
    from PIL import Image
    from witness import board
    import numpy as np
    fset=[24,355,356,357,1207,1284,1408,1416,1432,2432,
          2498,2506,2519,2557,2573,2575,2577,2579,2586,2603]
    art=Renderer(540,'preview')
    shots=[]
    for f in fset:
        img=art.exposed(f)[:,:,:3]
        if f in (355,356,357):assert 7<float(img.mean())<60,(f,img.mean())
        shots.append((f,Image.fromarray(img).copy()))
    board(shots,P/'native-changes.jpg',cols=4,w=364)
    print('Checked 20 revised exposures including the inter/active boundary.',flush=True)
def run(force=False):
    import script,launch
    script.design()
    launch.metadata()
    guard.budget(D,10)
    from effects import designed,document
    document(designed())
    rehearsal()
    from build import run as produce
    produce('final',force)
    guard.budget(D,10)
    launch.launch()
if __name__=='__main__':run('--new-picture' in sys.argv)
