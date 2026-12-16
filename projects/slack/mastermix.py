"""Make the 45 second stereo bed and check an AAC pass before picture."""
from listen import *

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--tools',type=Path,default=DEFAULT_TOOLS)
    args=parser.parse_args()
    compose()
    path=D/'cache'/'score.wav'
    check(encode_audio(path,path.with_suffix('.m4a')),tools=args.tools)
