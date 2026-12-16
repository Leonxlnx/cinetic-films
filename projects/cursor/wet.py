"""A 2.5 D relief print left by a word hitting liquid pigment.

Pressure shapes are drawn by hand in the rest coordinates of the sheet.
Two liquid loads share a free surface. A third, smaller load of ochre is
dragged through the orange. Distorted tangent fields pull the pigment
parallel to the flight, with a shallower disturbance at the free edge.
Surface lighting is evaluated once in material coordinates.
"""
from common import *
from pigment import cv,np,mix,unit,sm,table,rgb,save_rgba
import math
import random as ran
from ink import sk,pathdata,color,pig,paint,polygon
from spatter import COLOR

INK0="""
M 294 517
C 379 534 447 527 499 475
C 544 429 652 488 644 397
C 639 335 590 316 600 305
C 615 296 638 340 689 351
C 734 364 771 412 847 369
C 913 338 974 390 1051 368
C 1100 355 1124 328 1181 341
C 1248 356 1358 209 1395 234
C 1424 255 1325 383 1401 408
C 1458 429 1513 375 1526 390
C 1539 407 1470 442 1451 477
C 1429 518 1466 532 1513 535
C 1554 538 1574 514 1584 529
C 1594 546 1465 586 1453 610
C 1438 640 1491 661 1509 688
C 1534 725 1453 704 1424 717
C 1358 749 1287 710 1234 786
C 1211 816 1171 762 1131 770
C 1097 776 1081 741 1045 729
C 990 714 913 731 864 720
C 802 707 765 743 736 741
C 718 740 756 681 702 690
C 632 702 613 736 542 725
C 483 716 447 765 417 748
C 395 735 472 660 459 625
C 448 594 374 589 319 569
C 260 547 262 512 294 517 Z
"""
INK1="""
M231 346
C295 396 360 387 431 408
C472 420 535 422 523 363
C505 284 398 238 435 226
C474 214 490 245 540 265
C599 289 644 301 681 344
C700 367 771 348 783 293
C796 238 754 201 771 193
C783 188 827 297 848 320
C895 372 954 324 1001 306
C1037 293 1068 278 1083 249
C1110 192 1134 199 1131 232
C1124 296 1187 290 1240 268
C1321 235 1363 161 1441 159
C1495 157 1507 110 1538 114
C1570 120 1520 170 1522 207
C1524 266 1421 310 1445 360
C1479 431 1556 276 1666 298
C1683 301 1689 316 1679 324
C1653 342 1631 323 1583 361
C1536 398 1536 450 1476 463
C1443 470 1355 526 1407 555
C1436 572 1590 603 1551 622
C1528 632 1461 621 1466 656
C1473 705 1489 764 1588 783
C1641 793 1617 810 1601 813
C1520 826 1475 774 1394 795
C1338 810 1311 757 1275 734
C1193 679 1174 718 1132 731
C1081 753 1005 708 936 709
C861 710 801 837 753 800
C708 765 645 829 575 842
C500 859 422 850 377 902
C343 938 313 917 345 877
C395 819 499 803 458 734
C414 653 189 776 236 720
C248 707 320 677 356 644
C407 598 439 590 447 548
C461 473 343 451 230 373
C209 355 212 330 231 346 Z
"""
INK2="""
M278 368
C337 375 381 429 453 412
C551 387 476 277 511 294
C562 316 579 420 690 404
C822 380 848 318 951 345
C1091 382 1277 179 1437 172
C1346 243 1337 292 1309 322
C1182 452 1212 696 1382 730
C1424 740 1456 706 1527 751
C1439 726 1427 820 1326 783
C1240 752 1210 698 1124 717
C1033 737 870 676 792 736
C697 810 640 807 575 797
C469 781 441 881 402 870
C442 810 431 751 476 718
C514 695 584 677 603 586
C633 464 469 470 404 446
C373 434 311 405 278 368 Z
"""
# (start x, start y, launch angle, length, turn, radius, bulb)
PIN0=[
(372,553,184,275,37,33,12),(446,567,164,258,16,19,7),
(515,461,225,199,-45,15,12),(525,456,210,269,41,20,10),
(669,397,243,210,-28,13,6),(816,397,273,158,-24,8,2),
(1121,364,303,207,75,18,14),(1250,346,322,386,21,18,9),
(1390,455,335,387,61,24,12),(1445,495,347,297,-27,33,10),
(1415,599,367,270,54,23,10),(1414,660,10,358,37,44,12),
(1311,691,36,258,33,21,5),(1230,726,66,156,-29,13,5),
(764,681,111,186,45,19,4),(680,693,158,366,34,16,6),
(574,695,169,357,16,28,8),(475,644,154,239,-17,13,10)]
PIN1=[
(354,435,209,271,24,16,5),(396,425,191,259,22,17,5),
(541,283,217,192,42,18,12),(623,350,236,215,-29,19,6),
(662,335,219,278,67,13,4),(799,351,258,236,-49,17,6),
(1101,315,285,191,35,13,7),(1241,305,303,270,29,30,7),
(1349,237,325,286,23,21,10),(1449,227,339,272,-16,26,7),
(1481,388,332,357,44,27,6),(1589,336,356,227,41,16,5),
(1412,678,15,370,38,21,9),(1467,779,26,217,-34,23,8),
(1373,720,39,192,14,28,13),(1214,691,46,242,-58,15,4),
(1131,662,81,170,26,17,4),(777,747,124,217,-29,11,6),
(699,769,130,151,28,23,9),(465,813,161,256,28,19,8),
(473,729,173,376,-51,20,8),(366,694,156,288,23,27,12),
(443,628,178,236,28,13,6)]
def rest_path(entry,rx=1.,length=1.,da=0.):
    x,y,a,L,w,r,b=entry
    ca=math.cos(math.radians(a+da))
    sa=math.sin(math.radians(a+da))
    L*=length
    b*=rx
    def p(t,h=0.):
        s=t*L
        v=rx*h+t*(1.-t)*w
        return x+s*ca-v*sa,y+s*sa+v*ca
    q=sk.Path()
    q.moveTo(*p(0,-r*1.6))
    q.cubicTo(*p(.19,-r),*p(.43,-r*.19),*p(.76,-r*.18))
    q.cubicTo(*p(.89,-r*.12),*p(.95,-b),*p(1.,-.66*b))
    q.cubicTo(*p(1.+b/L,0),*p(1.,.92*b),*p(.91,r*.21))
    q.cubicTo(*p(.7,r*.1),*p(.23,r*.53),*p(0,r*1.55))
    return q.close(),p(1.)
