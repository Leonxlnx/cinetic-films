"""A single CPU typography rehearsal of the quote directly before release."""
from machine import *
from wetprint import *
def sheet(f=645.5):
    design,s,c=plate(1152,169,PAPER)
    c.translate(0.,84.5)
    c.scale(.60,.60)
    c.translate(0.,-540.)
    pose=composition(f)
    source_elements(c,f,pose)
    field=wet_params(f,pose)
    x,y=field['center']
    w=field['radius']
    h=field['control'][0]
    # The strokes are engineering annotations for the overlay bounds.
    rect(c,x-w,y-h,2*w,2*h,'#4ba5ad',3.,.75,1.3)
    path=P/'proofs'/'release-register.png'
    Image.fromarray(design).convert('RGB').save(path)
    print(f,'word',pose.dark_w,'clear window',round(2*w,2),round(2*h,2))
if __name__=="__main__":sheet()
