"""The skipper. Separate drawings for the coat, neck, face, hooked mandibles and wing."""
from wind import *
from cutter import GOLD,WOOD,DARK,SAFFRON
FACE=0xffefce
RUST=0xae2e20
BLACK=0x081f36
PINE=0x0b384d
YOLK=0xffa512
def cheek(c):
 cap='M-37 -41C-43 -72 -24 -110 9 -111C41 -114 55 -91 52 -74Q47 -42 29 -29L-16 -32Z'
 fill(c,cap,BLACK)
 with saved(c,clip=cap):
  fill(c,'-47 -25Q-31 -81 -3 -96 Q-27 -82 -18 -49L4 -11Z',PINE)
  fill(c,'-53 -33Q-35 -110 -3 -110L-12 -121L-28 -99Z',0x1f4f64)
  strokes(c,695,(-41,-100,-7,-43),124,0x356073,(-.29,1),13,.83,.57)
  strokes(c,694,(-35,-62,-21,-19),69,BLACK,(.11,1),9,1.3,.9)
  pen(c,'M-27 -77Q-17 -111 16 -110',0xffcb71,3)
  pen(c,'M-29 -77Q-11 -112 16 -109',0xffe6aa,1)
  dust(c,89,-25,-68,9,23,240,PINE,.48,.84)
 # Splayed feathers on the nape.
 fill(c,'M-22 -80Q-28 -81 -37 -88L-25 -88L-33 -93Q-21 -90 -15 -92L-19 -102L-7 -94Z',BLACK)
 pen(c,'M-30 -86L-23 -85M-27 -90L-16 -87',0xffda73,1.7)
 oval(c,-25,-89,1.3,.6,0xffd856)
 face='M-6 -44Q-29 -68 -8 -88C13 -108 39 -102 43 -79Q54 -58 33 -39L17 -30L-21 -32Z'
 fill(c,face,FACE)
 with saved(c,clip=face):
  fill(c,'-8 -52Q19 -44 34 -63Q50 -55 32 -34L-6 -30Z',0xffc882)
  fill(c,'-17 -75Q-11 -95 17 -98Q-14 -86 -17 -61Z',0xffdf8d)
  fill(c,'-21 -62L-12 -46L9 -44L-2 -51L9 -49L-8 -61Z',0xfff9db)
  pen(c,'M-3 -92Q19 -107 35 -93',0xfffadd,2.1)
  strokes(c,231,(-15,-92,42,-40),94,0xffce98,(-.27,1),11,.91,.75)
  strokes(c,230,(-9,-70,24,-47),38,0xfffff1,(-.63,1),11,1.2,.9)
  pen(c,'M-16 -68Q-15 -57 -6 -54',0xffdf8e,1.4)
  dust(c,19,17,-81,14,9,183,0xe76429,.49,.42)
 # The small puffin eye plate and the corner of the bill stay on the face.
 fill(c,'M3 -80L9 -89L18 -85L21 -76L16 -69L17 -60Q9 -69 3 -80Z',0xff5d29)
 fill(c,'M5 -75Q8 -69 17 -61Q14 -67 17 -71L13 -72Z',0xe2411c)
 pen(c,'M10 -88L16 -85',0xffb636,1.25)
 fill(c,'M22 -61Q20 -79 39 -83L43 -71L34 -55L23 -55Z',BLACK)
