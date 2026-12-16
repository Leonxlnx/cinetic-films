"""Windward | a dawn off the headland. Painted sky, sea stacks, lighthouse, distant swells."""
from atelier import *
INK=0x092241
SEA=0x065e70
FOAM=0xfff9d9
LIGHT=0xffe6af
PEACH=0xfda063
SUN=0xfffad8
DARK=0x10203c
def vapor(c,x,y,u,theta,flip,cols,seed):
 """Broad gouache marks and a number of dry bristle marks; mostly pulled off the canvas."""
 p=cols
 with saved(c,x,y,u,theta) as c:
  if flip:c.scale(-1,1)
  shape=('M-300 85L-300 -310 Q-72 -282 61 -146 Q142 -181 180 -93 C234 -116 283 -91 330 -39 Q359 -64 387 -34 '
  'C438 -31 473 5 526 -4 Q558 3 611 5 L522 18 C572 25 683 15 802 39 L622 33 Q503 32 399 66 L422 70 '
  'Q124 89 6 80 L-200 87Z')
  fill(c,shape,p[0])
  fill(c,'-235 -216 Q-70 -207 -15 -157 Q9 -162 54 -112 Q147 -168 171 -76 Q186 -61 247 -60 Q283 -61 295 -21 C333 -48 381 -4 412 -13 Q449 -5 479 11 Q333 1 331 25 Q240 -3 168 20 Q140 0 79 4 Q14 -2 -39 31 L-250 39Z',p[1])
  fill(c,'-230 -26 Q-197 -92 -164 -86 L-150 -92 Q-128 -152 -26 -134 Q22 -129 65 -86 Q117 -89 120 -49 C148 -77 195 -38 210 -41 Q262 -43 282 -8 Q237 -29 206 -24 L254 -8 Q218 -13 186 -2 Q78 12 41 36 L-236 48Z',p[2])
  fill(c,'-236 51 Q-102 28 -28 19 L-45 31 Q5 14 29 26 Q52 25 81 20 Q101 15 131 26 Q256 11 303 27 Q337 3 410 21 Q400 18 372 27 Q435 33 434 25 L474 24 Q452 41 404 38 Q383 42 323 62 Q204 86 135 81 Q11 62 -73 87 L-228 89Z',p[2])
  fill(c,'-232 85 Q22 55 95 59 L87 64 Q166 58 256 73 L175 75 Q-37 82 -234 95 Z',p[0],.85)
  with saved(c,clip=shape):
   strokes(c,seed,(-230,-158,410,67),110,p[0],(1,-.04),90,11,.27)
   strokes(c,seed*17,(-230,-100,530,80),155,p[1],(1,.04),162,6,.45)
   dust(c,seed,302,15,84,20,390,p[0],2.8,.4)
  for b in [[77,93,305,89],[218,102,476,77],[413,62,584,58],[634,49,788,47],[560,46,666,46],[427,-43,628,-10],[125,122,282,123]]:
   pointed(c,b,7,p[0],.82)
  strokes(c,seed*9,(172,65,461,99),31,p[0],(1,-.1),110,4,.9)
