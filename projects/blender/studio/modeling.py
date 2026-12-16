"""P28 | start with the actual startup cube.

The calibration meshes come directly from the 5.2.3 Bevel modifier and a
32-vertex Cylinder. The modeling preview is staged in that coordinate
system and handed to the completed studio camera at the same optical axis.
"""
from direction import *
import actions as A

import opening

cut(0,'Blender 5.2 LTS')(opening.launch)

@cut(49,'Shape the housing in Edit Mode')
def scale(f,t):
    u=progress(t,49,92)
    a=follow(t,49,92,.37)
    sx=1.+.75*soft(t,52,64)
    sy=1.-.5078125*soft(t,66,79)
    sz=1.+.0625*soft(t,81,87)
    p=replace(CLAY,stage=0,dist=340.-34.*u,span=279.-22.*a,
              az=61.-39.*a,el=27.+4.*math.sin(a*math.pi)-5*a,
              aim=(0.,0.,0.),dest=(950.,541.),size=(32*sx,32*sy,32*sz),
              bevel=0,chosen=1,edit=1.,ui=1.77,edge=.88,cavity=.12,ridge=.74)
    def gui(c):
        orig=np.asarray(p.dest)
        mag=(sx*sy*sz)
        phi=math.radians(22.-31.*smooth(t,63,82))
        r=255.*mag
        pos=orig+vec(math.cos(phi),math.sin(phi))*r
        code=None if f<52 or f>=88 else 0 if f<65 else 1 if f<80 else 2
        # Freeze readouts to the integer exposure. Motion samples should
        # soften the hand and contour only, never two different numerals.
        values=(1.+.75*soft(f,52,64),1.-.5078125*soft(f,66,79),
                1.+.0625*soft(f,81,87))
        v=values[code] if code is not None else 0.
        if f<52:pos=bridge(t,48,52,(1090.,641.),pos)
        if f>=88:pos=curved(t,88,95,pos,(1214.,548.),(1344.,551.),(1470.,472.),soft)
        A.edit_gesture(c,p,code,v,pos,contact(t,49)+contact(t,87))
    return Plan(p,gui,n=7,shutter=.41,graphics=2)

BEVEL_TIMES=(127,131,134,137,139,141,143,145,147,150,153,156)
def bev_values(f):
    return min(12,max(1,bisect.bisect_right(BEVEL_TIMES,f)))
def bevel(f,t):
    amount=soft(t,102,122)
    count=bev_values(f)
    if f<125:
        q=progress(t,92,125)
        p=replace(CLAY,stage=0,dist=314.,span=267.-30.*q,az=24.-12.*q,el=23.-9.*q,
                  dest=(540.,539.),aim=(0.,0.,0.),bevel=amount,
                  segments=count,chosen=1,ui=2.28,edge=1.02)
    else:
        q=progress(t,125,166)
        p=replace(CLAY,stage=0,dist=145.,span=64.+12.*q,az=-43.+19.*q,el=19.+12.*q,
                  aim=(-47.,-7.5,26.5),dest=(487.,570.),bevel=1.,segments=count,
                  chosen=1,ui=2.66,edge=1.1,cavity=.65,ridge=.97)
    def gui(c):
        x,y,z=1093.,8.,2.425
        drag=102<=f<123 or 129<=f<157
        active='Amount' if f<125 else 'Segments'
        # The UI samples a numeric string at the whole frame. The cursor
        # and geometric radius are assessed throughout the exposure.
        amt=.2*soft(f,102,122)
        E.properties(c,x,y,z,'Bevel',amount=amt,segments=count,
                     hover=99<=f<125 or 126<=f<159,drag=drag,active=active)
        amount_start=np.array((x+247.*z,y+192.5*z))
        amount_end=np.array((x+282.*z,y+192.5*z))
        count_start=np.array((x+248.*z,y+216.*z))
        count_end=np.array((x+283.*z,y+216.*z))
        if f<102:pt=curved(t,90,102,(1400.,562.),(1506.,515.),(1594.,482.),amount_start,soft)
        elif f<123:pt=blend(amount_start,amount_end,amount)
        elif f<129:pt=bridge(t,123,129,amount_end,count_start)
        elif f<157:pt=bridge(t,129,157,count_start,count_end)
        else:pt=curved(t,157,166,count_end,(1782,538),(1725,577),(1660,632),smooth)
        E.pointer(c,*pt,2.01,contact(t,102,19)+contact(t,129,26),
                  'slide' if drag else 'arrow')
    return Plan(p,gui,n=6,shutter=.37,graphics=1)
