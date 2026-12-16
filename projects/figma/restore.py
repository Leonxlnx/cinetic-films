"""Validate existing local picture and audio inputs without any network requests."""
from pathlib import Path
import argparse, hashlib, json, subprocess as sp
ROOT=Path(__file__).resolve().parent
D=ROOT/'private'
F=ROOT.parents[1]/'film'/'sound'
ASSETS=ROOT.parent/'assets'
BRAND_SHA='79615c11b3a407d978753ce79359a7f1f765cd3332066a61f49ea637031298a0'

def checksum(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def verify(path,expected):
    if checksum(path).lower()!=expected.lower():raise ValueError(f'Checksum mismatch for {path.name}. Existing file untouched.')

def check_score(path):
    """Match the 45 second gate. Preserve embedded AAC where possible."""
    if not path.is_file():raise FileNotFoundError(path)
    items=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','a:0',
                         '-show_streams','-of','json',str(path)]))['streams']
    if not items:raise ValueError('The local score needs an audio stream.')
    item=items[0]
    if int(item['sample_rate'])!=48000 or int(item['channels'])!=2:
        raise ValueError('Use a stereo 48 kHz score.')
    if abs(float(item.get('start_time',0)))>.0001 or abs(float(item.get('duration',0))-45.)>.001:
        raise ValueError('The score must begin at zero and span 45 seconds.')
    if item['codec_name']!='aac' and not item['codec_name'].startswith('pcm_'):
        raise ValueError('Use embedded AAC or linear PCM.')
    return item

def local_takes():
    recordings=json.loads((ROOT/'recordings.json').read_text(encoding='utf-8'))
    for name,item in recordings.items():
        path=next((base/name for base in (D,ASSETS,F) if (base/name).is_file()),None)
        if path is None:raise FileNotFoundError(f'Local recording unavailable: {name}')
        verify(path,item['sha256'])
    return len(recordings)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--score',type=Path,help='An existing movie, AAC file or WAV with the complete stereo score')
    mode.add_argument('--mix',action='store_true',help='Also check existing private recording checksums')
    args=parser.parse_args()
    verify(D/'brand.zip',BRAND_SHA)
    for font in ['Anton','Display','Heavy','Semibold','Strong','Text']:
        path=ASSETS/(font+'.ttf')
        if not path.is_file():raise FileNotFoundError(f'Missing shared {font}.ttf')
    print('Local identity archive and six shared typefaces found.')
    if args.score:
        item=check_score(args.score)
        print(f"Local score verified, {item['codec_name']} at 48 kHz, stereo, 45 seconds.")
    elif args.mix:print(local_takes(),'private recording checksums verified.')

if __name__=='__main__':main()
