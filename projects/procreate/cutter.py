"""Windward | the cutter artwork. Coordinate origin at the foot of the mast."""
from horizon import *
RED=0xfe451f
FLAME=0xff6722
VERMILION=0xf8291e
GOLD=0xffbb27
CREAM=0xfff0ce
WOOD=0xae4631
DYE=0x932039
PLUM=0x6d2131
SAFFRON=0xff990c
MAIN='M-121 -536 Q-226 -522 -319 -450 C-327 -341 -359 -268 -445 -171 Q-265 -186 -24 -189 C-69 -299 -74 -427 -121 -536 Z'
JIB='M-80 -521 C21 -444 240 -277 314 -168 Q120 -113 15 -166 Q-24 -341 -80 -521 Z'
FLY='M23 -471 Q315 -333 377 -143 Q267 -132 205 -121 Q160 -271 23 -471Z'
HULL='M-370 -77 Q-184 -35 -37 -55 C154 -78 301 -101 407 -156 Q388 -118 365 -102 Q347 -6 241 71 Q-210 134 -305 62 Q-361 23 -370 -77 Z'
LAP='M-426 -173 Q-224 -168 -24 -188'
GAFF='M-361 -439 Q-213 -514 -112 -551'
BOOM='M-462 -167 Q-258 -167 -15 -184'
PENNANT='M-133 -605 C-195 -614 -230 -596 -279 -612 Q-337 -632 -400 -600 L-345 -605 Q-302 -596 -269 -597 L-325 -590 Q-263 -566 -211 -579 Q-179 -584 -132 -573 Z'
def pole(c):
 pen(c,'M-137 -615L1 -28',INK,14)
 pen(c,'M-137 -615L1 -28',0xb44427,9)
 pen(c,'M-137 -615L1 -28',0xffda73,3)
 for i in [0,.04,.05,.06,.12,.17,.24,.31,.38,.45,.52,.62,.7,.71,.72,.84,.85]:
  x=-137*(1-i);y=-615+587*i
  pen(c,[(x-7,y+2),(x+8,y-2)],INK,4)
 dot(c,-137,-615,7,INK)
 dot(c,-138,-616,3.8,0xffcb43)
def wires(c):
 # Weather shrouds sit behind the canvas.
 for q,w in [('M-131 -590L-356 -65',2.4),('M-122 -571L400 -154',3.3),('M-123 -568L330 -111',2.1),('M-123 -565L369 -146',1.45),('M-133 -585L-356 -436',2.2),('M-135 -587L-311 -458',1.7),('M-355 -441Q-319 -306 -434 -171',1.7),('M-134 -594L-126 -459L-56 -152',1.54)]:
  pen(c,q,INK,w)
 pen(c,GAFF,INK,9)
 pen(c,GAFF,0xea7831,5)
 pen(c,GAFF,0xffc267,1.7)
 for i in range(5):
  x=-317+41*i;y=-462-19*i
  pen(c,[(x,y-3),(x+7,y+27)],INK,4)
 pen(c,'M-352 -437L-307 -451',INK,2)
 pen(c,BOOM,INK,13)
 pen(c,'M-461 -169Q-256 -172 -14 -187',0xe17537,5)
 pen(c,'M-461 -170Q-257 -173 -14 -189',0xffdd94,2)
 pen(c,'M-421 -168L-268 -66M-408 -168L-289 -60',INK,2)
 pen(c,'M-449 -169Q-407 -102 -335 -66',INK,1.8)
 pen(c,'M-37 -257L-105 -49M-43 -219L-122 -40',INK,2.2)
 pen(c,'M37 -174L216 -79M29 -167L262 -78',INK,2.6)
 for x,y in [(-355,-441),(-447,-167),(-415,-168),(-315,-170),(-99,-181),(-54,-184),(-37,-186)]:
  pen(c,[(x-2,y-6),(x+1,y+7)],INK,5)
  pen(c,[(x+4,y-6),(x+6,y+5)],0x8e4633,5)
