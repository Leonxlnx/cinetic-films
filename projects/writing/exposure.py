"""Shutter density at the sensor, in real source frames.
Values describe the number of linear-light sub-exposures across a 160° shutter.
The moving word, glyph edge and travelling point need more samples than a hold.
"""
from bisect import bisect_right

KEYS=[
    # Original note. Pull out and turn on “back” and “forth”.
    (0,12),(14,17),(25,22),(36,22),(46,15),(60,6),
    (98,3),(108,5),(116,13),(127,6),(140,4),
    (150,14),(157,25),(163,35),(170,34),(178,16),
    (194,9),(207,26),(220,31),(230,26),(238,12),
    (248,27),(257,36),(263,30),(273,19),(281,12),
    # Return to Notes and follow the cursor.
    (294,5),(319,7),(333,14),(344,21),(354,19),(366,12),(376,5),
    (450,2),(493,4),(513,7),(529,5),(545,6),(560,10),(575,11),(590,6),(598,3),
    (632,6),(645,13),(653,17),(661,14),(674,5),
    (726,3),(750,6),(774,3),(842,5),(891,3),
    # Key Points periphery travels up to 80 px in one shutter opening.
    (905,12),(910,32),(914,42),(918,46),(922,40),(925,31),(930,12),(933,7),
    (940,10),(953,18),(961,13),(972,8),(978,17),(986,24),(995,18),(1004,8),(1012,4),
    # The selection passes from the first detail to the next.
    (1035,3),(1049,9),(1062,15),(1075,8),(1084,3),
    (1190,3),(1208,10),(1220,21),(1228,23),(1235,14),(1248,7),(1260,3),
    (1312,3),(1328,9),(1343,19),(1352,22),(1364,13),(1380,6),(1395,3),
    (1494,3),(1514,8),(1536,18),(1550,14),(1567,5),
    # Compression into periods, passage through type and return to Notes.
    (1580,5),(1592,13),(1606,21),(1631,22),(1644,18),(1656,10),
    (1669,16),(1688,24),(1695,27),(1705,20),(1719,9),
    (1737,8),(1747,18),(1758,12),(1769,18),(1778,17),(1791,19),(1802,14),(1822,7),
    (1832,5),(1858,6),(1877,14),(1892,10),(1902,3),(1993,4),(2010,13),(2022,7),
    # Three details fold away and the points finish the line.
    (2034,7),(2047,16),(2053,15),(2068,6),(2078,8),(2090,7),(2113,3),
    (2147,6),(2165,9),(2181,7),(2201,4),(2210,1),
    (2282,1),(2301,9),(2327,7),(2359,6),(2417,3),(2518,2),(2530,1),(2610,1)
]
FRAMES=tuple(f for f,j in KEYS)
assert list(FRAMES)==sorted(set(FRAMES))

def density(frame,base):
    j=min(len(KEYS)-1,max(1,bisect_right(FRAMES,frame)))
    a,low=KEYS[j-1]
    b,high=KEYS[j]
    return max(base,round(low+(high-low)*(frame-a)/(b-a)))

if __name__=='__main__':
    import movie
    from master import CUES,KEYS as SHOTS
    for label,a,b in zip(SHOTS,CUES[:-1],CUES[1:]):
        old=[movie.baseline(f/60.)for f in range(a,b)]
        new=[density(f,n)for f,n in enumerate(old,a)]
        print(label,sum(old),sum(new),round(sum(new)/sum(old),2))

