"""Full scored proof with native cadence and shortened shutter integration."""
from render import *
import listening,recap,picture,trace_layers
from strips import sheet
def main():
    guard.budget(H,11)
    prefix='v2'
    listening.waveform_data()
    mixed=listening.output('mix',quick=False)
    print('PCM',listening.loud(mixed),flush=True)
    recap.sheet()
    frames=[29,100,217,248,303,352,422,481,518,564,615,626,632,639,641,642,675,732,744,747,756,759,768,774,776,779,783,846,867,891,899,900,914,928,956,1125]
    sheet(picture.scene,frames,'v2-checks',4,400)
    trace_layers.trace([419,422,481,733,749,760,789,835,933,1116,1216,1833,1918,2372,2592],'faster')
    out=H/'review'/f'{prefix}.mp4'
    render('film',out,Budget(960,'proof',0),0,2700,H/'review/mix.wav')
    recap.evidence(out,H/'review','v2-')
    print('AAC',listening.loud(listening.read_audio(out)),flush=True)
    import playback_check
    playback_check.analyze(out,prefix)
if __name__=='__main__':main()
