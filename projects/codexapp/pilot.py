"""Still color calibration, source validation and score checks. Never encode a movie."""
from media import *
import numpy as np
from gate import FORMATS, aperture, rotation, schedule
import sys
import argparse
def still(cmd,buffer):
    p=subprocess.run(cmd,input=buffer,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=H)
    if p.returncode:raise RuntimeError(p.stderr.decode('utf8','replace')[-1250:])
    return p.stdout
def verify_single():
    """Pass one static PPM through the export filters. This is a color chart only."""
    from media import video_flags,FFMPEG
    colors=np.array([[0,0,0],[255,255,255],[255,0,0],[0,255,0],[0,0,255],
        [47,135,251],[46,77,239],[224,231,247],[21,25,50],[148,189,238]],dtype='u1')
    swatch=np.tile(np.repeat(colors,32,axis=0)[None,:,:],(32,1,1))
    w,h=swatch.shape[1],swatch.shape[0]
    ppm=('P6\n%d %d\n255\n'%(w,h)).encode('ascii')+swatch.tobytes()
    common=FFMPEG+['-xerror','-f','image2pipe','-c:v','ppm','-i','pipe:0']
    end=['-threads:v','1','-frames:v','1','-f','rawvideo','pipe:1']
    raw=still(common+['-vf',video_flags(1920)[1],'-pix_fmt','yuv420p']+end,ppm)
    assert len(raw)==w*h*3//2
    y=np.frombuffer(raw[:w*h],'u1').reshape(h,w)
    u,v=np.frombuffer(raw[w*h:],'u1').reshape(2,h//2,w//2)
    actual=np.stack([y[h//2,16::32],u[h//4,8::16],v[h//4,8::16]],axis=1).astype('f4')
    rgb=colors.astype('f4')/255.
    R,G,B=rgb.T
    Y=R*.2126+G*.7152+B*.0722
    ref=np.stack([16.+219.*Y,128.+224.*(B-Y)/1.8556,128.+224.*(R-Y)/1.5748],axis=1)
    error=float(abs(actual-ref).max())
    stats=V/'chart-cadence.txt'
    expr='scale=in_range=tv:out_range=full:in_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=rgb24'
    graph=(f'[0:v]split=2[s][p];'
        f'[s]scale=320:180:flags=area,signalstats,metadata=mode=print:file={here(stats)},nullsink;'
        f"[p]select='eq(n,0)',{expr}[plates]")
    out=still(FFMPEG+['-xerror','-f','rawvideo','-s:v',f'{w}x{h}','-pix_fmt','yuv420p','-framerate','60','-i','pipe:0',
                      '-filter_complex',graph,'-map','[plates]','-fps_mode','passthrough',
                      '-c:v','rawvideo','-pix_fmt','rgb24']+end,raw)
    seen=np.frombuffer(out,'u1').reshape(h,w,3)[h//2,16::32,:]
    diff=seen.astype('i4')-colors
    chroma=int(abs(diff).max())
    print('static chart worst encoded code value',round(error,3),'round trip',chroma,flush=True)
    metadata=stats.read_text('utf8')
    assert metadata.startswith('frame:0') and 'lavfi.signalstats.YDIF='in metadata
    save(V/'chart.json',dict(rgb=colors.tolist(),bt709=ref.tolist(),actual=actual.tolist(),
            error=error,recoded=seen.tolist(),deltas=diff.tolist()))
    assert error<1.6 and chroma<=4
def validate_schedule():
    for quality in FORMATS.values():
        idx=[schedule(f,quality) for f in range(2700)]
        count=0
        for f,one in enumerate(idx):
            ts=[i[0]*60. for i in one]
            assert min(ts)>=0 and max(ts)<2700 and abs(np.mean(ts)-f)<1.e-6
            assert abs(sum(i[1] for i in one)-1.)<1.e-7
            assert min([i[1] for i in one])>0.
            count+=len(one)
        print(quality.label,count,'continuous exposures on 2700 distinct positions')
    validate_stems()
    print('additive stems verified')
    print('public metadata',len(public()),'characters')
    print('tracked files',len(dependencies()))
    report,data=ffinfo(CACHE/'aac-trial.m4a')
    i=report['streams'][0]
    print('AAC packet check',i['sample_rate'],len(data),data[0]['pts'],data[-1]['pts']+data[-1]['duration'])
    assert data[-1]['pts']+data[-1]['duration']==2160000
    assert all(p['pts']==q['pts']+q['duration'] for p,q in zip(data[1:],data[:-1]))
if __name__=='__main__':
    validate_schedule()
    verify_single()