BILL_OUTLINE='M25 -72Q42 -87 62 -74Q77 -68 84 -52L66 -54Q47 -49 23 -55Z'
def upperbill(c):
 # Blue-grey hinge, gold stripe, red horny tip. A secondary narrow highlight catches the upper curve.
 t=BILL_OUTLINE
 fill(c,t,BLACK)
 with saved(c,clip=t):
  fill(c,'M37 -76Q66 -85 86 -52L73 -53Q56 -52 26 -56L28 -70Z',0xff431b)
  fill(c,'M33 -78Q53 -82 62 -75L57 -54L41 -54Z',0xffb521)
  fill(c,'M24 -76Q45 -83 45 -68Q48 -61 49 -52L21 -55Z',0x0b3451)
  fill(c,'M61 -66Q80 -64 86 -50L78 -53Q66 -57 58 -54Z',0xe7211e)
  pen(c,'M57 -76Q50 -67 52 -58',0xffea68,1.1)
  pen(c,'M60 -74Q54 -63 56 -56',0xfff4dd,2.05)
  pen(c,'M45 -77Q41 -70 48 -58',0x992124,1.3)
  pen(c,'M42 -71Q49 -62 49 -57',0xff7c1d,1.25)
  pen(c,'M62 -72Q72 -67 76 -60M69 -63L74 -58',0xffb12c,.91)
  pen(c,'M32 -74Q47 -82 62 -75',CREAM,1.7)
  pen(c,'M30 -72Q40 -80 45 -75',0x418299,1.2)
  fill(c,'M32 -68Q33 -73 39 -72Q39 -70 32 -68Z',BLACK)
  strokes(c,32,(53,-70,82,-60),52,0xff8c23,(.26,1),8,.72,.44)
  pen(c,'M25 -55Q56 -55 82 -54',BLACK,2.3)
def lowerbill(c):
 t='M23 -59Q50 -55 82 -54Q45 -38 23 -54Z'
 fill(c,t,BLACK)
 with saved(c,clip=t):
  fill(c,'M40 -57L80 -55L63 -53L57 -49L42 -51Z',0xaf1928)
  fill(c,'M47 -58L56 -55L53 -49L48 -52Z',0xff9618)
  pen(c,'M22 -54Q50 -42 82 -54',0xe7651d,1.4)
def jacket(c):
 t='M-28 -49L-43 -44Q-47 -26 -56 -21L-48 -16L-57 9L25 25Q29 -3 34 -30L-4 -39Z'
 fill(c,t,YOLK)
 with saved(c,clip=t):
  fill(c,'-23 -45Q-25 -8 -10 12L5 22L37 19L44 -36Z',0xffb70c)
  fill(c,'-48 -27Q-47 -15 -19 -20L-34 7L-53 9Z',0xd54922)
  fill(c,'-33 -8L-26 -21L-15 -17L-34 -2L-18 -6L-36 19L-42 12Z',0xf67617)
  pen(c,'M16 -28L8 16',0xa63321,2.2)
  pen(c,'M14 -27L6 10',0xffdf48,1.4)
  pen(c,'M-19 -13L-29 1M-34 -21L-47 -19M-26 -21L-38 -19',0xf05914,2)
  strokes(c,741,(-36,-20,22,-1),49,0xff8d1c,(.3,-1),11,1,.6)
  dust(c,22,-23,-10,19,11,220,CREAM,.46,.74)
  dot(c,18,-8,2.4,0xa83c25)
  dot(c,17,-9,.8,0xffe767)
 fill(c,'-37 -45Q-52 -52 -57 -41Q-63 -24 -34 -19L-5 -32L4 -45Z',0xffce29)
 pen(c,'M-57 -38Q-58 -49 -45 -45',0xffee8d,2.2)
 fill(c,'M-49 -26L-30 -37L-17 -25L-29 -19Z',0xff831b)
def collar(c):
 sh='M-44 -39Q-31 -49 -6 -46Q28 -46 34 -50Q39 -48 32 -42L29 -30Q15 -23 -21 -27Z'
 fill(c,sh,0xd61f1d)
 with saved(c,clip=sh):
  fill(c,'M-32 -30Q8 -32 32 -43Q23 -34 39 -31Q-3 -17 -32 -30Z',0xaa1832)
  pen(c,'M-45 -39Q-20 -36 32 -45',0xff5934,6)
  pen(c,'M-33 -43Q9 -40 35 -50',0xffb854,2)
  fill(c,'-32 -42L-27 -36L-24 -38L-21 -34L-19 -44Z',0xffaf3f,.62)
  strokes(c,176,(-45,-42,32,-30),98,0xff8247,(1,-.27),16,.91,.51)
