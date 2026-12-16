"""Native subframe density by moving edge.

Intervals are inclusive. These add resolution to an exposure where the
arrow, caret or brush travels fastest. The center of every movement stays
on the same recorded frame. The caret changes line with a narrower cone,
as does the last readable phrase where the dark page rolls off the top.
"""
DENSITY=((5,7,13),(40,45,29),(62,64,13),(113,117,25),
    (176,176,7),(177,177,13),(178,181,25),(182,183,11),(184,184,5),
    (277,282,35),
    (333,349,5),(367,379,7),(719,722,7),(1008,1012,9),
    (1328,1329,7),(1364,1384,7),(1989,1991,11),
    (2069,2075,5),(2110,2110,7),(2114,2122,25),(2126,2127,7),
    (2213,2218,5),(2386,2386,13),(2387,2393,23),(2394,2394,13),
    (2412,2415,5),(2429,2430,5),(2456,2457,7),
    (2517,2528,19),(2549,2549,5),(2561,2591,7))
SLEW={177:.204,178:.129,179:.096,180:.093,181:.117,182:.174,183:.226,
      2386:.206,2387:.170,2388:.151,2389:.186,2390:.229}
def proposed(f,n):
    if n==1:return n
    for a,b,r in DENSITY:
        if a<=f<=b:return max(n,r)
    return n
