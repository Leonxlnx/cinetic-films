"""Kiprill, an original fictional instant camera. No borrowed geometry or external imagery."""
from workshop import *

# Optical axis, shutter line, output aperture and rotating review control
OC=(19.51,1.08)
SH=(-35.25,-4.18)
SLOT=(-7.50,5.67)
DIAL=(39.12,8.35)
PRINT=(39.12,-15.60)
LCD=(-12.56,.96)
FLASH=(-24.67,19.74)
GRIP=(-45.28,1.44)
AF=(-11.15,19.74)
PANEL=(-1.8,0.)
CW,CH,CT=74.,49.36,.452
CARD=(-7.50,33.60-CH/2.,-5.67)
WA,HA=69.6,42.96
FOCUS_Z=24.16
materials='BLUE DEEP CUT STEEL BLACK POWDER BOND TREAD RIM GLASS FLASH AFGLASS RUBBER HOLE MESH SHUTTER RUBY RING REAR LCD SCREEN GEAR DISK KEY ETCH PIN SLOT FEED BASE SPRING CHROME PLATEN FOIL MARGIN INK LABEL TAPE'.split()
# Material ids shared between Python & GLSL. _M keeps the namespace separate from named centers.
class _M:
    pass
m=_M()
for j,mat in enumerate(materials):setattr(m,mat,j)
DEFINES='\n'.join(f'#define {v} {i}' for i,v in enumerate(materials))+'\n'

def shell(g):
    # Right-hand full radius wraps the lens, left shoulder turns into a flat for
    # the output mouth. Corners are ordered TR, TL, BL, BR.
    dims=(112.,68.);rad=(23.5,8.5,15.3,34.5)
    g.plate((0.,0.),dims,rad,-11.99,7.88,m.BLUE,edge=2.22,bevel=.46,n=35,nz=12,cap=m.BASE)
    g.plate((0.,0.),(111.68,67.68),[k-.16 for k in rad],7.28,8.74,m.BOND,edge=.39,n=35)
    g.plate((0.,0.),dims,rad,8.42,12.02,m.BLUE,edge=1.77,bottom=.42,n=35,nz=11,cap=m.BASE)
    # Thin interrupted milled line around the front cap
    g.mouth((0.,0.),dims,rad,[(.24,8.48,-55.),(.072,8.614,-22.),(.014,8.723,-7.)],m.CUT,n=32)
    # Left grip compressed pill and contrasting material insert.
    g.plate(GRIP,(15.8,51.36),7.74,11.67,12.8,m.BOND,.41)
    g.plate(GRIP,(15.1,50.8),7.44,12.12,15.01,m.STEEL,1.72,bottom=.39)
    g.plate(GRIP,(12.79,48.26),6.31,13.69,16.91,m.RUBBER,2.50,bottom=.43,n=22)
    # Ground reference and tripod insert on base.
    g.orient(rx(pi*.5))
    g.slug((-6.88,-1.7),4.28,33.91,34.065,.048,m.CUT,n=52)
    g.slug((-6.88,-1.7),3.49,34.,34.13,.061,m.HOLE,n=54)
    # Narrow seam for charging and return contact.
    g.plate((-27.,-.37),(9.8,3.8),1.88,33.92,34.16,m.BOND,.105,n=9)
    g.plate((-27.,-.37),(8.86,2.98),1.47,34.01,34.172,m.HOLE,.062,n=9)
    g.plate((-27.,-.37),(6.92,.74),.36,34.13,34.198,m.PIN,.03,n=9)
    g.orient()

def flash_and_sensor(g):
    g.plate(FLASH,(17.17,6.81),3.4,11.87,12.48,m.BOND,.26,n=15)
    g.plate(FLASH,(16.38,6.23),3.1,12.27,12.68,m.CHROME,.19,n=18)
    g.plate(FLASH,(15.82,5.77),2.875,12.38,12.78,m.BLACK,.19,bottom=.14,n=16)
    g.plate(FLASH,(15.28,5.16),2.576,12.542,13.02,m.FLASH,.31,bottom=.098,n=21)
    # Smaller ambient sensor, then four drilled mic openings.
    g.slug(AF,2.24,11.87,12.29,.17,m.BOND,n=60)
    g.lathe(AF,[(2.09,12.17,0.),(2.07,12.37,38.),(1.93,12.44,90.),(1.73,12.44,102.),(1.64,12.30,158.)],m.CUT,n=76)
    g.lathe(AF,[(1.72,12.307,80.),(.90,12.476,84.),(.0,12.509,90.)],m.AFGLASS,n=89)
    for k in range(4):
        h=(-33.68+1.67*k,12.05)
        g.lathe(h,[(.59,12.025,81.),(.52,12.08,69.),(.46,12.082,112.),(.37,12.044,141.)],m.CUT,n=28)
        g.slug(h,.412,12.00,12.036,.01,m.HOLE,n=34)