def flipper(c):
 sh='M-7 -25Q11 -15 59 -25L63 -13Q7 11 -7 -23Z'
 fill(c,sh,BLACK)
 with saved(c,clip=sh):
  pen(c,'M2 -17Q24 -7 55 -18M8 -24Q29 -19 57 -25',0x1e495a,1.01)
  pen(c,'M37 -22L59 -24',0x2d687e,1.05)
  strokes(c,331,(12,-21,52,-9),49,PINE,(1,-.25),9,.61,.8)
 sleeve='M-16 -27Q9 -19 25 -20L29 -3Q8 6 -6 -6L-11 -7Z'
 fill(c,sleeve,0xffcf19)
 with saved(c,clip=sleeve):
  fill(c,'-3 -17Q5 -3 29 -6L26 5L-6 7Z',0xffab0d)
  pen(c,'M22 -19L25 -3',0xf57815,1.9)
  pen(c,'M24 -20L27 -2',0xffef86,1.45)
  pen(c,'M-6 -23Q7 -18 21 -20',0xffdf60,2.1)
  strokes(c,19,(-6,-18,18,-4),22,0xffef86,(1,-.25),8,.81,.74)
def tiller(c):
 pen(c,'M34 -6L82 -23',WOOD,6)
 pen(c,'M34 -8L82 -25',0xf67730,1.42)
 dot(c,83,-24,3.8,0x9e2f26)
 dot(c,83,-25,2.1,0xfbaa30)
 fill(c,'M43 -13C44 -26 54 -25 60 -20Q64 -15 59 -15Q51 -18 49 -11Q42 -9 43 -13Z',BLACK)
 pen(c,'M46 -18Q50 -24 59 -19',0x17445b,1.44)
PLATES.update({
 'crown':(cheek,(-48,-124,64,10),10,.156,.98,202),
 'bill':(upperbill,(11,-91,93,-40),10,.18,.98,203),
 'mandible':(lowerbill,(18,-68,91,-35),10,.18,.9,204),
 'coat':(jacket,(-71,-62,41,38),8,.2,.9,205),
 'collar':(collar,(-59,-58,51,-19),8,.18,.92,209),
 'sleeve':(flipper,(-27,-36,75,10),8,.18,.94,210),
 'tiller':(tiller,(25,-33,90,4),8,.18,.94,211),
})
def rotate_around(x,y,deg=0,s=1,tx=0,ty=0):
 return Pose(x+tx,y+ty,s,deg)@Pose(-x,-y)
def wet_fur(c,p,blink,look,sightline=None):
 # A dark round eye has a lower lid and a fine upper arc. Pupil moves independently beneath it.
 with p.save(c):
  x=12;y=-79
  h=6.26*(1-.98*blink)
  oval(c,x,y,6.8,h+.5,BLACK)
  if blink<.94:
   clip=sk.Path()
   clip.addOval(rect(x-6.1,y-h,12.2,2*h))
   with saved(c,clip=clip):
    oval(c,x+1,y+1,5.86,5.87,0x16465b)
    aim=-look*1.2 if sightline is None else sightline
    dot(c,x+look*1.6,y-.14+aim,5.31,BLACK)
    dot(c,x+2+look*.59,y-2.44,1.87,SALT)
    dot(c,x-1.6,y+3.1,.78,0xffce86,.8)
  if blink>.13:
   w=6.8
   q=sk.Path();q.moveTo(x-w,y+.5);q.quadTo(x,y-2+blink*6,x+w,y+.5)
   pen(c,q,BLACK,1.5,blink)
  dot(c,26,-59,6,0xff9f19)
  dot(c,26,-60,3.5,0xffb82d)
  pen(c,'M23 -60Q24 -63 27 -63',0xffe594,1.27)
def shut(f,t):
 return smooth((f-t+5)/4.3)*smooth((t+6.6-f)/5.7)
