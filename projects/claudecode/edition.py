"""Lock the film's picture and score on one editorial clock. No video encoder."""
from delivery import *
from packetcheck import digest,sound_id
from clocking import position_at,LENGTH,BEAT,stamp
from story import GALLERY
from files import BEFORE,AFTER,ADDED,DELETED,COUNTS,PLAYER,TESTS
from bounds import CASE,CASE_TIMES
from replay import FIRST,PUNCH,DOWN,UP,AGAIN,RETURN,CHORD,QUIET
import importlib.metadata
import platform

SOURCES=['music/miami-spice.mp3','music/miami-spice.html','web/asterisk.svg',
    'art/geist.ttf','art/geistmono.ttf','art/geist-ofl.txt','art/geistmono-ofl.txt']
for item in ('0785.ogg','1106.mp3','1726.ogg','1742.mp3','1800.mp3','2668.mp3','2843.mp3'):
    SOURCES.extend(['foley/'+item,'foley/'+item.split('.')[0]+'.html'])
PRODUCT=['wave/'+x for x in ('index.html','player.js','style.css','package.json','waveform.js',
    'waveform.before.js','waveform.test.js','record.json','sample.wav')]
SCORE=['music.wav','effects.wav','mix.wav',ENCODED_SCORE.as_posix(),'test/hits.npz']
EDITORIAL=['credits.md','public.txt','cues.json','edit.json','details.json','test/letters.npz','test/letters.json']

def secure(paths):
    table={}
    for name in paths:
        path=ROOT/name
        assert path.is_file() and path.resolve().is_relative_to(ROOT),name
        table[name]=dict(bytes=path.stat().st_size,sha256=digest(path))
    return table

def tools():
    packages=('moderngl','glcontext','numpy','scipy','Pillow','skia-python',
              'soundfile','pyloudnorm','requests','psutil')
    versions={name:importlib.metadata.version(name) for name in packages}
    versions['python']=platform.python_version()
    for executable in ('node','ffmpeg','ffprobe'):
        flag='--version' if executable=='node' else '-version'
        version=subprocess.run([executable,flag],capture_output=True,check=True)
        versions[executable]=version.stdout.splitlines()[0].decode('utf8','replace')
    return versions

def proof():
    plan=readjson('edit.json')
    lines=[(r['line'],r['readable'],r['read_until']) for r in plan if 'line' in r]
    markers=readjson('test/letters.json')
    assert lines==[(r['line'],r['readable'],r['read_until']) for r in markers['rows']]
    assert sum(stop-start for text,start,stop in lines)==markers['positions']
    assert lines[-1][1]==QUIET and lines[-1][2]==FRAMES
    assert len(plan)==37 and len(lines)==9
    assert not readjson('test/plan-review.json')['questions']
    optical=readjson('test/readings-release.json')
    assert not optical['simultaneous']
    assert not [r for r in optical['lines'] if r['missing'] or r['check']]
    assert len(readjson('details.json'))==15
    timecodes=[dict(start=r['frame'],type=r['kind'],intent=r['label'],focus=r['sample']) for r in plan]
    return dict(phrases=lines,readable=markers['positions'],all_beats=timecodes,
        rest_frames=FRAMES-QUIET,poster=POSTER,landmark=PALM,gallery=GALLERY)

def receipt():
    assert len(BEFORE)==17 and len(AFTER)==44 and len(PLAYER)==182
    assert len(BEFORE)+ADDED-DELETED==len(AFTER)
    assert BEFORE[11].strip()==AFTER[15].strip()
    assert AFTER[16].strip()=='if (dragging) player.seek(x)'
    tests=[line for line in TESTS if line.startswith('test("')]
    assert len(tests)==len(CASE)==3 and all(name in tests[j] for j,name in enumerate(CASE))
    direct=readjson('test/event-receipt.json')
    signed=readjson('wave/record.json')
    assert len(signed['peaks'])==len(signed['tone'])==320
    assert direct['maximum_delta_ms']<.01 and direct['sample_rate']==SR
    return dict(player_lines=len(PLAYER),before=len(BEFORE),after=len(AFTER),change=COUNTS,
        call=AFTER[16].strip(),tests=list(zip(CASE_TIMES,CASE)),player_events=len(direct['simulated_events']),
        largest_ms=direct['maximum_delta_ms'],signed_columns=len(signed['peaks']))

def music():
    captions=readjson('cues.json')
    indices={r['frame'] for r in captions}
    direct=readjson('test/sound-only-matches.json')
    assert captions==[dict(frame=r['frame'],action=r['action']) for r in direct]
    assert all(r['evidence']=='match' for r in direct)
    mix=readjson('test/sound-only-sound.json')
    assert mix['packet_digest']==sound_id(ENCODED_SCORE)
    assert mix['timed_samples']==SAMPLES and mix['stems']['max_integer_error']==0
    heard=readjson('test/monitor-heard.json')
    assert heard['all_same_pickup']
    assert min(r['rho'] for r in heard['vocal_band'])>.9
    points=[]
    for f in (FIRST,PUNCH,2063,DOWN,2127,UP,RETURN,AGAIN):
        points.append(dict(frame=f,sample=f*SPF,player=stamp(position_at(f)*BEAT*LENGTH),has_attack=f in indices))
    assert {FIRST,2063,DOWN,UP,AGAIN,CHORD}.issubset(indices)
    return dict(cues=len(captions),matches=len(direct),aac=mix['packet_digest'],levels=[mix['integrated'],mix['peak']],
        pickup=heard['vocal_band'],demo=points,release=UP,chord=CHORD)

def lock():
    budget()
    editorial()
    report=dict(name=title(),utc=now(),picture=proof(),facts=receipt(),music=music(),
                environment=tools(),sources=secure(SOURCES),player=secure(PRODUCT),
                soundtrack=secure(SCORE),paper=secure(EDITORIAL))
    exportjson('test/edit-lock.json',report)
    print(report['facts'])
    print(report['environment'])
    print('Sound',report['music']['levels'],report['music']['aac'])
    print('Spot positions',report['music']['demo'])
    print('Lock',digest('test/edit-lock.json'))
    budget()
if __name__=='__main__':lock()
