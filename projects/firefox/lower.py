"""The two linked controls at the foot of the split. Compare entrances."""
from pair import *
CUT_IN=1927
RESOLVE=2023
anchor=(
 (1985,705,551,3.456,0,0,0,960,540),
 (1994,808,555,3.518,0,0,0,960,540),
 (2008,837,559,3.569,0,0,0,960,540),
 (2023,840,560,3.59,0,0,0,960,540),
)
track=lens(
 (1927,260,561,3.866,0,0,0,960,540),
 (1937,258,560,3.845,0,0,0,960,540),
 (1951,268,556,3.655,0,0,0,960,540),
 (1963,328,545,3.313,0,0,0,960,540),
 (1974,482,543,3.356,0,0,0,960,540),
 *anchor)
slide=lens(
 (1941,*paired(1941)),
 (1949,607,375,1.58,0,0,0,960,540),
 (1962,492,468,2.273,0,0,0,960,540),
 (1971,523,525,2.912,0,0,0,960,540),
 *anchor)
def show(c,t,start,camera):
    if start-.5<=t<RESOLVE-.5:
        desktop(c,t,.14)
        confirming(c,t,camera,True)
    else:confirming(c,t)
def cut(c,t):show(c,t,CUT_IN,track)
def pan(c,t):show(c,t,1941,slide)
def short(c,t):show(c,t,1967,track)
act=cut

