"""An outline trace of the public desktop wordmark, measured in header-image pixels."""
from design import *
def logotype():
    path=sk.Path()
    path.setFillType(sk.PathFillType.kEvenOdd)
    # s
    path.moveTo(104,15.6).lineTo(104,19.84).cubicTo(101.6,18.3,98.8,17.55,96.,17.55)
    path.cubicTo(92.1,17.55,90.,18.9,90.,21.65).cubicTo(90.,24.4,91.4,25.15,95.3,26.06)
    path.lineTo(97.4,26.56).cubicTo(102.82,27.77,105.27,29.89,105.27,34.9)
    path.cubicTo(105.27,40.5,101.38,43.72,94.6,43.72).cubicTo(91.4,43.72,88.7,43.,85.74,41.59)
    path.lineTo(85.74,37.22).cubicTo(88.57,38.93,91.56,40.01,94.64,40.01)
    path.cubicTo(98.8,40.01,101.,38.43,101.,35.56).cubicTo(101.,32.85,99.8,31.89,95.26,30.77)
    path.lineTo(93.7,30.38).cubicTo(88.35,29.18,86.,27.04,86.,22.36).cubicTo(86.,16.8,89.77,13.87,96.,13.87)
    path.cubicTo(98.71,13.87,101.46,14.4,104.,15.6).close()
    # t
    path.moveTo(111.75,6.51).lineTo(116.,6.51).lineTo(116.,14.75).lineTo(124.75,14.75)
    path.lineTo(124.75,18.25).lineTo(116.,18.25).lineTo(116.,33.75)
    path.cubicTo(116.,38.,116.68,39.12,120.69,39.12).lineTo(124.75,39.12).lineTo(124.75,43.)
    path.lineTo(120.69,43.).cubicTo(113.97,43.,111.75,40.57,111.75,33.75)
    path.lineTo(111.75,18.25).lineTo(108.75,18.25).lineTo(108.75,14.75).lineTo(111.75,14.75).close()
    # e
    path.moveTo(152.25,30.).lineTo(133.,30.).cubicTo(133.48,36.69,136.75,39.95,142.58,39.95)
    path.cubicTo(145.46,39.95,148.34,39.21,151.25,37.21).lineTo(151.25,41.63)
    path.cubicTo(148.27,43.03,145.21,43.76,142.24,43.76).cubicTo(133.64,43.76,128.52,38.1,128.52,28.96)
    path.cubicTo(128.52,19.33,133.44,13.89,141.,13.89).cubicTo(148.31,13.89,152.25,19.22,152.25,27.55).close()
    path.moveTo(133.2,26.04).lineTo(148.,26.04).cubicTo(147.93,20.6,145.27,17.67,140.94,17.67)
    path.cubicTo(136.54,17.67,133.77,20.67,133.2,26.04).close()
    # ll
    for x in (159.25,172.25):path.addRect(g.rect(x,3.5,4.,39.5))
    # a
    path.moveTo(205.25,43.).lineTo(201.,43.).lineTo(201.,38.94)
    path.cubicTo(198.76,42.33,195.88,43.76,192.05,43.76).cubicTo(186.78,43.76,183.5,40.12,183.5,34.63)
    path.cubicTo(183.5,27.86,187.31,24.88,195.78,24.88).lineTo(201.,24.88).lineTo(201.,24.)
    path.cubicTo(201.,19.78,198.41,17.59,193.56,17.59).cubicTo(190.46,17.59,187.91,18.44,185.5,19.93)
    path.lineTo(185.5,15.71).cubicTo(188.42,14.48,191.29,13.86,193.92,13.86)
    path.cubicTo(201.73,13.86,205.25,17.79,205.25,25.69).close()
    path.moveTo(201.,28.72).lineTo(196.53,28.72).cubicTo(190.11,28.72,187.8,29.99,187.8,34.38)
    path.cubicTo(187.8,37.84,189.88,39.93,193.25,39.93).cubicTo(197.86,39.93,201.,35.92,201.,29.86).close()
    # r
    path.moveTo(228.45,14.26).lineTo(228.45,18.78).cubicTo(226.91,18.23,226.25,18.01,224.85,18.01)
    path.cubicTo(220.12,18.01,217.75,22.37,217.75,28.46).lineTo(217.75,43.)
    path.lineTo(213.5,43.).lineTo(213.5,14.75).lineTo(217.75,14.75).lineTo(217.75,18.55)
    path.cubicTo(219.66,15.56,222.05,13.88,225.78,13.88).cubicTo(226.56,13.88,227.31,13.94,228.45,14.26).close()
    # i
    path.addRect(g.rect(233.,3.5,4.,6.));path.addRect(g.rect(233.,14.75,4.,28.25))
    # u
    path.moveTo(245.5,14.75).lineTo(249.75,14.75).lineTo(249.75,31.)
    path.cubicTo(249.75,37.08,251.62,39.69,255.51,39.69)
    path.cubicTo(259.94,39.69,262.75,35.81,262.75,30.63).lineTo(262.75,14.75)
    path.lineTo(267.,14.75).lineTo(267.,43.).lineTo(262.75,43.).lineTo(262.75,38.64)
    path.cubicTo(260.25,42.48,257.58,43.72,254.03,43.72).cubicTo(248.48,43.72,245.5,39.75,245.5,31.93).close()
    # m
    path.moveTo(295.47,19.95).cubicTo(297.56,15.86,300.54,13.88,304.56,13.88)
    path.cubicTo(309.88,13.88,312.75,18.18,312.75,25.81).lineTo(312.75,43.)
    path.lineTo(308.5,43.).lineTo(308.5,25.81).cubicTo(308.5,20.28,306.66,17.95,303.12,17.95)
    path.cubicTo(298.85,17.95,296.25,21.64,296.25,27.51).lineTo(296.25,43.)
    path.lineTo(292.,43.).lineTo(292.,25.81).cubicTo(292.,20.36,290.22,17.95,286.69,17.95)
    path.cubicTo(282.4,17.95,279.75,21.75,279.75,27.51).lineTo(279.75,43.)
    path.lineTo(275.5,43.).lineTo(275.5,14.75).lineTo(279.75,14.75).lineTo(279.75,18.38)
    path.cubicTo(281.6,15.37,284.5,13.88,287.54,13.88).cubicTo(291.32,13.88,294.32,15.98,295.47,19.95).close()
    return path
