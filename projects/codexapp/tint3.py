from tintstudy import *
B=source('tint_b.test')
D=B.replace('.012+.023*h','.007+.015*h+.011*dot(sun(),g)').replace('.354','.478').replace('3.37','3.68').replace('.178,.26,.294','.16,.204,.283').replace('height','height').replace('-.166,.021,.207','-.14,-.024,.175').replace('pool=.45+.41*h;','pool=.47+.37*h;')
E=D.replace('-.14,-.024,.175','-.109,-.041,.123').replace('.478','.511').replace('3.68','3.94').replace('4.35','4.64').replace('.16,.204,.283','.21,.28,.351')
picture_study('tint-c',[B,D,E],[45,101,1046,1257],450,True,(919,483,1439,992))
save(SEE/'tint-c-version.json',{'b':B,'d':D,'e':E})
