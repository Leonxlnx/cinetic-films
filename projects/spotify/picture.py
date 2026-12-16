"""Night Swim. Frame 0 is the first frame. Native 60 Hz. Scene dispatch and shutter policy."""
import launch,route,splice,end
FILM_END=2700
cuts={0,20,42,56,84,111,225,254,294,339,422,508,686,733,783,986,1155,1211,1256,1410,
      747,900,956,1028,1069,1434,1575,1631,1772,1856,1913,2025,2067,2081,2110,2143,2194,2250,2506,2556}
MOTION=[
    (28,78,3),(80,117,3),(117,128,2),(151,196,3),
    (217,225,2),(225,244,6),(252,284,6),(290,325,5),(325,346,3),
    (369,398,4),(422,465,3),(508,535,5),(591,614,3),(618,642,6),(642,668,2),(675,697,3),
    (730,747,6),(748,758,2),(758,779,6),(790,845,5),(877,900,4),(905,933,2),(984,1010,6),(1041,1056,2),(1061,1118,3),(1118,1126,2),
    (1153,1182,3),(1212,1253,5),(1268,1298,3),(1308,1340,3),(1362,1404,5),
    (1495,1539,5),(1617,1681,2),(1692,1768,4),(1863,1908,5),
    (2067,2097,2),(2113,2141,6),(2205,2239,5),(2252,2304,4),
]
def samples(f):
    return next((n for a,b,n in MOTION if a<=f<b),1)
# On a vertical sheet the letter strokes can cross 125 physical pixels in a
# single refresh. Aim for roughly one physical pixel between exposed samples.
# The shutter remains steady through a gesture and the exposure count follows
# its speed. Each tuple is first frame, speed peak, end, samples, shutter width.
EXPOSURES=(
    (225,234,244,24,.18),(252,267,284,15,.20),(290,316,339,6,.29),
    (369,385,398,5,.28),(422,447,465,5,.29),
    (508,515,535,16,.18),(591,602,614,7,.215),(618,631,642,23,.183),
    (675,681,697,4,.30),(730,741,747,14,.20),(758,767,779,10,.21),
    (790,816,845,7,.225),(877,889,900,6,.24),(984,992,1010,15,.18),
    (1061,1089,1118,5,.27),(1153,1159,1182,5,.25),(1212,1234,1253,6,.23),
    (1268,1283,1298,7,.22),(1308,1321,1340,4,.27),(1362,1383,1404,7,.225),
    (1495,1516,1539,8,.235),(1617,1649,1681,3,.35),(1692,1730,1768,4,.315),
    (1863,1885,1908,6,.30),(2113,2127,2141,13,.19),(2205,2222,2239,12,.212),
    (2252,2277,2304,6,.26))
def exposure(f,minimum):
    for a,top,b,n,shutter in EXPOSURES:
        if a<=f<b:
            p=(f-a)/(top-a) if f<top else (b-f)/(b-top)
            p=1.-(1.-p)**1.74
            return max(minimum,round(n*p)),shutter
    return minimum,.33
def scene(c,f,version=0,raster=1920):
    if not -1<=f<FILM_END:raise ValueError(f)
    if f<508:launch.scene(c,f,version,raster)
    elif f<1410:route.scene(c,f,version,raster)
    elif f<2067:splice.scene(c,f,version,raster)
    else:end.scene(c,f,version,raster)
