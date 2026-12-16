"""Resume a native render, assemble, then inspect the encoded movie in one turn."""
from pathlib import Path
import sys
import reels as r

def run():
    script=None
    extended='--checks' in sys.argv
    if extended:sys.argv.remove('--checks')
    if '--review' in sys.argv:
        i=sys.argv.index('--review')
        if i+1==len(sys.argv):raise SystemExit('Pass the local path of the review script.')
        script=Path(sys.argv[i+1])
        if not script.is_file():raise SystemExit('The review script was not found.')
        del sys.argv[i:i+2]
    args=r.options()
    r.run(args)
    if args.join and (r.D/'out/masters'/f'{args.name}.mp4').is_file():
        from evidence import review
        review(args.name,script)
        if extended:
            from inspection import inspect
            inspect(args.name)
if __name__=='__main__':run()
