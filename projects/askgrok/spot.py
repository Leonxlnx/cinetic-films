from score_read import *
def candidate(stem,label,source,span=11.,lead=.016):
    info=sf.info(AUDIO/(stem+'.mp3'))
    a=source-lead
    z,sr=sf.read(AUDIO/(stem+'.mp3'),start=round(a*info.samplerate),
                 frames=round(span*info.samplerate),dtype='float32')
    if sr!=R:
        import math
        m=math.gcd(R,sr)
        z=signal.resample_poly(z,R//m,sr//m,axis=0)
    z=z[:round(span*R)]
    z[-26880:]*=np.hanning(53760)[26880:,None]
    listen(z,span=span,path=AUD/(label+'.wav'))
if __name__=='__main__':
    guard.budget(P,10)
    candidate('black-light','dark',82.754)
    candidate('apricity','light',74.256)
