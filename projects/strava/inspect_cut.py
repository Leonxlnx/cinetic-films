"""Verify the assembled cut and extract full-resolution edit strips."""
from deliver import ROOT,V,board,mux
import sys
import argparse,subprocess
from pathlib import Path
from guard import budget
def inspect(out,proof,w):
    script=ROOT.parent.parent/'cinetic-studio'/'scripts'/'review.py'
    command=[sys.executable,str(script),str(out),'--fps','60','--minimum','40','--size',f'{w}x{w*9//16}',
        '--max-peak','-1.2','--at','0.37','1.81','5.44','7.27','11.82','12.56','15.0','16.36','16.88','18.49',
        '21.82','22.7333','25.9167','28.1833','30.0','31.65','31.8167','34.55','37.35','38.32','40.91','44.46',
        '--cues',str(ROOT/'cues.json'),'--html','--auto','--out',str(proof)]
    return subprocess.call(command,cwd=ROOT)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=640)
    p.add_argument('--out',default='review/strava-v2.mp4')
    p.add_argument('--board-only',action='store_true')
    p.add_argument('--include-mux',action='store_true')
    p.add_argument('--picture',default='cache/v2-quiet.mp4')
    p.add_argument('--mix',default='cache/v2-mix.wav')
    a=p.parse_args()
    out=ROOT/a.out
    budget(ROOT)
    if a.include_mux:mux(ROOT/a.picture,ROOT/a.mix,out)
    board(out,V/(out.stem+'-board.jpg'))
    if not a.board_only:sys.exit(inspect(out,V/(out.stem+'-proof'),a.width))