cut(92,'Add a 0.2 m bevel')(bevel)
cut(125,'Increase the Bevel segments to twelve')(bevel)

@cut(166,'Fit the overmould and compression seal')
def seal(f,t):
    a=out(t,166,193,2.13)
    p=replace(CLAY,stage=1.24 if f<171 else 1.28,az=-41.+18.*a,el=25.-9.*a,
              aim=(0.,-3.,0.),span=223.-17.*a,dist=314.-18.*a,
              dest=(967.,556.),chosen=2 if f>=171 else 1,ui=1.72)
    def gui(c):
        E.full_view(c,p,caption='Grip • overmould' if f>=171 else 'Cube')
        point=curved(t,165,184,(949.,628.),(818.,627.),(768.,494.),(649.,488.),smooth)
        E.pointer(c,*point,1.89,contact(t,171))
    return Plan(p,gui,n=6,shutter=.47,graphics=1)

@cut(187,'Select a single rib')
def rib(f,t):
    u=progress(t,187,207)
    p=replace(CLAY,stage=2.,array=1,chosen=3,ui=2.,edge=.98,dist=155.,
              az=-39.+16.*u,el=20.+5.*u,span=82.-20.*u,aim=(-44.,-16.,17.),
              dest=(971.+27.*u,573.-6.*u),cavity=.68)
    def gui(c):
        first=p.project((-47.,-21.59,25.9))
        xy=curved(t,189,207,first,first+vec(103,21),(1283.,495.),(1432.,469.),soft)
        E.pointer(c,*xy,2.26,contact(t,187))
    return Plan(p,gui,n=6,shutter=.43,graphics=3)

RIB_TIMES=(207,218,223,227,230,233,236,239,242,246,251,256)
def rib_count(f):return bisect.bisect_right(RIB_TIMES,f)
@cut(207,'Build twelve ribs with Array')
def array(f,t):
    step=rib_count(f)
    q=progress(t,207,268)
    p=replace(CLAY,stage=2.,array=step,chosen=3,ui=2.33,edge=1.06,dist=127.,
              az=-17.+8.*q,el=24.-9.*q,span=36.7-2.0*q,aim=(-41.1,-21.5,22.55),
              dest=(470.+27.*q,455.-42.*q),cavity=.66)
    def gui(c):
        x,y,z=983.,5.,2.74
        E.properties(c,x,y,z,'Array',count=step,hover=214<=f<261,drag=215<=f<259)
        anchor=np.array((x+248.*z,y+174.*z))
        endpoint=anchor+vec(105.,0.)
        if f<215:pt=curved(t,207,215,(1432.,469.),(1519.,445.),(1561.,464.),anchor,follow)
        elif f<259:
            # One request per integer span in the same live control.
            frame=np.interp(t,[215.,*RIB_TIMES[1:],259.],[0.,*[i-.5 for i in range(1,12)],11.])
            pt=blend(anchor,endpoint,frame/11.)
        else:pt=curved(t,259,268,endpoint,(1753.,498.),(1664.,526.),(1579.,536.),soft)
        E.pointer(c,*pt,2.19,contact(t,215,42),'slide' if 215<=f<259 else 'arrow')
    return Plan(p,gui,n=6,shutter=.40,graphics=1)

@cut(268,'Wrap the remaining lands around the grip')
def wrap(f,t):
    q=smooth(t,266,292)
    count=12+min(13,int(1+(f-268)*.79))
    p=replace(CLAY,stage=2.4,array=count,chosen=3,ui=2.13,edge=1.04,
              az=-19.-42.*q,el=20.+4.*q,dist=135.+9.*q,
              aim=(-44.8-8.*q,-20.3+5.25*q,23.-3.*q),
              span=48.+8.*q,dest=(996.,488.),cavity=.62)
    return Plan(p,n=8,shutter=.33)

@cut(289,'Choose Add › Mesh › Cylinder')
def add_mesh(f,t):
    u=progress(t,289,350)
    z=2.14
    p=replace(CLAY,stage=2.4,chosen=0,ui=z,dist=283.,az=-18.+6*u,el=19.-3.*u,
              aim=(-18.,-7.,2.),dest=(1217.,598.),span=187.-14.*u,cavity=.47)
    def gui(c):
        points=A.add_targets(z)
        E.cursor3d(c,*p.project((8.5,-18.05,-1.45)),z)
        E.full_view(c,p,caption='Grip • overmould')
        if t<297:xy=curved(t,287,297,(529.,289.),(581.,195.),(553.,72.),points['Add'])
        elif t<309:xy=curved(t,297,309,points['Add'],(592.,27.),(658.,128.),points['Mesh'])
        elif t<316:xy=points['Mesh']
        else:
            xy=curved(t,316,344,points['Mesh'],(1102.,155.),(1083.,198.),points['Cylinder'],smooth)
        local=np.asarray(xy)/z
        hover=''
        if f>=305:hover='Mesh'
        if f>=313:
            hover=''
            if local[0]>=A.ADD_TX:
                for key,oy in A.menu_geometry(A.ADD_MESH)[1].items():
                    if abs(local[1]-(A.ADD_TY+oy))<9.5:hover=key
        if f>=294:E.plate(c,('Add',f>=298,f>=313,hover),lambda layer:
                          A.add_menu(layer,p,f>=298,f>=313,hover))
        E.pointer(c,*xy,2.18,contact(t,297)+contact(t,349))
    return Plan(p,gui,n=6,shutter=.37,graphics=2 if (f<329 or f>340) else 1)

