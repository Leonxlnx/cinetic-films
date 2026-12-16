"""Exposure envelopes around the small two-tone cursors.

The samples below are rounded screen speeds in px/frame, including camera
travel. A dark cursor with a white one-point edge is less forgiving of
temporal undersampling than a large painted curve. Preserve a slightly
shorter optical exposure near the fastest passes and integrate intermediate
positions while that edge is in transit.
"""
from math import ceil

SPEEDS=(
    # The insertion stroke arrives on the first rib and is typed across the line.
    ((35,13),(36,14),(37,6),(38,23),(39,40),(40,47),(41,49),(42,24),(43,21),
     (44,33),(45,38),(46,10),(47,76),(48,42),(49,81),(50,55),(51,19),(52,42),(53,0)),
    ((323,0),(326,74),(329,57),(333,33),(338,16),(344,3)),
    ((417,5),(423,27),(429,54),(431,56),(437,30),(443,11),(450,0)),
    ((494,0),(502,27),(508,53),(512,67),(515,57),(520,34),(526,14),(533,0)),
    ((979,0),(980,34),(981,29),(984,10),(986,24),(990,68),(991,77),(992,73),(994,56),(998,26),(1005,2)),
    ((1025,0),(1029,20),(1033,25),(1037,21),(1044,9),(1050,11),(1060,3)),
    ((1086,5),(1088,27),(1094,39),(1105,43),(1112,58),(1115,61),(1118,58),
     (1125,43),(1136,39),(1142,25),(1144,1)),
    ((1145,0),(1152,16),(1157,27),(1162,11),(1171,0)),
    ((1420,14),(1424,42),(1428,72),(1432,80),(1434,76),(1438,44),(1445,20),(1454,4)),
    ((1908,2),(1911,26),(1914,26),(1918,19),(1922,8),(1930,6))
)

def forecast(f):
    for track in SPEEDS:
        if f<track[0][0]:return 0.
        if f>track[-1][0]:continue
        for (start,v),(end,w) in zip(track,track[1:]):
            if start<=f<=end:return v+(w-v)*(f-start)/(end-start)
    return 0.

def refine(f,angle,n):
    speed=forecast(f)
    if speed<=1.:return angle,n
    if n==1 and speed>=11.:
        angle,n=53.,3
    if n==1:return angle,n
    q=max(0.,min(1.,(speed-9.)/44.))
    angle+=q*q*(3.-2.*q)*(min(angle,46.)-angle)
    # Spacing below 1.32 px on the high-contrast edge of the moving arrow.
    need=ceil((speed+1.5)*angle/(360.*1.32))
    n=max(n,min(9,need|1))
    return angle,n