def cliffs(c):
 # Bluish peninsulas appearing through layers of marine haze.
 fill(c,'-225 453L103 431L147 459L217 470L245 509L341 484L398 498L470 502L528 530L580 548L588 579L672 583L719 641L912 667L-200 670Z',0xf3ae78,.72)
 fill(c,'1018 657L1333 563L1384 540L1391 548L1428 541L1439 531L1471 542L1503 540L1582 492L1632 480L1664 485L1739 418L1910 392L2110 324L2112 729L1053 734Z',0xdd9c76,.78)
 fill(c,'1155 665L1414 594L1464 580L1488 568L1504 580L1544 551L1577 545L1650 511L1801 381L1921 376L2057 369L2094 707Z',0x727487,.91)
 fill(c,'1200 691L1451 632L1512 598L1526 603L1554 593L1606 548L1668 518L1812 429L2100 400L2187 706Z',0x315675)
 fill(c,'-192 387L113 429L222 455L267 486L328 487L380 515L419 507L472 532L495 566L499 592L563 581L581 598L606 619L673 612L699 634L769 647L794 699L-182 728Z',0xb47c70)
 fill(c,'-202 430L241 461L293 511L313 516L365 536L413 535L450 578L481 587L492 608L547 607L582 628L601 657L736 647L802 694L-243 707Z',0x5c5368)
 # Lighthouse set into a broken cliff. Deep shadow underneath, coral rim on the lit face.
 rock='-200 391L-51 355L-1 365L48 389L86 417L133 424L157 438L191 439L223 427L230 416L290 422L314 449L329 449L332 482L367 496L375 546L386 529L411 523L431 560L440 606L469 616L480 644L535 650L557 683L-221 707Z'
 fill(c,rock,gradient((148,386,356,653),[0x1b3555,0x0d334b,0x164155]))
 fill(c,'-160 371L-47 352L1 361L47 387L94 399L109 394L157 426L189 429L231 411L282 414L288 423L235 425L203 438L141 437L84 413L-11 400Z',0x316666)
 fill(c,'77 407L127 415L146 431L203 428L228 414L290 417L312 444L291 425L241 425L164 437L129 433Z',0xe57448)
 fill(c,'228 416L290 418L317 448L327 448L332 485L368 500L373 544L348 503L344 523L318 487L322 521L296 472L273 462L251 430L197 442Z',0x955058)
 fill(c,'285 417L298 420L316 445L327 450L335 485L368 498L372 523L361 507L324 485L312 451L295 446L281 426L239 421Z',0xff9057)
 fill(c,'380 551L387 528L410 524L433 559L437 603L428 574L403 535L396 546L413 569L390 555Z',0xf59158)
 with saved(c,clip=rock):
  strokes(c,580,(96,442,383,659),110,0x6a6274,(.3,1),73,9,.5)
  strokes(c,118,(55,438,355,623),95,INK,(.39,1),80,13,.83)
  strokes(c,12,(208,423,344,505),46,PEACH,(.35,1),41,5,.44)
 # Trees are individually windshorn.
 g=random.Random(67)
 for j in range(23):
  x=g.uniform(-28,200);y=367+.39*x+g.uniform(-3,4)
  h=g.uniform(9,46)
  with saved(c,x,y,g.uniform(.8,1.3),-10,h/45):
   fill(c,'-3 5L-9 -5L-5 -6L-11 -7L-5 -17L-8 -16L-5 -26L-8 -24L1 -49L3 -31L7 -28L4 -25L8 -13L5 -12L13 4Z',0x193751)
 with saved(c,256,413,1.03,-.5):
  # Tiny white lightkeeper’s cottage and a vermilion watchtower.
  fill(c,'-46 -20L-20 -23L-6 -13L-7 6L-46 6Z',0xf0ac66)
  fill(c,'-47 -19L-29 -17L-29 5L-45 6Z',0x8c4a4b)
  fill(c,'-53 -13L-45 -25L-20 -25L-13 -13L-24 -20L-31 -13Z',0x2d3140)
  box(c,-25,-9,4,11,0,INK)
  fill(c,'-12 -75L10 -75L19 5L-18 5Z',0xfff0b5)
  fill(c,'-13 -72L1 -74L-1 4L-18 4Z',0xbf5b41)
  fill(c,'-15 -57L13 -56L15 -38L-16 -40Z',0xf54125)
  fill(c,'-15 -57L0 -56L0 -38L-16 -40Z',0x842e39)
  fill(c,'-18 -14L18 -13L19 4L-19 4Z',0xf74220)
  fill(c,'-18 -14L0 -13L0 4L-19 4Z',0x8e3542)
  box(c,-14,-92,27,17,1,INK)
  box(c,-5,-89,16,10,1,0xffd768)
  fill(c,'-19 -93L1 -106L17 -92Z',0x7f3432)
  fill(c,'-3 -102L1 -106L17 -92L6 -93Z',0xff4a21)
  pen(c,'0 -101L1 -114',INK,2)
  pen(c,'-17 -75L17 -74',INK,4)
  pen(c,'-18 -75L-18 -81L18 -81L18 -75',INK,1.4)
  for y in [-65,-49,-32]:box(c,3,y,4,7,1,INK)
  dot(c,7,-85,17,0xffbd3e,.25,blur=10)
  dot(c,6,-85,4,0xfffcde)
 return
CLOUD_TIPS=((462,306,96,7),(368,359,262,6),(44,401,419,20),(488,392,142,8),(469,398,41,3),
            (430,459,258,5),(603,505,231,3),(1494,178,400,4),(1487,157,122,10),(441,231,272,-9))
def sky(c,advect=False):
 box(c,-360,-265,2640,1594,0,gradient((1262,-82,1314,654),[0x0f4262,0x277f8b,0x93c1ae,0xffcf8f,0xff8e54],[0,.27,.54,.79,1]))
 # Dry atmospheric striations and broad crosshatches.
 strokes(c,87,(-271,-71,2060,644),540,0xffd79c,(1,-.15),620,16,.085)
 strokes(c,541,(-271,-71,2055,576),800,0xc0e1ce,(1,-.1),180,3,.18)
 dot(c,806,491,493,0xffd97e,.33,blur=145)
 dot(c,821,448,324,0xffda7c,.29,blur=55)
 vapor(c,-36,195,.86,-9,False,[0xffd18e,0xff9868,0xbb6565],8)
 vapor(c,2042,181,.86,6,True,[0xffdc99,0xf5a163,0xe27551],21)
 vapor(c,1934,99,.9,8,True,[0xefa66b,0xbe6757,0x60455a],44)
 vapor(c,2057,32,.92,-1,True,[0x8e5559,0x594a59,0x293853],96)
 vapor(c,-100,156,.85,-2,False,[0xf69a61,0xaf6060,0x6e455a],19)
 vapor(c,-110,35,.95,-10,False,[0xa65f57,0x695161,0x233d57],12)
 dot(c,695,478,226,SUN)
 dot(c,695,478,221,0xfffbe0)
 vapor(c,-26,351,.76,-4,False,[0xffdf9a,0xffad6a,0xff874d],11)
 for x,y,b,d in CLOUD_TIPS:
  if advect and x!=44:continue
  pointed(c,(x,y,x+b,y-(10 if b>280 else 3)),abs(d),0xffd18b)
 cliffs(c)
 box(c,-310,650,2570,670,0,gradient((0,650,0,830),[0x226976,0x084b64,0x102848]))
 g=random.Random(706)
 for j in range(180):
  y=g.uniform(638,772)
  x=g.uniform(222,1710)
  w=g.uniform(17,230)
  lit=(y<670 and 414<x<763) or 532<x<825
  pointed(c,(x,y,x+w,y+g.uniform(-17,5)),g.uniform(2,8),g.choice([0xffce84,0xfffdd2,0xf18544]) if lit else g.choice([0x3c9395,0x0c405d,0x93b796]),.84)