def optic(g):
    # Fixed mount. Black isolator, polished bevel and meshed grating.
    g.slug(OC,29.52,11.72,12.59,.30,m.BOND,n=238)
    g.lathe(OC,[(29.17,12.21,0.),(29.16,12.61,8.),(29.01,12.87,38.),(28.84,12.99,72.),(28.64,13.025,90.),(28.2,13.025,90.),(28.12,12.85,138.)],m.CUT,n=236)
    g.lathe(OC,[(28.60,12.74,-32.),(28.35,13.33,-12.),(28.29,13.8,0.),(28.29,14.4,8.),(28.23,14.68,17.),(27.93,14.94,58.),(27.54,15.13,83.),(27.20,15.17,90.),(26.5,15.22,90.)],m.DEEP,n=230)
    g.lathe(OC,[(26.65,14.8,0.),(26.65,16.82,0.),(26.58,16.94,43.),(26.37,17.04,90.),(23.58,17.04,90.),(23.42,16.73,148.)],m.BLACK,n=213)
    # Telescoping group with deep isolator. Gaskets remain under the fixed ring.
    g.orient(id=4)
    g.lathe(OC,[(25.31,13.67,0.),(25.31,18.75,0.),(25.24,19.02,36.),(25.04,19.18,68.),(24.77,19.19,90.),(23.31,19.14,98.)],m.DEEP,n=239)
    g.lathe(OC,[(26.58,17.86,-90.),(26.83,17.90,-45.),(26.97,18.09,0.),(26.97,18.77,0.),(26.77,19.16,42.),(26.55,19.33,90.),(24.1,19.33,90.)],m.STEEL,n=239)
    g.flute(OC,26.76,19.18,22.07,.154,152,m.TREAD)
    g.lathe(OC,[(26.86,22.0,-28.),(26.89,22.18,2.),(26.88,22.55,12.),(26.71,22.72,51.),(26.41,22.76,83.),(24.0,22.76,90.)],m.CUT,n=264)
    # Bright outer edge then satin black engraved face.
    g.lathe(OC,[(26.45,22.55,0.),(26.45,22.84,7.),(26.24,23.47,22.),(26.06,23.76,45.),(25.76,23.87,77.),(25.16,23.88,88.),(25.04,23.89,90.)],m.BLACK,n=256)
    g.lathe(OC,[(25.14,23.80,5.),(25.12,23.932,34.),(25.014,23.98,89.),(18.14,23.98,90.),(17.91,23.82,124.),(17.85,23.54,173.)],m.RING,n=300)
    # Two narrow precision turned lips.
    g.lathe(OC,[(24.69,23.947,8.),(24.64,24.008,45.),(24.58,24.018,90.),(24.43,24.018,90.),(24.32,23.97,128.)],m.STEEL,n=261)
    g.lathe(OC,[(18.64,23.972,11.),(18.61,24.028,40.),(18.53,24.055,89.),(18.41,24.055,90.),(18.21,23.943,130.)],m.CHROME,n=264)
    g.lathe(OC,[(18.1,23.93,88.),(17.88,23.83,116.),(17.55,23.38,154.),(16.76,21.04,153.),(16.52,20.78,154.),(16.17,20.65,120.),(15.71,20.61,94.),(14.98,20.61,90.)],m.RIM,n=239)
    # A true spherical crown at the front of the virtual optical stack.
    sections=[]
    for r in np.linspace(16.48,0.,28):
        z=20.722+2.10*(1.-(r/16.48)**2)
        sections.append((r,z,90.-np.rad2deg(np.arctan(4.20*r/16.48**2))))
    g.lathe(OC,sections,m.GLASS,n=242)
    g.orient()