@cut(350,'Seat the cylinder on its 32 vertices')
def cylinder(f,t):
    q=out(t,350,372,2.38)
    p=replace(CLAY,stage=2.7,form=1,az=-9.-20.*q,el=14.+6.*q,ui=1.78,
              aim=(4.,-7.,1.),dest=(1109.,532.),span=191.-5.*q,dist=263.,
              chosen=18,cavity=.58)
    def gui(c):
        E.full_view(c,p,caption='Cylinder')
        A.operation(c,p,'Add Cylinder',[('Vertices','32'),('Radius','0.948 m'),('Depth','0.15 m')])
        point=curved(t,349,370,(1150.,436.),(1332.,393.),(1507.,494.),(1504.,612.),soft)
        E.pointer(c,*point,2.,contact(t,349))
    return Plan(p,gui,n=7,shutter=.46,graphics=1)
def facing(f,t):
    q=progress(t,371,432)
    ins=soft(t,381,406)
    depth=soft(t,412,428)
    p=replace(CLAY,stage=2.7,form=2,inset=ins,extrude=depth,
              az=-31.+39.*q,el=21.-16.*q,ui=1.78,
              aim=(8.5,-20.45,-1.45),dest=(1071.-73.*q,574.),
              span=152.-10.*q,dist=241.-27.*q,chosen=18,
              edge=.97,cavity=.61,edit=1.,lensEdit=1.)
    def gui(c):
        E.full_view(c,p,edit=True,caption='Cylinder')
        origin=np.asarray(p.dest)
        if f<411:
            m=.1478125*soft(f,381,406)
            title=f'Inset Faces   •   Thickness: {m:.3f} m    Depth: 0 m'
            pos=origin+vec(391.-51.*ins,-96.+17.*ins)
            if f<381:pos=bridge(t,371,381,(1490.,601.),pos,soft)
        else:
            m=.1534375*soft(f,412,428)
            title=f'Distance: {-m:.3f} m along normal'
            pos=origin+vec(340.-14.*depth,-79.+88.*depth)
        A.live(c,p,title)
        A.dotted(c,origin,pos,1.17,7.7)
        E.pointer(c,*pos,2.2,contact(t,406)+contact(t,428),'cross')
    return Plan(p,gui,n=7,shutter=.4,graphics=1)
cut(371,'Inset the front face')(facing)
cut(412,'Extrude along the face normal')(facing)

@cut(432,'Turn the edge loop into the mount')
def holder(f,t):
    a=progress(t,432,452)
    p=replace(CLAY,stage=3.+1.86*a,az=8.+29.*a,el=6.+16.*a,ui=1.89,
              aim=(8.5,-20.45,-1.45),dest=(988.,549.),span=139.-24.*a,
              dist=221.-23.*a,chosen=4,edge=.90,cavity=.75,ridge=1.0,edit=1.,lensEdit=1.)
    return Plan(p,n=7,shutter=.39)
@cut(452,'Build the telescoping barrel')
def barrel(f,t):
    a=progress(t,452,493)
    v=soft(t,460,493)
    lead=smooth(t,452,467)
    stage=4.93+1.38*follow(t,452,490,.24)
    p=replace(CLAY,stage=stage,az=49.-32.*v+3.*math.sin(a*math.pi),
              el=21.-16.*v,roll=-3.-11.*a,ui=1.59,aim=(8.5,-22.1,-1.45),
              dest=(916.+52.*v,532.),span=112.-53.*v,dist=199.-33.*v,
              chosen=5 if f>=455 else 17,edge=1.,cavity=.86,ridge=1.1,
              edit=1. if f<478 else 0.,lensEdit=1.,
              unfold=10.*lead*(1.-smooth(t,467,488)))
    return Plan(p,n=9,shutter=.38)