def launch(t):
    from prism import project
    from state import track,Screen
    # The question-mark dot meets the first star in the official artwork.
    f=track((5.476,-202.,-150.,10.72,0.,0.,0.),(5.55,-202.,-149.,10.51,-3.3,1.1,.78),
            (5.729,-68.,-37.,1.723,-12.,6.,2.86),(5.925,589.,-7.,.674,-6.,2.7,.58),
            (6.138,807.,-2.,.608,-1.,.74,-.18),(6.626,813.,1.,.628,1.,-.33,-.18),
            (6.786,789.,1.,.618,1.31,-.23,-.12),(6.878,704.,-27.,.648,3.8,.29,.26),
            (7.152,146.,-121.,1.615,-.39,.1,.036),(7.483,96.,-126.,1.993,0.,0.,0.),log=2)
    x,y,z,yaw,pitch,roll=f(t)
    pointer=track((6.11,2062.,873.),(6.32,1815.,806.),(6.611,544.,621.),(6.716,457.,574.),
                  (6.841,457.,574.),(6.983,628.,433.),(7.183,1015.,337.),(7.323,1046.,346.))
    mx,my=pointer(t)
    active=g.pulse(t,6.759,.041)
    pen=1.092
    if t>7.021:
        st=Screen(t)
        x0,y0=project(st,st.pointer[:2])
        fn=g.ramp(t,7.021,7.219)
        mx,my=g.mix(mx,x0,fn),g.mix(my,y0,fn)
        pen=g.mix(pen,st.camera[2],fn)
    return dict(mount=(x,y,z),rotation=tuple(radians(v)for v in (yaw,pitch,roll)),
                pointer=(mx,my,pen*(1.-.153*active)),pressed=active)
def wordmark(z=9):
    s,c=paper(236,48,z)
    c.translate(-81.,0.)
    c.drawPath(logotype(),g.paint(g.W))
    return rgba(s)[:,:,3].copy()
if __name__=='__main__':
    a=cv.imread(str(A/'brand.png'),cv.IMREAD_UNCHANGED)[:48,81:317,3]
    b=wordmark(10)
    down=cv.resize(b,(236,48),interpolation=cv.INTER_AREA)
    e=np.abs(down.astype('float32')-a)
    print('Area difference',e.sum()/a.sum(),'overlap',np.minimum(down,a).sum()/np.maximum(down,a).sum())
    row=cv.resize(np.concatenate([a,down,e.astype('uint8')],axis=0),None,fx=4,fy=4)
    cv.imwrite(str(V/'trace.png'),row)