def pennant(c,a=0):
 # The red streamer rolls with the passing gust, drawn as two travelling contours.
 def knots(b):
  u=np.linspace(.0,b,max(4,round(46*b)))
  dy=10*np.sin(7*u+2*a)+5*np.sin(13*u+2*a+1)+7*np.cos(4*a+4*u)
  x=-134-259*u
  y=-594+u*(dy*1.35-7)-u**2*19
  r=18-6*u-12*u**7
  return [(float(i),float(j)) for i,j in zip(x,y-r)],[(float(i),float(j)) for i,j in zip(x,y+r)]
 t,b=knots(1)
 d=t + [(-291,mix(t[27][1],b[27][1],.5))] + b[:40][::-1]
 fill(c,d,RED)
 with saved(c,clip=d):
  fill(c,[(-144,-640),(-188,-618),(-220,-568),(-181,-561)],LIGHT)
  fill(c,[(-226,-620),(-256,-624),(-294,-573),(-260,-566)],0x9e2734)
  pen(c,t,0xffc34a,5)
  pen(c,b,PLUM,7,.6)
  strokes(c,452,(-368,-612,-160,-586),18,0xffad6c,(1,.04),65,3,.6)
def symbol(c,t=1):
 """A long-winged tern is painted directly across the red mainsail."""
 with saved(c,-217,-338,1,-9):
  s='-3 15C-18 -14 -45 -24 -99 -20 Q-88 -27 -59 -30 Q-72 -34 -93 -33 C-51 -47 -17 -42 2 -12 C18 -47 57 -68 105 -60 Q67 -52 63 -43 Q83 -50 107 -48 C48 -37 23 -17 13 13 Q40 3 48 10 Q28 15 13 25 L-12 33 L-45 63 L-32 40 L-55 46Z'
  fill(c,s,CREAM,t)
  pen(c,'M-80 -18Q-43 -20 -27 -5M28 -23Q47 -36 84 -40',FOAM,2,t*.88)
  strokes(c,12,(-80,-25,0,-13),25,RED,(1,.17),33,1.7,t*.42)
def mainsail(c,stage=3):
 if stage==0:pen(c,MAIN,RED,6);return
 fill(c,MAIN,RED)
 if stage==1:return
 with saved(c,clip=MAIN):
  fill(c,MAIN,gradient((-398,-393,-38,-194),[0xff9931,0xff5d1d,0xf2281d,0xe71922,0xae1536],[0,.24,.55,.81,1]))
  fill(c,'-341 -445L-305 -465Q-323 -312 -422 -162L-463 -174Z',0xffc23f)
  fill(c,'-345 -391Q-279 -488 -108 -512L-102 -570L-310 -504Z',0xffb345)
  fill(c,'-113 -538 Q-83 -332 -185 -189L-17 -159Q-48 -288 -56 -437Z',0xc91831,.74)
  fill(c,'-112 -539 C-121 -360 -99 -306 -42 -196 L-22 -157L-47 -322Z',0x991a35,.68)
  fill(c,'-239 -473Q-192 -494 -130 -503 Q-204 -478 -247 -452Z',0xff8e1e)
  fill(c,'-320 -450Q-333 -289 -443 -170Q-301 -320 -299 -459Z',0xffd474,.91)
  fill(c,'-314 -437 Q-292 -337 -387 -217Q-356 -304 -322 -395Z',0xffed96,.26)
  fill(c,'-219 -188 Q-96 -230 -74 -326 Q-72 -268 -23 -185L-201 -174Z',0x931737,.48)
  fill(c,'-174 -188Q-87 -206 -44 -233L-24 -188Z',0xcd1c28)
  fill(c,'-195 -191Q-110 -189 -25 -204L-20 -165L-419 -156Q-365 -178 -195 -191Z',0x680e32,.67)
  for s in ['M-300 -460Q-272 -330 -386 -179','M-220 -513Q-174 -358 -300 -178','M-145 -526Q-79 -392 -197 -183','M-121 -542Q-31 -315 -102 -180']:
   pen(c,s,0x971c33,2,.61)
   with saved(c,2,0):pen(c,s,0xffbc53,2,.57)
  for k in ['M-391 -225Q-245 -250 -38 -231','M-365 -302Q-214 -334 -43 -310','M-334 -382Q-185 -443 -60 -398']:
   pen(c,k,0xaf1c2a,1.3,.52)
   with saved(c,0,2):pen(c,k,0xffc065,1.2,.41)
  strokes(c,218,(-417,-523,-169,-196),235,0xffbb40,(-.37,1),77,9,.21)
  strokes(c,187,(-347,-482,-83,-197),132,0xff471e,(-.41,1),121,13,.4)
  strokes(c,65,(-143,-620,-52,-172),65,0x961432,(.22,1),192,8,.35)
  strokes(c,116,(-375,-280,-52,-172),75,0x7d1434,(-.88,.18),149,5,.25)
  dust(c,25,-336,-316,42,66,760,0xffdf62,1.7,.58,26)
  dust(c,48,-169,-237,87,27,1250,0x851034,2,.53,-17)
  if stage>2:symbol(c)
  pen(c,MAIN,0xfbb54f,8,.84)
  pen(c,'M-442 -175Q-278 -192 -23 -194',0xff9a67,2,.68)
  for x,y in [(-303,-450),(-125,-518),(-36,-198),(-417,-181)]:
   dot(c,x,y,4.7,PLUM)
   dot(c,x,y,2.6,0xffc662)
  fill(c,'-116 -448Q-91 -426 -83 -410 L-103 -453Z',0xffaa44,.91)