def reaction(f):
 t=tau*(f-709)/240
 s=windpass(f)
 # Head bobs are slight. The neck turns around the collar, the eye anticipates it.
 listen=move(f,1036,1068)*ease(f,1103,1085)
 lean=move(f,1073,1124)*ease(f,1184,1150)
 follow=move(f,1132,1167)*ease(f,1216,1186)
 bend=move(f,1089,1116)*ease(f,1154,1136)
 breathe=move(f,1120,1137)*ease(f,1160,1144)
 sight=move(f,1182,1220)*ease(f,1433,1337)
 fly=move(f,2168,2206)*ease(f,2389,2341)
 toss=smooth((f-1371)/80)*.8*sin(2*t+.45)
 lift=listen+fly*.82+sight*1.15
 deg=s*(1.55*sin(t*2-.25)+1.4*sin(3*t-.5)+.74*sin(5*t-1.2))+toss-11*lift+4.4*lean+2.7*bend-7*follow
 tilt=2.2*sin(2*t)*s+listen*1.9-3*lean+2*sight+1.4*toss-1.8*follow
 dip=s*(1.25*sin(2*t-.4)+.43*sin(4*t+.21))+lean*2.35-lift*2+.71*bend
 gaze=min(1.,lift+.9*move(f,1175,1188)*ease(f,1240,1218)+.77*lean+.74*follow)
 jaw=5.1*listen+3.9*sight+.8*s*max(0,sin(2*t))+4.5*fly+4.7*breathe
 blink=max(.27*shut(f,1121),max(shut(f,k) for k in (765,1070,1183,1388,1580,1694,1914,2155,2315)))
 steer=6.6*lean-3*sight+gust(f)*3*sin(2*t-1)+2*toss-3.1*follow
 return tilt,deg,dip,gaze,jaw,blink,steer
def captain_pose(pose):
 return pose@Pose(-252,-56,.886,-2)
def ensemble(pose,f):
 tilt,deg,dip,gaze,jaw,blink,steer=reaction(f)
 group=captain_pose(pose)
 body=group@rotate_around(-13,4,tilt,1,0,dip*.52)
 face=body@rotate_around(4,-29,deg,1,0,dip)
 return group,body,face,gaze,jaw,blink,steer
def pupil(pose,f):return ensemble(pose,f)[2](12,-79)
def skipper(frame,pose,f,level=None):
 group,body,face,gaze,jaw,blink,steer=ensemble(pose,f)
 tail(frame,body,f,level=level)
 frame.draw('coat',body,level=level)
 frame.draw('crown',face,level=level)
 frame.draw('mandible',face@rotate_around(26,-56,jaw),level=level)
 frame.draw('bill',face@rotate_around(26,-56,-jaw*.42),level=level)
 sight=-gaze*1.2+1.71*move(f,1098,1128)*ease(f,1156,1136)-1.12*move(f,1142,1167)*ease(f,1207,1183)
 wet_fur(frame.c,face,blink,gaze,sight)
 frame.draw('collar',body@rotate_around(-18,-31,-deg_scarf(f)),level=level)
 t=group@rotate_around(82,-23,steer)
 # The sleeve swings from the shoulder to meet the tiller. The right end of the tiller stays fixed.
 sx,sy=body(-6,-18);gx,gy=t(51,-19)
 angle=math.degrees(math.atan2(gy-sy,gx-sx))+.91
 arm=Pose(sx,sy,math.hypot(gx-sx,gy-sy)/57.01,angle)@Pose(6,18)
 frame.draw('sleeve',arm,level=level)
 frame.draw('tiller',t,level=level)
def deg_scarf(f):return 1.65*sin(tau*(f-750)/48)*gust(f)
def vessel(frame,pose,f,level=None,bird=True,accessories=True):
 frame.draw('base',pose,level=level)
 sail(frame,pose,f,'main','main' if bird else 'main2',level)
 sail(frame,pose,f,'jib',None,level)
 frame.draw('upper',pose,level=level)
 if accessories:
  flag(frame,pose,f,level)
  skipper(frame,pose,f,level)
 frame.draw('hull',pose,level=level)
def demo():
 frame=Frame()
 frame.clear(0xffedce)
 p=Pose.pinned(-238,-131,(947,535),7.51,-4.2)
 vessel(frame,p,1097)
 frame.save('stills/listen.jpg')
def build():
 for k in ('ensign','twill','crown','bill','mandible','coat','collar','sleeve','tiller'):
  if not location(k).is_file() or '--force' in sys.argv:bake(k)
 demo()
if __name__=='__main__':build()

