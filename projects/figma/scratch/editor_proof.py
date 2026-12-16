"""Update the scored cut, verify delivery signals, picture and music side by side."""
from pathlib import Path
import sys, subprocess as sp, json
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from common import *
from board import board
def run(*items):
    guard.budget(ROOT)
    sp.run([sys.executable,*map(str,items)],check=True)
proof=S/'open-court-edit.mp4'
picture=S/'fourth-proof'/'picture.mp4'
if not picture.is_file():raise FileNotFoundError(picture)
if not proof.exists():
    run(ROOT/'build.py','--width',960,'--fps',60,'--reuse',picture,'--mix',proof)
stream=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(proof)]))['streams'][0]
tag_names=('width','height','sample_aspect_ratio','pix_fmt','field_order','color_range','color_space',
           'color_primaries','color_transfer','r_frame_rate','nb_frames','duration')
print({k:stream.get(k) for k in tag_names},flush=True)
assert stream['color_space']==stream['color_transfer']==stream['color_primaries']=='bt709'
assert stream['color_range']=='tv' and stream['sample_aspect_ratio']=='1:1'
board(proof,S/'editor-board.jpg',width=432)
heroes=[(.31,'Felt'), (2.078,'Squeeze'),(6.39,'Pointer selection'),
        (16.94,'Link'),(20.85,'Two posters'),(29.52,'Smart animate'),
        (41.67,'Court'),(50.34,'Over the net'),(71.59,'Cursor racquet')]
board(proof,S/'possible-stills.jpg',width=432,items=heroes)
review=Path(__file__).resolve().parents[3]/'cinetic-studio'/'scripts'/'review.py'
marks=[58,113,214,314,351,504,606,637,766,844,964,1032,1076,1185,1201,1350,1417,1478,
       1521,1575,1632,1717,1825,1981,2009,2036,2099,2204,2296,2349,2445]
run(review,proof,'--minimum',40,'--seconds',45,'--size','960x540','--fps',60,'--max-peak',-1.2,
    '--auto','--html','--strict-cadence','--cues',ROOT/'cues.json','--out',S/'open-court-edit-check',
    '--width',264,'--frame',*marks)
run(S/'attacks.py')
