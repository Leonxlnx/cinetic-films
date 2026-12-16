"""Film time in sixty real frame positions per second."""
FPS=60
TEMPO=166
BEAT=60./TEMPO
BAR=4*BEAT
DOWN=.05
SOURCE=24.240
def time_at(i,meas=0): return DOWN+i*BAR+meas*BEAT
def frame_at(i,meas=0): return round(time_at(i,meas)*FPS)
def src(i):return SOURCE+i*BAR
STOP=frame_at(22)
PLAY=frame_at(23)
LETTER=frame_at(29)
STILL=2603
if __name__=='__main__':
    for i in range(31):print(f'{i:3} {src(i):6.3f} {time_at(i):6.3f}',*[frame_at(i,j) for j in [0,1,1.75,2,2.5,3]])
