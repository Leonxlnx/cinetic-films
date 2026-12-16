import splice
from strips import *
for v in [0,1]:
    sheet(splice.scene,[1462,1510,1538,1575,1603,1630,1631,1659,1688,1716,1744,1771,1772,1800,1830,1860],'ride-'+str(v),4,440,v)
# The comparison renders share the same serial ticket as the two boards.
from excerpt import testversions
testversions()