def foresail(c,stage=3):
 if stage==0:pen(c,JIB,RED,6);return
 fill(c,JIB,RED)
 if stage==1:return
 with saved(c,clip=JIB):
  fill(c,JIB,gradient((2,-457,152,-157),[0xff761c,0xffae19,0xff6515,0xf52c1e,0xe52724],[0,.22,.59,.79,1]))
  fill(c,'-80 -521C61 -376 111 -301 19 -167 Q-19 -204 -52 -360Z',0xc61632,.84)
  fill(c,'-75 -511Q39 -316 35 -150L-30 -152L-44 -377Z',0x931634,.93)
  fill(c,'-80 -520Q50 -367 111 -164Q203 -241 267 -196L250 -336Z',0xff9519,.64)
  fill(c,'-71 -512C66 -356 150 -331 288 -191L283 -253L15 -477Z',0xffe083)
  # Ivory bars painted to the wind and the weather seam.
  fill(c,'-42 -468 C82 -410 264 -302 226 -233 C146 -220 53 -219 0 -232L-16 -268C84 -258 174 -281 186 -299Z',0xffc34c,.63)
  if stage>2:
   band='-49 -337 C40 -321 148 -362 191 -394 L296 -307 C215 -254 40 -243 -36 -263Z'
   fill(c,band,CREAM)
   fill(c,'-48 -327Q53 -327 73 -335Q75 -291 69 -259L-15 -246Z',0xff8c46,.91)
   pen(c,'M-49 -325 Q80 -313 175 -368M-39 -253Q120 -234 279 -289',0xffd480,4)
   pen(c,'M-48 -236Q135 -226 279 -269',0xffd480,2.5)
  fill(c,'3 -179 Q107 -177 185 -207Q114 -178 60 -169L38 -165L44 -170L29 -162Z',0x911637,.84)
  fill(c,'133 -145Q254 -169 304 -215Q306 -186 333 -168L205 -139L123 -135Z',0xb41f30)
  fill(c,'132 -451Q221 -240 320 -177L266 -354Z',0xff9b1c,.89)
  for k in ['M-55 -500Q138 -320 78 -144','M-51 -492Q182 -333 173 -135','M-24 -484Q222 -326 262 -147']:
   pen(c,k,0xac1a32,1.3,.55)
   with saved(c,2,0):pen(c,k,0xfdf1b8,1.9,.51)
  strokes(c,321,(-42,-491,288,-133),134,0xffc12d,(.53,.81),165,7,.22)
  strokes(c,171,(-17,-212,314,-161),52,0xa91b31,(-1,.11),118,4,.65)
  dust(c,207,51,-252,22,93,460,0x80152f,1.8,.38,-10)
  dust(c,203,246,-194,30,44,568,0xffd525,1.75,.38,-8)
  pen(c,JIB,0xffbc45,8,.8)
  pen(c,'M15 -170Q140 -122 314 -174',0xff8f5a,3.2)
  for x,y in [(25,-173),(298,-172)]:
   dot(c,x,y,4.7,PLUM);dot(c,x,y,2.2,0xffc662)
def spars(c):
 # The stem and guard lines bite into the red without drawing a cartoon outline.
 pen(c,'M317 -168L351 -131M298 -164L302 -110M-112 -572L-1 -62',INK,2.2)
 pen(c,'M-118 -574L-1 -62',0xffc470,1.35)
 pen(c,'M-99 -523Q-50 -350 6 -171',PLUM,1.6)
 pen(c,'M-103 -549L-33 -140Q-11 -105 71 -117',INK,1.6)
 pen(c,'M-47 -170Q-24 -99 38 -93Q89 -88 114 -129',INK,2)
 for x,y in [(-133,-576),(-123,-546),(-42,-189),(-36,-163),(-30,-137),(-21,-97)]:
  pen(c,[(x-8,y+1),(x+10,y-2)],INK,5)
  pen(c,[(x-6,y-2),(x+4,y-4)],0xffa53e,2)
