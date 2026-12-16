"""Export just the original four-row demo to a type-0 Standard MIDI File.
No music-bed notes, recording data or stock audio are embedded.
"""
import struct
from pathlib import Path
from clockwork import *
PPQ=960
def variable(val):
    assert val>=0
    data=[val&127]
    while val>=128:
        val>>=7
        data.insert(0,128|(val&127))
    return bytes(data)
def file():
    mpqn=round(60000000/BPM)
    title=b'One hit. - 7 against 16'
    body=b'\0\xff\x03'+variable(len(title))+title
    body+=b'\x00\xff\x51\x03'+mpqn.to_bytes(3,'big')+b'\0\xff\x58\x04\x04\x02\x18\x08'
    hits=[]
    # One 4-bar clip once the repeat, velocities and 7-step side stick are set.
    for q in score():
        if 56.<=q.beat<72.:
            tick=round(PPQ*(q.beat-56.))
            pitch=(42,37,38,36)[q.row]
            hits.append((tick,bytes([0x99,pitch,q.v])))
            length=40 if repeat(q.beat,q.row,q.column)>1 else 140
            hits.append((tick+length,bytes([0x89,pitch,0])))
    t0=0
    for t,message in sorted(hits):
        body+=variable(t-t0)+message
        t0=t
    body+=variable(16*PPQ-t0)+b'\xff\x2f\x00'
    return b'MThd'+struct.pack('>IHHH',6,0,1,PPQ)+b'MTrk'+struct.pack('>I',len(body))+body
if __name__=='__main__':
    dest=Path(__file__).parent/'One-hit.mid'
    dest.write_bytes(file())
    print(dest,len(file()))

