"""Second-pass key poses and full contact strip, in one device context."""
from render import *
from motion_sheet import sheet

timings=[.4,4.76,8.52,10.94,12.42,13.93,14.01,17.92,
         20.,20.75,21.5,21.93,22.,22.34,22.94,23.28,
         24.36,26.8,29.52,30.29,30.99,31.72,31.99,32.01,
         33.26,34.4,34.96,35.63,36.64,37.88,40.02,41.51]
tidal=[42.01,43.32,43.47,44.,44.5,45.1,45.6,46.01,46.5,47.,47.5,48.02,
       48.77,49.58,50.7,51.57,52.07,52.49,53.01,53.39,53.98,54.46,55.03,55.83,
       56.,57.46,58.74,60.02,60.89,61.76,62.52,63.31]
ending=[63.74,64.,64.52,64.99,65.48,66.8,68.9,70.56,71.23,71.82,
        72.,72.24,72.74,73.2,73.86,74.55,75.14,75.74,76.78,77.46,
        77.83,78.15,78.52,79.7,80.52,81.35,83.,85.96]
if __name__=='__main__':
    film=Film(640,2)
    for j,b in enumerate((tidal,ending,timings)):
        contact(film,b,'map-b'+str(j)+'.jpg')
        print('map-b'+str(j),flush=True)
    for j,(a,b,step) in enumerate(((602,647,1),(647,692,1),(692,732,2))):
        sheet(film,a,b,f'touch-c-{j}.png',width=272,step=step)
        print('touch-c',j,flush=True)
