"""A header-only recovery for the first proof. Retain the original media bytes.

The initial filter converted full BGRA to limited 709 YUV. FFmpeg marked
both transfer and primaries as unspecified. Repackage with explicit color
attributes, compare the two packet streams and run all the usual checks.
"""
from build import *
import inspect_film as viewer

def compressed(path):
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','1','-i',path,
         '-map','0:v:0','-map','0:a:0','-c','copy','-f','streamhash','-hash','sha256','-']
    return qrun(cmd,stdout=sp.PIPE).stdout.decode('ascii').strip().splitlines()
def recover():
    source=PROOF.temporary
    tmp=D/'media'/'relay.attributes.mp4'
    v=inspect(source)['streams'][0]
    assert v['color_space']=='bt709' and v['color_range']=='tv' and v['pix_fmt']=='yuv420p'
    before=compressed(source)
    mode='h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0'
    cmd=['ffmpeg','-nostdin','-hide_banner','-v','error','-y','-threads','1','-i',source,
         '-map','0:v:0','-map','0:a:0','-c','copy','-bsf:v',mode,'-video_track_timescale','60000',
         '-color_trc:v','bt709','-color_primaries:v','bt709','-colorspace:v','bt709',
         '-color_range:v','tv','-movflags','+faststart+write_colr',tmp]
    qrun(cmd)
    after=compressed(tmp)
    print('Copied packet hashes',before,after,'unchanged',before==after,flush=True)
    assert before==after
    result=timing(PROOF,tmp)
    print('Header check',viewer.mp4_headers(tmp),flush=True)
    result['format']['filename']=PROOF.path.name
    data=dict(plan=asdict(PROOF),start='2026-12-13T06:21:02+00:00',finish=utc(),
              bytes=tmp.stat().st_size,sha256=hash_file(tmp),inputs=sources(),
              picture_filter=RANGE_FILTER.split(',setparams')[0],info=result,
              repair=dict(before=before,after=after,codec_attributes=mode,first_file=hash_file(source)))
    save_log(D/'proof/relay-encode.json',data)
    tmp.replace(PROOF.path)
if __name__=='__main__':
    if not PROOF.path.is_file():recover()
    viewer.check_movie(PROOF)
    run(['alternate','preview'])
