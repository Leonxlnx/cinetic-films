"""A secondary, model-assisted timing check. Leave the primary direct matches intact.

The only inferred parameter is a single gain for the full program. There is no
delay fitting, cue-specific gain, effects stem or reference-to-encoded alignment.
A second search for every take in a fixed music-only passage checks specificity.
"""
from common import *
import listening,music
from render import digest

# No field recordings overlap the interval [27s,30s). Its middle is also the
# negative control section for every take, before the water contacts enter.
CALIBRATION=(1620,1800)
CONTROL=1710
SPF=800

def power_db(buf):
    return round(float(10*np.log10(1e-14+np.mean(buf.astype(np.float64)**2))),3)
def summary(records):
    return {k:sum(r['evidence']==k for r in records) for k in ('match','weak','ambiguous')}
def analyze(path,dest=None):
    guard.budget(H,11)
    encoded=listening.read_audio(path)
    heard=encoded[:music.FILM]
    bed=music.score(0)
    assert heard.shape==bed.shape==(music.FILM,2)
    a,b=[f*SPF for f in CALIBRATION]
    x=bed[a:b].astype('float64')
    y=heard[a:b].astype('float64')
    gain=float(np.sum(x*y)/np.sum(x*x))
    residual=heard-bed*gain
    rows=[]
    controls=[]
    for cue in listening.CUES:
        raw,idx=cue.isolated()
        event=listening.find_hit(residual,raw,cue.frame/60,idx/music.SR)
        negative=listening.find_hit(residual,raw,CONTROL/60,idx/music.SR)
        rows.append(dict(frame=cue.frame,action=cue.action,**event))
        controls.append(dict(take=cue.action,**negative))
    clear=[r for r in rows if r['evidence']=='match']
    largest=max([abs(r['delay_ms']) for r in clear],default=None)
    natural=music.SR//10
    note={
        'kind':'Secondary model-assisted diagnostic. The direct AAC tests in matches.json and music-matches.json stand separately.',
        'source_sha256':digest(path),
        'method':'Subtract the independent 45-second music edit at one gain. Search each edited field recording again over +/-85 ms. No timing correction or field-recording stem.',
        'calibration_frames_half_open':list(CALIBRATION),
        'control_frame':CONTROL,
        'fitted_gain':round(gain,9),
        'quiet_calibration_residual_rms_dbfs':power_db(residual[a:b]),
        'encoded_program_rms_dbfs':power_db(heard),
        'residual_rms_dbfs':power_db(residual),
        'last_100_ms_rms_dbfs':power_db(heard[-natural:]),
        'reading_counts':summary(rows),
        'largest_clear_absolute_delay_ms':largest,
        'negative_control_counts':summary(controls),
        'readings':rows,
        'control_readings':controls,
    }
    print('Secondary diagnostic',summary(rows),'clean passage',summary(controls),'largest absolute clear delay',largest,flush=True)
    if dest is not None:Path(dest).write_text(json.dumps(note,indent=2,ensure_ascii=False),encoding='utf-8')
    return note
if __name__=='__main__':
    source=H/sys.argv[1]
    result=analyze(source,H/'review'/(source.stem+'-secondary.json'))
    for row in result['readings']:
        print(row['frame'],row['delay_ms'],row['correlation'],row['evidence'])
