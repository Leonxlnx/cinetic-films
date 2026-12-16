"""Editorial read boundaries in the integrated lettering."""
from assembly import *
from studies import board
READS=[
 (60,121),(167,226),(248,305),(347,404),(441,531),
 (560,623),(646,731),(767,867),(887,952),(981,1058),
 (1093,1192),(1242,1443),(1494,1567),(1595,1686),
 (1846,1971),(1883,1970),(2005,2079),(2118,2224),(2354,2474),(2510,2559)]
if __name__=='__main__':
 for i in [0,1]:
  j=10*i
  points=[f for a,b in READS[j:j+10] for f in (a,b-1)]
  board('reading'+str(i),points,frame,4,386)

