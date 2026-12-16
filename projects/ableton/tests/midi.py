"""Read the exported Standard MIDI file independently of its writer."""
from pathlib import Path
import sys,struct,io
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from clockwork import *

def number(f):
    n=0
    for _ in range(4):
        k=f.read(1)[0]
        n=n*128+(k&127)
        if not k&128:return n
    raise ValueError('bad MIDI delta')

def read(path):
    f=io.BytesIO(path.read_bytes())
    header,length,form,tracks,ppq=struct.unpack('>4sIHHH',f.read(14))
    assert (header,length,form,tracks,ppq)==(b'MThd',6,0,1,960)
    name,size=struct.unpack('>4sI',f.read(8))
    assert name==b'MTrk' and size==len(f.getvalue())-f.tell()
    active={}
    played=[]
    tick=0
    meta={}
    while f.tell()<len(f.getvalue()):
        tick+=number(f)
        op=f.read(1)[0]
        if op==0xff:
            tag=f.read(1)[0]
            meta[tag]=f.read(number(f))
            if tag==47:break
            continue
        note,velocity=f.read(2)
        if op==0x99:
            assert note not in active
            active[note]=tick
            played.append((tick,note,velocity))
        elif op==0x89:
            delta=tick-active.pop(note)
            assert delta in (40,140)
        else:raise ValueError('unexpected MIDI event')
    assert not active and tick==16*ppq and not f.read(1)
    assert meta[47]==b'' and meta[88][:2]==bytes((4,2))
    assert abs(60_000_000/int.from_bytes(meta[81],'big')-BPM)<.001
    desired=[(round((q.beat-56.)*ppq),(42,37,38,36)[q.row],q.v) for q in score() if 56.<=q.beat<72.]
    assert played==sorted(desired)
    for beat in (3,7,11,15):
        roll=[i-beat*ppq for i,n,v in played if n==38 and beat*ppq<=i<(beat+.25)*ppq]
        assert roll==[0,60,120,180]
    print(meta.get(3,b'').decode(),len(played),'notes, four bars, four four-stroke rolls verified.')
    return played
if __name__=='__main__':read(Path(__file__).resolve().parents[1]/'One-hit.mid')
