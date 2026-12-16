"""Editorial markers and sample-level sync checks for the One hit. timeline.
Generate after mix.py. Rows in contacts.json can be read by cinetic-studio.
"""
from pathlib import Path
import json
from sync import *

ROOT=Path(__file__).resolve().parent
def markers():
    marks=[
      (0.,'The felt tip drops'),
      (INTRO,'The head flexes under the first hit'),
      (2.139,'One hit. and the Ableton Live 13 identity'),
      (4.,'The mallet becomes the Create Clip chooser'),
      (CREATE,'Create a Step Sequencer clip'),
      (LAUNCH,'Start the four-bar drum pattern'),
      (TRIM[0],'Shorten the Side Stick row'),
      (TRIM[1],'Seven steps against sixteen'),
      (BED,'The backing track enters'),
      (24.,'The grid lifts from the editor'),
      (28.,'The backing track returns on the first key'),
      (32.,'Two rows cycle independently'),
      (36.,'The keys settle into the editor'),
      (VEL[0],'Lower the first snare velocity'),
      (41.,'Play the softer snare'),
      (REPEAT_TAB,'Select Repeat'),
      (REPEAT[0],'Subdivide the second snare'),
      (REPEAT[1],'Hold on four subdivisions'),
      (52.,'The four subdivisions take physical form'),
      (53.,'First black key presses down'),
      (56.,'All four voices play as the keys encircle the skin'),
      (60.,'Reveal both rings'),
      (64.,'Follow a moving mechanical switch'),
      (68.,'Read the two cycles from seven and sixteen blocks'),
      (72.,'The two cycles meet on the downbeat'),
      (76.,'Cut into the impulse'),
      (78.,'A view inside the grains'),
      (80.,'Last compression before release'),
      (83.,'The grains form seven lobes'),
      (85.75,'The seven give way to sixteen'),
      (88.,'The drum is seen from above'),
      (89.,'The camera follows a group of airborne grains'),
      (90.,'The cloud sorts into eight bars'),
      (91.56,'The full powder mark comes into view'),
      (92.,'Match the particles to the vector mark'),
      (93.17,'The mark reaches the title'),
      (94.19,'Live 13 and Step Sequencer'),
      ((FRAMES-1)/(FPS*T),'Last frame')
    ]
    for b,i,j,v in ACTIVATE:
        marks.append((b,f'Draw {NAMES[i]} on step {j+1}'))
    for b in (47.,51.,55.,59.,63.,67.,71.):
        for j in range(4):marks.append((b+.0625*j,f'Snare repeat {j+1} of 4'))
    return [dict(frame=round(b*T*FPS),action=label,seconds=round(b*T,6),beat=round(b,5))
            for b,label in sorted(marks)]
def check():
    recipe=json.loads((ROOT/'cues.json').read_text(encoding='utf8'))
    rate=recipe['rate'];fps=recipe['fps']
    assert rate==48000 and fps==FPS
    assert recipe['frames']==FRAMES
    audio=recipe['cues']
    notes=[c for c in audio if c['role'].startswith('row ')]
    for role,section,n in [('trim detent',TRIM,9),('repeat selector',REPEAT,3)]:
        expected=[round(b,5) for b in detents(section,n)]
        placed=[c['beat'] for c in audio if c['role']==role]
        assert expected==placed
    frames=(b*T*fps for b in flicks())
    clicks=[c for c in audio if c['role']=='pointer down']
    assert sorted(round(f) for f in frames)==[c['frame'] for c in clicks]
    expected=set()
    complete_cycle=recipe.get('arrangement','A') in ('B','C')
    for q in score():
        if q.beat>=76.:continue
        if not (complete_cycle and 56.<=q.beat<72.):
            if q.row==3 and q.beat>=24.:continue
            if q.row==0 and q.beat>=36.:continue
            if q.row==2 and q.beat>=56.:continue
        expected.add((q.beat,f'row {q.row+1}, step {q.column+1}, repeat {q.roll+1}'))
    assert len(notes)==len(expected)
    assert expected=={(c['beat'],c['role']) for c in notes}
    if complete_cycle:
        played=[c for c in notes if 56.<=c['beat']<72.]
        desired=[q for q in score() if 56.<=q.beat<72.]
        assert len(played)==len(desired)==71
        for voice in range(4):
            part=[c for c in played if c['role'].startswith(f'row {voice+1},')]
            written=[q for q in desired if q.row==voice]
            assert [c['beat'] for c in part]==[q.beat for q in written]
            for cue,q in zip(part,written):
                strength='hard' if q.v>107 else ('medium' if q.v>78 else 'soft')
                assert cue['source'].endswith(f'({strength})')
    felt=[c for c in audio if c['role']=='felt contact']
    assert [c['beat'] for c in felt]==[b for b in actuations() if 56.<=b<68. or 72.<=b<80.69]
    presses=[c for c in audio if c['role']=='four presses']
    assert [c['beat'] for c in presses]==[55.+.0625*k for k in range(4)]
    offsets=[]
    for c in clicks+notes+felt+presses:
        peak=c['start_sample']+rate*(c['reference']-c['source_offset'])/c['speed']
        e=peak/rate-c['beat']*T
        assert abs(e)<=.501/rate+1e-8
        delta=1000.*(peak/rate-c['frame']/fps)
        assert abs(delta)<500./fps+.031
        offsets.append(delta)
    bars=tuple(q for q in score() if 56.<=q.beat<72.)
    assert all(playhead(q.beat,q.row)==q.column for q in bars)
    assert all(len([q for q in bars if q.beat>=b and q.beat<b+.25 and q.row==2 and q.column==12])==4 for b in [59.,63.,67.,71.])
    print(f'{len(notes)} programmed hits, {len(clicks)} clicks, {len(felt)} mallet and {len(presses)} spring contacts')
    print(f'Planned contact relative to nearest 60 fps frame {min(offsets):+.3f} ms through {max(offsets):+.3f} ms')
    print(f'{len(bars)} note starts in four-bar MIDI')
    print('These checks test the placement of cue references. The decoded master requires separate review.')
if __name__=='__main__':
    check()
    (ROOT/'contacts.json').write_text(json.dumps(markers(),indent=2),encoding='utf8')

