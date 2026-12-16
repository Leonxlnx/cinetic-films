from art import *
from composer import first
from work import chronos
import debug,closing
def shutter(b,q):
 if q==0:return 1
 if q>1 and 26.42<=b<=27.33:return 10
 busy=[(1,2.1),(3.1,4.4),(6.1,9.3),(11.3,13.4),(14.7,21.5),(22.9,25.1),(25.4,32.4),(37.3,41.2),(43.6,45.4),(47.4,49.5),(51,53),(54,57),(59.5,65.6),(71.4,74.3),(77.5,81.7)]
 return (6 if q>1 else 4) if any(i<=b<=j for i,j in busy) else (3 if q>1 else 2)
def frame(c,b):
 st=dict(dial=(0,0,0,0),wheel=(0,0,0),time=b*6/13,globe=(0,0,0,0),axis=(17,40,-12),sun=(30,98,1,0),ground=(1.,1.,1.),build=(1,0,0,1),crop=(960,540,1250,720),corner=0,knob=(0,0,0,0),pose=(0,0,0,0))
 if b<27.78:first(c,b,st)
 if 27.01<=b<27.78:chronos(c,b,st)
 elif 27.78<=b<38.95:chronos(c,b,st)
 elif 38.95<=b<56.59:debug.scene(c,b,st)
 elif b>=56.59:closing.finale(c,b,st)
 return st