def cabin(c):
 outline='M-161 -48L-147 -108 Q-39 -123 106 -130L145 -77L216 -64 Q-10 -16 -166 -35Z'
 fill(c,outline,INK)
 fill(c,'-140 -95L-133 -105Q-24 -107 100 -122L129 -74L-142 -42Z',0xe0722c)
 fill(c,'-131 -103Q27 -108 92 -121L112 -83Q31 -83 -68 -64L-136 -62Z',0xffd064)
 fill(c,'-114 -99Q0 -105 92 -119L98 -108Q11 -107 -105 -87Z',0xffedab)
 fill(c,'-155 -68Q-18 -71 149 -93L144 -69L-165 -40Z',0xaa4132)
 pen(c,'M-158 -104Q-39 -115 105 -127',INK,10)
 pen(c,'M-159 -109Q-31 -115 102 -132',CREAM,6)
 for i in range(4):
  x=-109+i*58
  y=-81-i*5
  dot(c,x,y,13,WOOD)
  dot(c,x-1,y-1,10,INK)
  fill(c,[(x-6,y-7),(x-2,y-9),(x+9,y+1),(x+3,y+8)],SEA)
  dot(c,x+3,y-5,3,CREAM)
 # raised rail and fairleads
 pen(c,'M147 -83Q198 -101 243 -122Q312 -141 401 -167',INK,3)
 for x,y in [(189,-100),(242,-122),(312,-141),(367,-156),(398,-166)]:
  pen(c,[(x,y),(x-1,y+29)],INK,4.2)
 pen(c,'M179 -107Q248 -121 389 -166',0xffc543,1.8)
 pen(c,'M-360 -85L-358 -111Q-274 -88 -185 -90',INK,3)
 for x in [-358,-312,-260,-206]:
  y=-109+(x+358)*.13
  pen(c,[(x,y),(x-3,y+46)],INK,4.2)
def hull(c):
 fill(c,HULL,gradient((28,-134,49,60),[0x325671,0x0b324e,0x111a35,0x391732]))
 with saved(c,clip=HULL):
  fill(c,'289 -104C339 -112 358 -124 403 -169L392 -78L321 19L271 40Q330 -54 344 -107Z',0x185677)
  fill(c,'-377 -58C-337 34 -228 67 -8 34Q260 0 393 -110L343 88L-234 140Z',0xef371e)
  fill(c,'-377 -33C-297 66 -107 66 66 23Q255 0 362 -85L316 62L-244 129Z',0x9d1834)
  for i in [0,1,2,3,4]:
   with saved(c,0,i*16):
    pen(c,'M-358 -49 Q4 45 383 -121',0x286783,2,.45)
    pen(c,'M-358 -46 Q4 48 383 -118',0x001530,3,.57)
  strokes(c,416,(-384,-74,140,41),76,0x347483,(1,-.06),165,6,.47)
  strokes(c,417,(86,-70,344,26),86,0x296f82,(1,-.43),192,6,.64)
  pen(c,'M-382 -50 Q-63 25 387 -129',0xff9421,7)
  pen(c,'M-381 -45 Q-57 28 380 -124',0xf95a24,4)
  pen(c,'M-386 -67 Q-42 12 417 -151',0xffefb8,22)
  pen(c,'M-382 -76 Q-38 4 419 -158',0xf48026,14)
  for i in range(3):
   x=46+69*i;y=-22-16*i
   dot(c,x,y,11.5,0xf99030)
   dot(c,x,y,8.5,INK)
   pen(c,[(x-5,y-6),(x-2,y-8),(x+2,y-8)],FOAM,2.7)
  dot(c,331,-87,14,0xffad22)
  dot(c,332,-86,10,0x062242)
  dot(c,336,-90,3.8,0xffecad)
 pen(c,'M-377 -78 Q-188 -32 -37 -55 C154 -78 301 -101 417 -161',INK,8)
 pen(c,'M-377 -80 Q-187 -36 -37 -59 C154 -82 301 -105 417 -164',0xffcb58,3.8)
 pen(c,'M321 -121L467 -178',INK,9)
 pen(c,'M322 -123L467 -180',0xeb812c,3)
 pen(c,'M466 -177L334 -33',INK,2.9)
 pen(c,'M-116 -578L468 -177',INK,2)
 pen(c,'M-116 -579L468 -178',CREAM,1)
 for i in range(4):pen(c,[(421+i*8,-155-i*3),(416+i*8,-167-i*3)],INK,3.2)


