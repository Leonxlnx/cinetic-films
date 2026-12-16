"""The demonstrated four-bar pattern returns when both circles play.
The backing recording stays uncut and at its recorded speed. All points here
are in the quarter-note clock of clockwork.py, all gain values in dB.
"""
from clockwork import *

# Two fader passes beside the original arrangement. The variations only
# affect beats 55.46 through 72, immediately before the cut to the skin.
BALANCE={
    'A':(),
    'B':((55.46,0.),(55.94,-4.4),(58.11,-4.8),(60.,-3.85),(62.16,-3.85),
         (64.,-4.1),(66.37,-4.75),(68.,-2.42),(70.63,-1.7),(71.25,-1.1),(72.,0.)),
    'C':((55.46,0.),(55.94,-7.3),(58.1,-7.),(58.86,-8.5),(59.34,-8.5),
         (60.,-5.8),(62.2,-6.7),(62.84,-7.8),(63.4,-7.8),(64.,-6.63),
         (66.37,-6.5),(66.94,-7.7),(67.35,-7.7),(68.,-4.5),
         (70.5,-4.),(71.21,-4.),(72.,0.))
}
def line(beat,values):
    if beat<=values[0][0]:return values[0][1]
    for (a,x),(b,y) in zip(values,values[1:]):
        if beat<=b:return mix(x,y,(beat-a)/(b-a))
    return values[-1][1]
def backing(original,version):
    changes=BALANCE[version]
    if not changes:return original
    points=sorted(set(x for x,_ in original+list(changes)))
    return [(x,round(line(x,original)+line(x,changes),5)) for x in points]

def support(track,version):
    if version=='A':return
    # The seven-step side stick already plays in all three arrangements.
    # Restore the other three voices under the close mechanical sounds.
    for event in score():
        b=event.beat
        i,j=event.row,event.column
        if i==1 or not 56.<=b<72.:continue
        row=f'row {i+1}, step {j+1}, repeat {event.roll+1}'
        if i==0:
            level=-16.6 if version=='B' else -14.4
            track.add(b,'Closed Hat (medium)',level,.185,pan=(j/15.-.5)*.49,
                      rate=.94,reference=.0015,fadeout=.057,wet=.14,tag=row)
        elif i==3:
            level=-7.65 if version=='B' else -5.15
            # A shorter release keeps the syncopation clear where a music
            # kick lands a sixteenth before the corresponding programmed one.
            track.add(b,'Kick (hard)',level,.298,rate=.793,reference=.0052,
                      fadeout=.071,bass=37.,wet=.17,tag=row)
        else:
            soft_hit=event.v<77
            tip='soft' if soft_hit else 'hard'
            level=(-12.67 if version=='B' else -10.47)+20.*log10(event.v/111.)
            ear=(j/15.-.5)*.49
            rate=.888
            length=.263
            room=.17
            if soft_hit:level+=1.34
            if j==12:
                k=event.roll
                ear=(k-1.5)*.292
                rate=(.891,.955,.934,.898)[k]
                level+=(-.14,-1.6,-.61,-.95)[k]
                length=(.028,.028,.029,.382)[k]
                room=.38 if k==3 else .13
            track.add(b,f'Snare 13 ({tip})',level,length,rate=rate,pan=ear,
                      wet=room,reference=.0075,fadeout=min(.057,length*.36),tag=row)

