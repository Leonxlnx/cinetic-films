"""Compare two treatments of the same active middle passage at frame rate."""
from render import *
import listening,picture,basin
from strips import sheet
def main():
    guard.budget(H,11)
    basin.bake()
    for v in (0,1):
        a=[731,738,742,746,747,750,753,756,759,762,766,769,772,775,778,783,811,846,872,886,895,899,900,906,912,918,923,926,928,947,955,956]
        sheet(picture.scene,a,f'insert-{v}',4,400,version=v)
    listening.output('mix-insert',quick=True)
    for v in (0,1):
        out=H/'review'/f'insert-{v}.mp4'
        render('film',out,Budget(832,'proof',v),709,979,H/'review/mix-insert.wav')
        print(listening.compare(out,709),flush=True)
    import trace_layers
    trace_layers.trace([419,422,481,733,749,760,789,835,933,1116,1216,1833,1918,2372,2592],'orig')
    import recap
    print(recap.compare_music(listening.read_audio(H/'review/v1.mp4'),H/'review/v1-music-matches.json'),flush=True)
if __name__=='__main__':main()
