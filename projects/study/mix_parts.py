"""Print the six score parts at the same levels and offsets as the finished film."""
from pathlib import Path
from argparse import ArgumentParser
import sys
import master
from contacts import RATE,plan,lay,common_gain,db
import numpy as np
import soundfile as sf

# Match the editorial roles in Why five? rather than the original files.
# In particular, ticks in the ruler and axles belong with moving parts,
# while the same recording in the composer belongs with the keys.
PARTS=('01 Cipher','02 Three four five','03 Keys','04 Hinges','05 Chalk','06 Slides')
def voice(row):
    x=row['recording']
    if x=='bar':return 1
    if row['action'].startswith(('Ruling ','Half-turn ','Axle ')):return 3
    if x.startswith('ui/'):return 2
    if x=='block':return 3
    if x=='chalk':return 4
    if x in ('glide','tilt'):return 5
    raise ValueError(f'No part for {x}')
def data(edition):
    book=master.destination(edition)
    receipt=master.load(book/'receipt.json')
    sources=book/'sealed'
    if master.project_record(sources)!=master.load(book/'plan.json')['hashes']:raise ValueError('Changed source.')
    master.external(master.load(sources/'sources.json'),True)
    tracks=receipt['audio']
    if tracks['kind']!='recordings':raise ValueError('Separate parts require the original local recording edit.')
    cues=book/'sound/cues.json'
    pcm=book/'sound/score.wav'
    if master.hash_file(cues)!=tracks['cues_sha256']:raise ValueError('Cue sheet changed.')
    if master.hash_file(pcm)!=tracks['sha256']:raise ValueError('Score changed.')
    sys.path.insert(0,str(sources))
    import tones as score
    if Path(score.__file__).resolve().parent!=sources.resolve():raise ValueError('Use one edition per process.')
    music=score.Desk().music('cipher')
    original=score.decode(pcm)
    events=plan(score,master.load(cues))
    gain,error=common_gain(score,music,events,original)
    return music,events,gain,original,tracks
def print_parts(edition):
    target=master.destination(edition+'-parts')
    if target.exists():raise FileExistsError(target)
    master.guard.budget(master.BASE)
    musical,all_voices,gain,original,track=data(edition)
    stage=master.new_dir(master.SCRATCH)
    manifest={'edition':edition,'sample_rate':RATE,'channels':2,'sample_count':len(original),
              'timing':'Start at zero. Stereo 32-bit float. Keep unity gain for the approved balance.',
              'dynamics':'The final common compressor and fader gain are printed into each part.',
              'credit':track['credit'],'pcm_sha256':track['sha256'],'parts':[]}
    index=[]
    total=np.zeros_like(original,dtype='d')
    for j,key in enumerate(PARTS):
        master.guard.budget(master.BASE)
        hits=[q for q in all_voices if voice(q[3])==j]
        raw=musical if not j else lay(hits,0,len(original))
        y=(raw*gain).astype('f')
        out=stage/(key+'.wav')
        sf.write(out,y,RATE,subtype='FLOAT')
        readback,hz=sf.read(out,dtype='float32')
        if hz!=RATE or not np.array_equal(readback,y):raise ValueError('Stem shifted on write.')
        total+=readback
        item={'file':out.name,'sha256':master.hash_file(out),'events':len(hits),
              'peak_dBFS':db(np.max(abs(y))),'rms_dBFS':db(np.sqrt(np.mean(y**2)))}
        manifest['parts'].append(item)
        for start,x,p,row in hits:index.append((row['attack_sample'],row['frame'],key,row['action']))
        print(key,len(hits),item['peak_dBFS'],flush=True)
    difference=np.max(abs(total-original))
    if difference>8./2**23:raise ValueError(f'Parts differ from the score by {difference}.')
    manifest['measured_maximum_difference']=float(difference)
    markers=stage/'Cue markers.txt'
    markers.write_text(''.join(f'{sample/RATE:.9f}\t{sample/RATE:.9f}\t{f:04d}  {key}  {action}\n'
                              for sample,f,key,action in sorted(index)),encoding='utf-8')
    manifest['markers_sha256']=master.hash_file(markers)
    (stage/'credits.md').write_bytes((master.BASE/'credits.md').read_bytes())
    master.save(stage/'parts.json',manifest)
    master.promote(stage,target)
    print(target,'maximum round-trip difference',difference,flush=True)
if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('edition',help='Name of a finished edition with the local recording edit')
    print_parts(a.parse_args().edition)