def release_and_output(g):
    top=rx(-pi*.5)
    g.orient(top)
    # Rearward top slot and guide. Body fragments in the slot are drilled in
    # the shader. The rollers sit just inside and clear the 0.452 mm print.
    g.mouth(SLOT,(77.72,4.14),2.05,[(.0,33.86,-18.),(.028,34.024,14.),(.085,34.14,51.),(.242,34.21,87.),(.448,34.23,91.),(.678,34.19,112.),(.792,34.11,131.),(.91,33.994,147.),(1.049,33.85,172.),(1.075,33.17,179.)],m.SLOT,n=18)
    g.plate(SLOT,(76.,2.46),1.16,32.68,33.21,m.HOLE,.25,n=13)
    # Cap with 1.46 mm travel and a small recessed press mark.
    g.plate(SH,(22.37,14.61),7.19,33.63,34.64,m.BOND,.41,n=23)
    g.mouth(SH,(21.76,14.14),7.04,[(0.,34.36,0.),(.027,34.63,16.),(.12,34.74,41.),(.29,34.81,75.),(.76,34.824,90.),(.90,34.801,113.),(1.03,34.73,134.),(1.18,34.54,159.)],m.CHROME,n=28)
    g.orient(top,id=1)
    g.plate(SH,(19.02,11.4),5.68,33.98,36.16,m.SPRING,.69,n=24)
    g.plate(SH,(19.26,11.64),5.80,35.28,36.855,m.SHUTTER,.89,bottom=.36,n=34,nz=11)
    g.orient()

def back(g):
    # Author in the rear-view basis. Camera body is asymmetric.
    rear=ry(pi)
    g.orient(rear)
    # LCD outer corners pulled in just enough to clear the rounded shoulder.
    g.plate(LCD,(76.84,49.66),(4.91,15.23,17.4,4.91),11.74,12.54,m.BOND,.31,n=27)
    g.plate(LCD,(76.20,49.02),(4.59,14.95,17.07,4.59),12.26,12.81,m.REAR,.24,n=26)
    g.plate(LCD,(75.23,48.14),(4.11,14.40,16.54,4.11),12.57,13.11,m.LCD,.30,bottom=.17,n=31)
    g.plate(LCD,(70.14,43.56),(2.03,11.7,13.81,2.03),13.058,13.126,m.SCREEN,.038,bottom=.019,n=25)
    # Silver print switch with engraved optical stock symbol.
    g.plate(PRINT,(18.74,11.76),5.85,11.71,12.68,m.BOND,.45,n=18)
    g.mouth(PRINT,(18.42,11.36),5.66,[(0.,12.32,0.),(.06,12.62,24.),(.19,12.76,60.),(.32,12.81,88.),(.53,12.79,94.),(.71,12.694,125.),(.781,12.48,164.)],m.DEEP,n=21)
    g.orient(rear,id=3)
    g.plate(PRINT,(16.68,9.68),4.82,12.07,14.24,m.KEY,.76,n=27,nz=7)
    # Fixed dial seat, followed by milled rotating bezel.
    g.orient(rear)
    g.slug(DIAL,11.37,11.66,12.48,.31,m.BOND,n=142)
    g.lathe(DIAL,[(11.09,12.01,0.),(11.03,12.42,21.),(10.84,12.58,43.),(10.61,12.621,82.),(9.84,12.62,90.)],m.CUT,n=177)
    g.orient(rear,id=2)
    g.slug(DIAL,9.78,12.09,13.25,.25,m.BLACK,n=149)
    g.lathe(DIAL,[(9.42,12.936,-90.),(10.14,12.936,-76.),(10.3,13.082,-26.),(10.34,13.21,0.),(10.33,13.46,0.)],m.STEEL,n=174)
    g.flute(DIAL,10.32,13.33,15.63,.196,69,m.GEAR)
    g.lathe(DIAL,[(10.32,15.565,0.),(10.32,15.68,13.),(10.23,15.798,35.),(10.07,15.812,71.),(9.92,15.829,90.),(9.36,15.829,90.),(9.15,15.641,146.)],m.CHROME,n=189)
    g.lathe(DIAL,[(9.34,15.626,19.),(9.32,15.94,14.),(9.21,16.053,55.),(8.97,16.088,86.),(7.78,16.092,90.),(6.91,15.96,110.),(5.43,15.683,101.),(3.55,15.464,95.),(.0,15.42,90.)],m.DISK,n=215)
    g.plate((DIAL[0],DIAL[1]+7.64),(1.15,2.43),.571,15.97,16.145,m.RUBY,.08,n=13)
    g.orient(rear)
    for k in [-1,0,1]:
        g.slug((DIAL[0]+2.02*k,22.82),.43 if k==0 else .30,11.901,12.047,.048,m.PIN,n=33)
    g.orient()

def machine():
    g=Stock()
    shell(g)
    optic(g)
    flash_and_sensor(g)
    release_and_output(g)
    back(g)
    v,t=g.assemble()
    print('Kiprill',(len(v),len(t)),'camera vertices and triangles',flush=True)
    return v,t

def lenticular():
    g=Stock()
    g.orient(id=5)
    g.plate((0.,0.),(CW,CH),2.078,-CT*.5,CT*.5,m.MARGIN,.053,n=32,nz=3,cap=m.FOIL)
    return g.assemble()

if __name__=='__main__':
    m1=machine();m2=lenticular()
