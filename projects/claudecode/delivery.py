"""Clock, scan, colour and file choices for Play it again. No encoder starts here."""
from mathcut import *
from dataclasses import dataclass,asdict
from fractions import Fraction
from datetime import datetime,timezone

VIDEO_SCALE=60000
VIDEO_TICK=VIDEO_SCALE//FPS
# The two gallery jumps, the three square editorial changes and the closing rest.
# The opening marker cuts are intentionally included in the shorter proof.
ACCESS=(0,234,397,709,986,1398,1860,1947,2040,2208,2296,2598)
PALM=2127
STILL=2598
POSTER=709
ENCODED_SCORE=Path('proof/design-03.m4a')
# These are source positions, not a resampling interval. Each receives a
# separate drawing and its own exposure at full temporal resolution.
POSES=(0,116,221,319,381,439,596,709,787,881,1043,1145,1274,
       1388,1557,1688,1774,1857,2063,2127,2295,2325,2502,2640)
CHECKS=(75,159,209,234,293,319,397,421,422,440,596,709,855,
        923,986,1109,1123,1232,1328,1394,1472,1543,1604,
        1665,1737,1833,1860,1946,1947,2063,2098,2127,2171,
        2207,2208,2295,2296,2339,2437,2502,2557,2598,2699)

def now():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')

def filespace():
    return sum(f.stat().st_size for f in ROOT.rglob('*') if f.is_file())

def budget():
    guard.budget(ROOT,10)
    stored=filespace()
    if stored>1.8*1024**3:raise OSError(f'Project is {stored/2**30:.3f} GiB')
    return stored

@dataclass(frozen=True)
class Stock:
    name:str
    path:str
    start:int=0
    stop:int=2700
    w:int=1920
    preset:str='faster'
    quality:float=15.5
    aq:float=.85
    limit:str='28M'
    reservoir:str='38M'
    @property
    def h(self):return self.w*9//16
    @property
    def count(self):return self.stop-self.start
    @property
    def samples(self):return self.count*SPF
    @property
    def length(self):return Fraction(self.count,FPS)
    @property
    def hero(self):return self.name=='final'
    @property
    def complete(self):return self.start==0 and self.stop==FRAMES
    @property
    def native(self):return (self.w,self.h)==(W,H)
    @property
    def raw(self):return self.w*self.h*4
    @property
    def unpacked(self):return self.w*self.h*3//2
    @property
    def output(self):return ROOT/self.path
    @property
    def temporary(self):return self.output.with_name(self.output.stem+'-encoding.mp4')
    @property
    def keyframing(self):
        return sorted({0,*[f-self.start for f in ACCESS if self.start<f<self.stop]})
    @property
    def anchors(self):
        # A few reference positions are compared with the decoder at display size.
        return tuple(sorted({self.start,self.stop-1,*[f for f in CHECKS if self.start<=f<self.stop]}))
    def __post_init__(self):
        assert self.w%32==0 and self.h%2==0
        assert 0<=self.start<self.stop<=FRAMES
        assert self.output.resolve().is_relative_to(ROOT)
        assert not self.hero or (self.native and self.complete)

INK=Stock('ink','proof/motion-ink.mp4',605,880,1280,'veryfast',15.0,.76,'19M','26M')
CONTACT=Stock('contact','proof/motion-contact.mp4',2028,2336)
PREVIEW=Stock('preview','preview.mp4',w=1280,preset='veryfast',quality=15.3,aq=.76,limit='19M',reservoir='26M')
MASTER=Stock('final','final.mp4')
BY_NAME={s.name:s for s in (INK,CONTACT,PREVIEW,MASTER)}

def comment():
    # Keep intended line breaks in the MP4 comment. No workstation metadata.
    note=(ROOT/'public.txt').read_text(encoding='utf-8-sig').strip()
    assert '\x00' not in note
    assert all(t.casefold() in note.casefold() for t in ('Claude Code','Miami Spice','Grumplefunk','CC BY 4.0','CC0'))
    assert not re.search(r'(?:[A-Za-z]:[\\/]|file://|\\\\)',note.replace('https://',''))
    return note

def title():
    from story import TITLE
    return TITLE

