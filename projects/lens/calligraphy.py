"""Original lettering. Each pen motion is a cubic path and a nib pressure profile."""
from light import *
from neon import route,uniform
from scipy.interpolate import PchipInterpolator
TOKYO=[
    # Capital T and the loose tittle running ahead of the pen
    ([(58,174), (9,127,83,56,253,69), (437,83,569,118,644,43)], [13,43,64,70,54,24,3]),
    ([(382,78), (291,152,207,365,156,422), (106,476,34,441,71,372)], [8,49,81,81,70,42,10,2]),
    # o
    ([(464,234), (410,179,303,272,298,376), (292,488,424,439,473,295),
      (515,174,382,209,424,270), (442,296,499,291,536,257)], [15,40,74,68,31,34,45,37,29,25,11]),
    # k, ascender and release
    ([(498,440),(555,277,630,74,715,48),(804,19,709,203,570,274)], [13,69,76,67,13,22,14]),
    ([(539,342),(593,275,710,154,737,228),(753,284,630,330,548,326)],
     [18,37,48,66,34,28,21]),
    ([(536,331),(652,297,577,539,748,370)], [15,53,79,61,23,9]),
    # y
    ([(848,217),(809,250,706,461,793,407),(881,349,913,259,967,210)],
     [16,63,73,60,28,21,15,12]),
    ([(966,210),(906,311,822,615,690,582),(630,566,689,501,810,443),
     (930,382,1006,309,1043,250)],[9,57,79,64,44,25,34,39,32,14,9]),
    # o and its exit
    ([(1193,224),(1127,166,1003,255,991,355),(977,469,1146,447,1194,282),
      (1227,172,1117,182,1145,242),(1166,289,1264,239,1304,190)],
     [9,40,77,60,32,24,47,45,37,34,26,12,5]),
]
def compose(paths,w,h,s=1.5,lean=0.):
    canvas=np.zeros((round(h*s),round(w*s),3),dtype='uint8')
    distances=[np.sum(np.linalg.norm(np.diff(route(*p),axis=0),axis=1)) for p,r in paths]
    total=sum(distances);offset=0.
    for (p,r),length in zip(paths,distances):
        n=round(length*1.52)
        nodes=uniform(route(*p),n)
        nodes[:,1]-=nodes[:,0]*lean
        nodes*=s
        u=np.linspace(0.,1.,n,dtype='f4')
        vec=PchipInterpolator(np.linspace(0.,1.,len(r)),r)(u)
        for j,(pt,weight) in enumerate(zip(nodes,vec)):
            x,y=pt
            rad=weight*s*.5
            progress=(offset+j*length/n)/total
            color=(255,round(244*progress+6),round(149+45*math.sin(1.7*progress)))
            # The nib is flatter across the grain. Pressure, turn and taper vary.
            cv.ellipse(canvas,(round(x*4),round(y*4)),(round(rad*4.5),max(2,round(rad*2.7))),-36.,0.,360.,color,-1,cv.LINE_AA,2)
        offset+=length
    mask=canvas[:,:,0].copy()
    dist=cv.distanceTransform((mask>127).astype(np.uint8),cv.DIST_L2,5)
    canvas[:,:,2]=np.minimum(255.,dist*7.7/s)
    return canvas
def tokyo():return compose(TOKYO,1360,649,1.58,.013)
def sample(sheet,name):
    x=sheet[:,:,0:1].astype('f4')/255.
    im=x*v(255.,233.,200.)+(1.-x)*v(16.,28.,40.)
    im=Image.fromarray(np.uint8(im))
    im.thumbnail((840,480))
    im.save(D/'prev'/f'written-{name}.png')
if __name__=='__main__':sample(tokyo(),'tokyo')