def puffin(c,a=0):
 # The helmsman. Triangular compressed bill, fine orbital flecks, black mantle, foul weather coat.
 with saved(c,-252,-65,1.01,-1.7*sin(a),.89):
  # A red scarf blowing back towards the stern.
  dx=sin(a*2)
  p=sk.Path()
  p.moveTo(-2,-50);p.cubicTo(-52,-42,-75,-78+dx*16,-135,-60+dx*8)
  p.lineTo(-98,-59+dx*9);p.lineTo(-117,-47+dx*8);p.cubicTo(-72,-65+dx*13,-56,-25,-14,-30);p.close()
  fill(c,p,0xeb291b)
  with saved(c,clip=p):
   fill(c,'-99 -82L-94 -37L-77 -36L-82 -77Z',0xffd05e)
   fill(c,'-73 -81L-71 -26L-66 -30L-65 -74Z',CREAM)
   pen(c,p,0x9d1530,3.8,.78)
  # Black cap and cream face.
  fill(c,'-35 -31C-45 -62 -23 -111 12 -111Q44 -113 52 -74Q47 -33 29 1L-14 3Z',INK)
  fill(c,'-6 -44Q-29 -68 -8 -88C13 -108 39 -102 43 -79Q53 -61 33 -39L17 -13L-21 -10Z',CREAM)
  fill(c,'-10 -58Q14 -43 36 -65Q50 -55 32 -34L-6 -30Z',0xffc882)
  # Ridged bill, layered from cere to scarlet tip.
  fill(c,'M28 -76Q45 -86 67 -72L84 -52L69 -52L60 -47Q39 -43 23 -56Z',0x132440)
  fill(c,'M37 -76Q70 -84 84 -53L71 -54Q53 -49 26 -56L28 -70Z',0xff461b)
  fill(c,'M34 -75Q54 -80 62 -74L57 -54L42 -54Z',0xffb521)
  fill(c,'M32 -74Q45 -81 45 -68Q48 -62 49 -52L25 -56Z',0x0b3451)
  pen(c,'M27 -55Q54 -56 80 -55',DARK,2)
  pen(c,'M59 -74Q53 -62 56 -56',0xffefe3,2)
  dot(c,26,-59,6,0xff9f19)
  fill(c,'M4 -80L9 -89L18 -85L21 -76L16 -69L17 -60Q9 -69 4 -80Z',0xf25727)
  dot(c,12,-79,6,INK)
  dot(c,14,-81,1.8,CREAM)
  # The bright lit edge and windblown cheek feathers.
  pen(c,'M-27 -77Q-17 -111 16 -110',0xffcb71,3)
  pen(c,'M-23 -81L-31 -86L-24 -86L-29 -90L-16 -90',INK,2)
  fill(c,'M-28 -49L-43 -44Q-47 -26 -56 -21L-48 -16L-57 9L25 25Q28 -5 34 -30L-4 -39Z',0xffa414)
  fill(c,'-37 -45Q-52 -52 -57 -41Q-63 -24 -34 -19L-5 -32L4 -45Z',0xffce29)
  fill(c,'-48 -27Q-47 -15 -19 -20L-34 7L-53 9Z',0xd54922)
  fill(c,'-39 -39Q-20 -36 32 -45L29 -30Q15 -23 -21 -27Z',0xcd1921)
  pen(c,'M-39 -39Q-20 -36 30 -44',0xff5934,5)
  pen(c,'M16 -28L8 16',0xa63321,2.2)
  fill(c,'-7 -23Q19 -14 58 -24L62 -13Q8 11 -7 -23Z',INK)
  fill(c,'-15 -27Q12 -14 25 -17L29 -3Q7 7 -8 -7Z',0xffd621)
  pen(c,'M-19 -13L-29 1M-34 -21L-47 -19M-26 -21L-38 -19',0xf05914,2)
  # Tiller end
  pen(c,'M40 -10L82 -23',WOOD,6)
  dot(c,48,-17,5,INK)
def deck(c):
 fill(c,'-364 -75Q-132 -81 154 -98L360 -138L318 -85L-6 -20L-330 -36Z',0x542a2f)
 fill(c,'-360 -77Q-144 -79 62 -74L312 -116L244 -80L-157 -40Z',0xb0512a)
def boat(c,stage=3,a=0):
 wires(c);pole(c)
 mainsail(c,stage);foresail(c,stage)
 spars(c);pennant(c,a);deck(c);cabin(c);puffin(c,a);hull(c)
def rig(c,x=1020,y=702,deg=-5,s=1,a=0,stage=3):
 with saved(c,x,y,s,deg):boat(c,stage,a)

