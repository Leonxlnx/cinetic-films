"""Audit a finished local package, using the supplied source and its AAC."""
from machine import *
import monitor,listen_back,guide
from media import *
from studio import require_gate
def check(plan):
    require_gate()
    guide.commit()
    print(heartbeat(),'Testing decoded package',plan.file,flush=True)
    path=plan.output
    clip=clip_info(path,plan.width,plan.count,audio=True)
    p=plan.root/'package.json'
    meta=json.loads(p.read_text(encoding='utf-8'))
    assert meta['sha256']==file_sha(path)
    report=dict(file=plan.file,sha256=meta['sha256'],bytes=meta['bytes'],
             width=plan.width,height=plan.height,positions=plan.count,
             duration_s=plan.count/60,video_start_s=float(clip['video']['start_time']),
             audio_start_s=float(clip['audio']['start_time']),video_rate=clip['video']['avg_frame_rate'],
             stereo_rate=clip['audio']['sample_rate'],audio_bitrate=int(clip['audio']['bit_rate']),
             presentation=meta['presentation'])
    report['sound']=listen_back.assess(path,plan)
    report['picture']=monitor.decoded_sheet(path,plan)
    if plan.key=='master':
        report['master']=monitor.native(path,plan)
        jsonfile(P/'verification.json',report)
    jsonfile(plan.root/'inspection.json',report)
    print(heartbeat(),'Completed decoded verification',plan.file,'SHA-256',meta['sha256'],flush=True)
    return report
if __name__=="__main__":
    from build import PLANS
    check(PLANS[sys.argv[1]])
