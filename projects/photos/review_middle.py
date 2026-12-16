from reel import board_frames, stills
import music,cinema,optics
from optics import *
import time,dawn
def main():
    board_frames(music,[
        922,945,964,981,997,1021,1047,1065,1088,1101,1129,1154,1169,1174,1183,1204,
        1222,1251,1284,1305,1328,1366,1385,1406,1414,1439,1481,1498,1513,1546,1596,1612,
        1631,1644,1661,1677,1688,1696,1707,1718,1733,1742
    ],'middle',416,3,True)
    optics.PRELIGHT=False
    import profile_camera
    profile_camera.run()
    stills(music,[981,1154,1284,1478,1567,1667,1726],'middle',1920,False)
    p=Camera(1920)
    t0=time.perf_counter()
    for f in (802,840,884):
        cinema.scene(p,f)
        print(f,'native',round((time.perf_counter()-t0)*1000,1),'ms',flush=True)
        p.save(ROOT/'proof'/f'orbiter-{f}.jpg')
        t0=time.perf_counter()
if __name__=='__main__':main()

