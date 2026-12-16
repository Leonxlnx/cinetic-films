"""Contrast alternate lenses, entrances and real page actions."""
from screen import proof
from render import *
import buttons,lower,entry,film
lens_frames=[1925,1927,1933,1937,1947,1955,1965,1969,1973,1977,1981,1985,1990,1999,2013,2018,2022,2023,2032,2046]
log_frames=[2409,2429,2444,2475,2477,2479,2481,2483,2485,2488,2491,2496,2504,2519,2557,2615,2616,2643]
option_frames=[2143,2153,2157,2159,2161,2163,2165,2168,2175,2180,2181,2186,2191,2197,2203,2212]
def study():
    guard.budget(ROOT,10)
    proof('lower:cut',lens_frames,400,4,'track-main',800)
    proof('lower:pan',lens_frames[4:12],400,4,'track-alt',800)
    proof('buttons',option_frames,420,4,'actions-B',840)
    proof('entry',log_frames,480,3,'paste-diagonal',960)
    proof('entry:scale_quick',log_frames[3:9],480,3,'paste-scale',960)
    proof('entry:place_quick',log_frames[3:9],480,3,'paste-still',960)
    proof('entry',[2482,2557],560,2,'inline-native',1920,True)
    proof('buttons',[2175,2194],560,2,'buttons-native',1920,True)
    proof('lower:cut',[1937,1976,2017],532,3,'track-native',1920,True)
if __name__=='__main__':study()