def sheet(i):
    surface=sk.Surface(1920,1080)
    c=surface.getCanvas()
    c.clear(color(0))
    c.drawPath(pathdata([INK0,INK1,INK2][i]),pig(0xffffff))
    rng=ran.Random(7721+i)
    for k,item in enumerate([PIN0,PIN1,[]][i]):
        path,tip=rest_path(item)
        c.drawPath(path,pig(0xffffff))
        if k%4==0:
            sub,pos=rest_path(item,.23,rng.uniform(.59,1.08),rng.choice([-8.,11.]))
            c.drawPath(sub,pig(0xffffff))
        # Tearing holes, with a tiny meniscus along their edge.
        if k%3==0:
            x,y,a,L,w,r,b=item
            x+=.198*L*math.cos(math.radians(a))
            y+=.198*L*math.sin(math.radians(a))
            c.save()
            c.translate(x,y)
            c.rotate(a)
            c.scale(r*.55,r*.18)
            c.drawCircle(0.,-.13,1.,pig(0))
            c.restore()
    a=surface.makeImageSnapshot().toarray()[:,:,0]
    return np.ascontiguousarray(a)

# Quantities use native pixels. Scratch buffers stay under 0.8 GB.
Y,X=np.indices((1080,1920),dtype=np.float32)
RNG=np.random.default_rng(12873)
def noise(sx,sy=None):
    if sy is None:sy=sx
    raw=RNG.standard_normal((max(2,round(1080/sy)),max(2,round(1920/sx))),dtype=np.float32)
    return cv.resize(raw,(1920,1080),interpolation=cv.INTER_CUBIC)
