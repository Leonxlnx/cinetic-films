"""Look at the same editorial decisions on the decoded print and the plan."""
from delivery import *
from packetcheck import digest
from scoreboard import Page
import numpy as np

def summary(name):
    budget()
    stock=BY_NAME[name]
    assert stock.complete
    source=readjson('test/edit-lock.json')
    report=readjson('test/'+name+'-verified.json')
    picture=report['picture']
    screen=picture['display']
    timeline=picture['motion']
    sound=report['sound']
    playing=sound['waveform']
    color=report['transport']
    read=picture['readings']
    ruler=picture['ruler']
    grade=timeline['comparison']
    assert color['sha256']==digest(stock.output)
    assert source['music']['aac']==sound['packet_digest']==color['clock']['aac_sha256']
    assert sound['timed_samples']==SAMPLES and picture['count']==FRAMES
    assert sound['count']==len(readjson('cues.json'))
    assert color['clock']['presentation_step']==VIDEO_TICK
    assert read['recorded']==source['picture']['readable']
    labels=[(x['line'],x['first'],x['last']+1) for x in read['rows']]
    assert labels==[tuple(x) for x in source['picture']['phrases']]
    assert [r['frame'] for r in playing['landmarks']]==[2063,2295]
    checks=[]
    for block in (source['paper'],source['player'],source['soundtrack']):
        for item,record in block.items():
            if digest(item)!=record['sha256']:checks.append(item)
    assert not checks,checks
    # Compare the plate holds strictly at the source. Separately report
    # picture-code changes introduced solely by the inter-frame codec.
    with np.load('test/'+name+'-source.npz') as data:
        checksum=data['crc']
        end_hold=len(np.unique(checksum[STILL:]))
    with np.load('test/'+name+'-decode.npz') as data:
        retained=len(np.unique(data['crc'][STILL:]))
    assert end_hold==1
    safety=[screen['individual'][str(f)] for f in (STILL,FRAMES-1)]
    required=[item['fraction'] for item in safety]
    motion=dict(active=grade['active_positions'],drift=grade['offsets'],
        average_error_y=grade['mean_luma_error'],score=grade['psnr'],
        sustained_frames=FRAMES-STILL,source_images=end_hold,codec_variants=retained,
        maximum_still_step_y=grade['still_max_deviation'],
        mean_still_delta_y=grade['still_mean_deviation'],centres=required,
        hard=timeline['largest_changes'][:8],reversals=timeline['quick_reversals'])
    touch=dict(count=ruler['total'],identified=ruler['read'],ambiguous=ruler['inspect'],
        median_ms_along_source=ruler.get('median_ms'),
        maximum_ms_along_source=ruler.get('maximum_ms'),
        worst_audio_difference_ms=playing['measured_deviation_ms'],
        both=playing['all_same_pickup'],
        landmarks=[[row['frame'],row['heard_stamp'],row['rho'],row.get('acoustic_minus_visual_ms')]
                   for row in playing['vocal_band']])
    text=dict(located=read['recorded'],query=read['inspect'],
        troublesome=[r for r in read['rows'] if r['inspect']],
        minimum_median_ink=min(r['least_ink'] for r in read['rows']),
        minimum_thin_ink=min(r['least_thin'] for r in read['rows']))
    track=dict(samples=sound['timed_samples'],loudness=sound['integrated'],peak=sound['peak'],
        matches=sound['matched'],worst_ms=sound['max_abs_event_ms'],quiet=sound['last_50ms'])
    media=dict(movie=stock.path,bytes=color['bytes'],sha256=color['sha256'],
        first_pts=color['clock']['first_pts'],last_pts=color['clock']['last_pts'],
        packets=color['clock']['audio_packets'],identity=color['clock']['aac_payload_unchanged'],
        fps=color['video']['avg_frame_rate'],size=[stock.w,stock.h],level=color['video']['level'],
        colour=color['container']['video'][0]['cicp'])
    if stock.hero:
        media['poster']=screen['individual']['poster']
        assert media['poster']['sha256']==digest('poster.jpg')
        assert readjson('test/final-matches.json')==readjson('matches.json')
    Page().make(name)
    final=dict(media=media,motion=motion,text=text,touch=touch,music=track)
    exportjson('test/'+stock.name+'-screened.json',final)
    for section,value in final.items():print(section,value)
    budget()

if __name__=='__main__':summary(sys.argv[1])