def grade():
    # Treat artwork values as display-referred. The red in the flat optical
    # centre is D97757. No second display gamma should be applied to that ink.
    # Matrix, range, sample aspect and CICP tags are all explicit.
    return ('scale=w=iw:h=ih:in_range=full:out_range=limited:out_color_matrix=bt709'
            ':flags=bicubic+accurate_rnd+full_chroma_inp:out_h_chr_pos=0:out_v_chr_pos=128,'
            'format=yuv420p,setsar=1,'
            'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')

def display():
    return ('scale=w=iw:h=ih:in_range=limited:out_range=full:in_color_matrix=bt709'
            ':in_h_chr_pos=0:in_v_chr_pos=128:flags=bicubic+accurate_rnd+full_chroma_int,'
            'format=rgb24')

def picture(stock):
    # Open random access at the principal changes of world and then keep
    # reference pictures within a maximum two-second neighbourhood. The last
    # complete lockup gets its own intra picture and no recurring hard cut.
    access=','.join(f'{f/FPS:.9f}' for f in stock.keyframing)
    return [
        '-vf',grade(),'-fps_mode:v','passthrough',
        '-c:v','libx264','-threads:v','2','-preset:v',stock.preset,
        '-profile:v','high','-level:v','4.2','-pix_fmt','yuv420p',
        '-crf:v',str(stock.quality),'-maxrate:v',stock.limit,'-bufsize:v',stock.reservoir,
        '-aq-mode:v','3','-aq-strength:v',str(stock.aq),'-qcomp:v','.66',
        '-g:v','120','-keyint_min:v','1','-bf:v','3','-refs:v','2',
        '-rc-lookahead:v','22' if stock.native else '14',
        '-x264-params','lookahead-threads=1:open-gop=0',
        '-force_key_frames:v',access,
        '-color_primaries:v','bt709','-colorspace:v','bt709','-color_trc:v','bt709',
        '-color_range:v','tv','-chroma_sample_location:v','left',
        '-video_track_timescale',str(VIDEO_SCALE),'-movie_timescale',str(VIDEO_SCALE)]
def sound(stock):
    if stock.complete:return ['-c:a','copy']
    trim=['-af',f'atrim=start_sample={stock.start*SPF}:end_sample={stock.stop*SPF},asetpts=N/SR/TB']
    return [*trim,'-c:a','aac','-threads:a','1','-b:a','256k','-ac','2','-ar',str(SR)]

def command(stock):
    return [
        'ffmpeg','-hide_banner','-nostdin','-nostats','-loglevel','error','-xerror','-y',
        '-filter_threads','1','-threads','1',
        '-f','rawvideo','-pixel_format','rgba','-framerate',str(FPS),
        '-video_size',f'{stock.w}x{stock.h}','-i','pipe:0',
        '-threads','1','-i',str(ENCODED_SCORE) if stock.complete else 'mix.wav','-map','0:v:0','-map','1:a:0',
        '-map_metadata','-1','-map_chapters','-1',
        *picture(stock),*sound(stock),
        '-metadata','title='+title(),'-metadata','comment='+comment(),
        '-movflags','+faststart+write_colr','-f','mp4',str(stock.temporary.relative_to(ROOT))]

def editorial():
    from story import edit,details,POSTER as source_poster,LANDMARK as hero
    from signature import QUIET
    assert QUIET==STILL and source_poster==POSTER and hero==PALM
    assert readjson('edit.json')==edit() and readjson('details.json')==details()
    order=readjson('cues.json')
    assert all(isinstance(item['frame'],int) and item['action'] for item in order)
    assert len({p['frame'] for p in order})==len(order)==24
    assert order==sorted(order,key=lambda p:p['frame'])
    assert any(p['frame']==552 and 'player.js' in p['action'] for p in order)
    assert any(p['frame']==596 and 'waveform.js' in p['action'] for p in order)
    study=readjson('test/event-receipt.json')
    assert study['maximum_delta_ms']<.01
    assert ENCODED_SCORE.is_file()
    assert readjson('test/score-mix.json')['tag']==ENCODED_SCORE.stem

def describe():
    editorial()
    for stock in BY_NAME.values():
        print(stock.name,stock.start,stock.stop,stock.w,stock.h,stock.count,float(stock.length),stock.samples,stock.keyframing)
    print(grade())
    if Path('public.txt').exists():print('Argument length',len(subprocess.list2cmdline(command(MASTER))))
    print(f'{filespace()/2**20:.1f} MiB in this project')
if __name__=='__main__':describe()
