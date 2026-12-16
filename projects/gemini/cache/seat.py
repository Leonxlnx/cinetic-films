from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sheet as grid,reprise
from typecase import *
import inspect,time
original=inspect.getsource(grid.camera)
old=grid.camera
def zoom(n):
    if n==0:
        grid.camera=old
    else:
        script=original.replace('213.5,205.,4.61','191.3,188.,5.17').replace('211.,197.,4.53','191.1,181.,5.06')
        script=script.replace('205.,186.,4.551','176.47,179.,5.358').replace('211.,181.,4.611','173.0,177.,5.514')
        script=script.replace('212.,178.,4.81','172.,174.,5.718')
        d=vars(grid).copy()
        exec(script,d)
        grid.camera=d['camera']
    grid.CELL_SIZE=13.7 if n<2 else 14.19
    grid.CELL_WEIGHT=417 if n<2 else 465
    reprise.framing.cache_clear()
def look():
    now=time.monotonic()
    times=[31.431,31.851,32.391,33.011,34.729,35.114,35.617,35.942]
    w=354;h=199
    board=Image.new('RGB',(3*w+8,len(times)*(h+4)-4),0x212121)
    for n in range(3):
        zoom(n)
        for j,t in enumerate(times):
            p,c=sheet(1920.,1080.,.333333333)
            c.translate(960.,540.)
            if t<35.95:grid.setup(c,t)
            else:reprise.reprise(c,t)
            board.paste(Image.fromarray(pixels(p)).resize((w,h),Image.Resampling.LANCZOS),(n*(w+4),j*(h+4)))
    board.save(D/'cache/seats.png');print(round(time.monotonic()-now,3),flush=True)
if __name__=='__main__':look()
