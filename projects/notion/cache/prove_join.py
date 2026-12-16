"""Verify the publication controller can repeat the release with an existing local WAV.

The original movie stays untouched. A temporary copy of the encoded packets is
discarded immediately after the byte comparison. All work runs in the review turn.
"""
from pathlib import Path
import tempfile,sys,json,types
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import master as m
m.guard.budget(D)
audio=D/'out'/'mix.wav'
args=types.SimpleNamespace(width=1920,crf=14,samples=0,draft=False,variant='roundtrip',score=audio)
key=m.signature(args)
receipts=D/'out'/'batches'/f'master-{key[:12]}'
history=json.loads((D/'out'/'receipt-history.json').read_text('utf8'))
assert history['published']['source_key']==key
before=m.hash_file(D/'final.mp4')
assert before==history['film']
with tempfile.TemporaryDirectory(dir=D/'cache',prefix='local-score-') as name:
    trial=Path(name).resolve()
    assert trial.parent==(D/'cache').resolve()
    copies=[]
    for i,chapter in enumerate(m.CHAPTERS):
        p=receipts/f'{i+1:02d}-{chapter}.mp4'
        assert m.confirm(p,key,i)
        copy=trial/p.name
        copy.hardlink_to(p)
        copies.append(copy)
    movie=trial/'test.mp4'
    m.join(args,copies,trial,movie,audio)
    details=json.loads((trial/'result.json').read_text('utf8'))
    assert details['sources']=={'local_score_sha256':m.hash_file(audio)}
    repeat=m.hash_file(movie)
    record=dict(source_key=key,existing_film_sha256=before,local_wav_rejoin_sha256=repeat,
                film_identical=(before==repeat),poster_identical=(m.hash_file(movie.with_suffix('.jpg'))==m.hash_file(D/'poster.jpg')),
                audio_receipt=details['sources'],chapter_count=len(copies),frames=int(details['video']['nb_frames']))
    print(record,flush=True)
    (D/'out'/'rebuild-proof.json').write_text(json.dumps(record,indent=2),'utf8')
    if not record['film_identical'] or not record['poster_identical']:
        raise SystemExit('Inspect a difference in the local WAV rejoin.')
