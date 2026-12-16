from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import reels,matches
args=reels.options()
reels.run(args)
mp4=D/'out/masters'/f'{args.name}.mp4'
if args.join and mp4.exists():
    report=reels.read(mp4.with_suffix('.json'))
    cues=reels.read(D/'out'/report['score']['cues'])
    matches.match(mp4,0,cues,D/'prev'/f'{args.name}-review',reels.N)