def blur(a,r):return cv.GaussianBlur(a,(0,0),r)
def remap(a,x,y):return cv.remap(a,x,y,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT)
def dist(a):
    mask=(a>.49).astype(np.uint8)
    d=cv.distanceTransform(mask,cv.DIST_L2,5)-cv.distanceTransform(1-mask,cv.DIST_L2,5)
    return (d-.5*(mask*2.-1.)+a-.5).astype(np.float32)
def edge(a,r):return np.exp(-np.abs(a)/r)
def direction(x,y,sx,sy):
    # The contact is a line of four feet. It has finite width. Sample
    # a continuous extensional flow with no polar singularity on that line.
    v=np.sqrt(x*x+y*y+2000.)
    field=noise(sx,sy)
    q=np.arctan2(y,np.sqrt(200.*200.+x*x))
    return remap(field,142.*np.log(v)+.57*y+.31*x,527.+229.*q+v*.046+
                 .147*x+24.*np.sin(x*.012+y*.005))
def saturated(x,k):return np.tanh(x*k)
def main(arg='soft'):
    gated()
    global RNG
    RNG=np.random.default_rng(12873)
    print(now(),flush=True)
    mask=[sheet(i).astype(np.float32)/255. for i in range(3)]
    def warped():
        return 15.*noise(126)+8.*noise(54)+3.36*noise(22.)+1.6*noise(11.)+.57*noise(6.)+.23*noise(2.4)
    U=X+warped()
    V=Y+warped()
    if arg=='turbulent':
        U+=4.3*noise(64)
        V+=6.2*noise(48)
    loads=[]
    for i,m in enumerate(mask):
        # A soft union melts the roots and leaves the finest capillaries.
        smask=.36*m+.36*blur(m,7.1)+.28*blur(m,19.)
        load=sm(remap(smask,U,V),.372,.61)
        loads.append(load)
    print(pulse(),'masks',flush=True)
    b,r,g=loads
    extent=np.maximum(b,np.maximum(r,g))
    # Keep authored holes and the fine meniscus.
    delta=dist(extent)
    alpha=sm(delta,-.72,.72)
    # A bias toward one pigment drives the remaining streaks on its upper surface.
    blue=dist(b)
    ochre=dist(g)
    lap=sm(blue,-20,32)
    # Smoothly curve the color field close to the rim and underneath.
    nl=noise(134)
    qx=U-961.+37.*nl
    qy=(V-586.)*1.7+24.*noise(116)
    veins=direction(qx,qy,112.,22.)
    ribs=direction(qx,qy,214.,6.2)
    hair=direction(qx,qy,48.,2.55)
    fine=direction(qx,qy,55.,1.26)
    q=(.32*noise(129)+.34*veins+.18*ribs+.1*hair+.061*fine)
    core=sm(blue+q*23.+noise(53)*8.,-6.,15.)
    # Isolated indigo always keeps its color.
    core=np.maximum(core,b*(1.-r)*(1.-g))
    accent=sm(ochre+q*9.+noise(40)*5.,-7.5,8.)*(1.-core)
    key=.55+.15*nl+.11*veins+.075*ribs+.04*hair+.022*fine
    keys=.49+.097*noise(161)+.084*veins+.094*ribs+.041*hair+.026*fine
    at_rim=edge(np.maximum(delta,0.),4.7)
    line=sm((veins+ribsum(ribs,hair)+.15*noise(16)),.7,1.5)
    blue_color=table((0x070b16,0x0b1933,0x0f2445,0x162f5a,0x213f79,0x3458a2,0x496fb4,0x82a1d3),keys+.04*line)
    red_color=table((0x69140a,0x962112,0xa52400,0xd53500,0xec4900,0xfa5c00,0xff7907,0xff972e,0xffbb39),key)
    yellow=table((0xa33f0a,0xc35f0c,0xdc7615,0xf89a23,0xffba57,0xffdd85,0xf4deab),key)
    if arg=='glaze':accent*=.67
    albedo=mix(mix(red_color,yellow,accent[...,None]),blue_color,core[...,None])
    del red_color,yellow,blue_color
    print(pulse(),'color',flush=True)
    # A raised outer lip and gradients set by pooling depth.
    thickness=1.-edge(np.maximum(delta,0.),6.1)
    peak=blur(extent,24.)
    z=1.06*thickness+2.9*peak+1.12*blur(extent,8.4)
    z+=1.13*edge(delta-2.,3.8)*alpha
    z+=(.325*nl+.21*veins+.148*ribs+.076*hair+.033*fine)*thickness
    z+=.31*blur(core,.91)+.22*blur(accent,1.15)
    z+=.031*noise(4.2)+.052*noise(12.4)
    z*=.84+.16*thickness
    if arg=='glaze':
        z+=.36*edge(delta-1.6,1.95)+.24*edge(delta-7.9,4.35)*(.5+veins*.3)
        z+=.37*edge(blue-7.6,9.)*alpha+.16*edge(ochre-7.8,5.1)*alpha
        z+=.17*blur(sm(ribs+.63*veins,.44,1.17),1.96)*thickness
    softened=blur(z,.89 if arg=='glaze' else 1.08)
    nx=-cv.Sobel(softened,cv.CV_32F,1,0,scale=.243)
    ny=-cv.Sobel(softened,cv.CV_32F,0,1,scale=.243)
    nz=1./np.sqrt(1.+nx*nx+ny*ny)
    nx*=nz
    ny*=nz
    light=.93+.082*nz-.3*ny-.15*nx
    lit=albedo*light[...,None]
    lit*=1.-.195*at_rim[...,None]
    # Long window on one side and a smaller cool reflector.
    # Work in half-vector space for the reflection lobe.
    spot=np.exp(-((nx+.17)**2*84.+(ny+.39)**2*237.)-1.6*(1.-nz))
    rim=np.exp(-((nx-.264)**2*345.+(ny-.24)**2*118.)-1.2*(1.-nz))
    reflect=np.exp(-((nx+.05)**2*45.+(ny+.23)**2*103.))*.14
    shine=unit(.64*spot+.39*rim+reflect+.045*(1.-nz))
    if arg=='glaze':
        # Parallel light banks resolve the soft triangular rim.
        hot=np.exp(-((nx+.27)**2*36.+(ny+.44)**2*137.))*1.36
        streak=np.exp(-((nx-.125)**2*191.+(ny-.133)**2*81.))*.29
        line=np.exp(-((nx-.23)**2*57.+(ny-.31)**2*191.))*.93
        shine=unit(.5*shine+hot+streak+line)
    lit+=shine[...,None]*(rgb(0xffefd7)-.87*lit)
    lit+=noise(.95)[...,None]*1.18
    final=np.dstack((lit,alpha*255.))
    save_rgba('wet-'+arg,np.clip(np.round(final),0,255).astype(np.uint8))
    print(pulse(),'painted',flush=True)
def ribsum(a,b):return a*.48+b*.2
if __name__=="__main__":
    main(*sys.argv[1:])
    if len(sys.argv)==1:
        from wetland import wet,Board
        b=Board(1460)
        wet(b.c,2056)
        b.save('proofs/impact-fluid.jpg')
        print(pulse(),flush=True)
