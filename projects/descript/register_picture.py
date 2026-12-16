"""Measure the authored registration and asset set, without producing pictures."""
from press import *
import cut,script_ui as ui,demo,splice,lamps,cards,ending,plan,audition,intro
import soundfile as sf
from importlib.metadata import version

PICKS=[
    [8,1049,489],      # The lamp leaving the i
    [67,1139,540],     # The word coming out of its shot
    [313,1072,540],    # The ink front above the measured voice
    [501,539,764],     # A true spoken word descending into the script
    [720,1532,895],    # First frame after removing four
    [846,1010,540],    # The right trim entering the text
    [964,489,358],     # The return of the mint ribbon under its printed face
    [1256,1454,339],   # Cut through the moving negative
    [1275,961,330],    # The moving printed film
    [1402,1280,322],   # Two going over one
    [1464,1112,208],   # The leading samples of the wipe
    [1684,1105,530],   # The caption on its way from the tile
    [2016,362,517],    # Exposure at the middle of the instrument break
    [2384,921,540],    # Rolling through to the benefit
    [2575,1110,544],   # The last recording settling into the name
]

def manifest():
    log=[json.loads(line) for line in (RESEARCH/'log.jsonl').read_text('utf-8-sig').splitlines() if line.strip()]
    start={row['path']:row['sha256'] for row in log}
    assets={}
    for place,collection in [('sources',('count.mp3','funk-trunk.mp3','keyboard.mp3',
                                    'catch.mp3','paper.mp3','audience.mp3')),
                        ('fonts',('dmsans.ttf','dmsans-OFL.txt','instrumentsans.ttf','instrumentsans-OFL.txt'))]:
        for filename in collection:
            key=place+'/'+filename
            path=ROOT/key
            v=assets[key]=dict(bytes=path.stat().st_size,sha256=digest(path))
            assert v['sha256']==start[key],key
            if key.endswith('.mp3'):
                h=sf.info(path)
                v.update(rate=h.samplerate,channels=h.channels,samples=h.frames)
    versions={name:version(name) for name in ('numpy','scipy','soundfile','psutil','skia-python',
                    'opencv-python-headless','uharfbuzz','fonttools','pyloudnorm')}
    versions['python']=sys.version.split()[0]
    return dict(assets=assets,packages=versions)
def word_registration():
    # Compare every source position, including the final one that spans
    # the start of the photographic expansion. The tilt never changes
    # which sample is underneath the active word.
    cuts=[]
    for onset,order in ((cut.RAW_PLAY,cut.FULL),(cut.UP_PLAY,cut.UP),(cut.DOWN_PLAY,cut.DOWN)):
        for k,a,b in cut.cuts(order):
            take=cut.TAKES[k]
            assert lamps.KEY[k]==take.lights
            for i in range(a,b):
                name,source=cut.locate(order,i)
                assert name==k and source==take.a+i-a
                assert len(lamps.angles(k,source))==take.lights
            cuts.append(dict(word=k,frame=onset+a,samples=[(onset+a)*SPF,(onset+b)*SPF],
                             source=[take.a*SPF,take.b*SPF]))
    first=[r['word'] for r in cuts if 1913<=r['frame']<1970]
    second=[r['word'] for r in cuts if r['frame']>=2057]
    assert first==list(reversed(second))==['one','two','three']
    assert cut.DOWN_PLAY+cut.duration(cut.DOWN)==2113
    assert lamps.show_lights(0)[1]==lamps.angles('one',105)[0]
    supports=[s[:4] for s in lamps.show_lights(0)]
    assert all([s[:4] for s in lamps.show_lights(f)]==supports for f in range(139))
    return cuts

def line_clearance():
    end=ui.X+ui.TAPE_W*cut.duration(cut.TRIM)/cut.duration(cut.FULL)
    l=CX+demo.CUT_LINE.select('cut').ink[2]
    r=CX+demo.CUT_LINE.select('the').ink[0]
    clearance=[]
    for f in np.arange(789,841,.125):
        (x,y),(xx,yy)=demo.trim_line(f,end)
        if y>=573:continue
        for row in (max(484.,y),573.):
            a=x+(xx-x)*(row-y)/(yy-y)
            clearance.append(min(a-l,r-a)-2.25)
    assert min(clearance)>2.7
    return round(min(clearance),3)
def text_clearance():
    # The traveling "three" must stay above the two remaining words at
    # every horizontal crossing, including within shutter intervals.
    values=[]
    for f in np.arange(1260,1289,.0625):
        p,x,yy,window,sy=splice.transfer(f,'three')
        w,h=inkdim(splice.transcript('three'))
        bottom=yy+h*.5*(1+.46*p)
        for k in ('one','two'):
            v=splice.transcript(k)
            z=1-.01*p
            top=splice.WORDBOX+32*p+(splice.transcript('three').baseline-v.baseline+v.ink[1])*z
            gap=abs(splice.centre_column(f,k)-x)-.5*(w*(1+.46*p)+inkdim(v)[0]*z)
            if gap<12:values.append((top-bottom,f,k))
    dist,f,k=min(values)
    assert dist>24
    outer=[]
    step=[]
    def boundary(t):
        p,x,y,w,z=splice.transfer(t,'three')
        return mix(w.right()+13,w.left()-13,ease(p,.714,.955))
    for t in np.arange(1245,1305,.0625):
        p,x,y,w,z=splice.transfer(t,'three')
        if not .714<p<.955:continue
        # Include the 4 px beyond the active window that joins negative
        # type to positive picture, and the mathematical shutter stride.
        for item in cut.UP[:2]:
            cx=splice.centre_column(t,item)
            half=.5*splice.A[item][1]
            outer.append(max(w.left()-cx-half,cx-half-w.right())-4)
        speed=abs(velocity(splice.mag,t))
        divisions=max(1,min(18,ceil(speed*680*.24/.92)))
        step.append(.24*abs(velocity(boundary,t))/divisions)
    assert min(outer)>54 and max(step)<4
    return dict(pixels=round(float(dist),3),at=float(f),under=k,
                free_lane=round(float(min(outer)),3),mask_stride=round(float(max(step)),3))

def unfolding():
    n=sum(v.n for k,v in cut.TAKES.items() if k in cut.DOWN)
    assert len(splice.playback_cells())==n*splice.CELLS
    for order,centers in ((cut.UP,splice.A),(cut.MID,splice.B),(cut.DOWN,splice.C)):
        intervals=[]
        for k in order:
            x,w=centers[k]
            assert abs(w/splice.LANE-cut.TAKES[k].n/n)<1e-8
            intervals.append((x-w*.5,x+w*.5))
        assert all(abs(q[1]-r[0])<1e-5 for q,r in zip(intervals,intervals[1:]))
    v=run('A one, a two, a one two three',82,splice.SCRIPT_WEIGHT,splice.SCRIPT_TRACK,True)
    residual=[]
    for k in cut.UP:
        ink=v.select(k,0 if k=='three' else 1)
        w,h=inkdim(ink)
        x,y=inkdim(splice.transcript(k))
        residual.extend([abs(w*splice.WORD/82-x),abs(h*splice.WORD/82-y)])
    assert max(residual)<.001
    return dict(cells=n*splice.CELLS,largest_glyph_fit_error=round(float(max(residual)),6))

def caption_clearance():
    # The paper stops in a slit of height 173. Include both traveling
    # contours at the opposite boundaries of one full .31-frame shutter.
    r0=run(cards.OLD,146)
    r1=run(cards.COMMAND,cards.COMMAND_SIZE)
    def y(f,j):
        rise=ease(f,1565,1589)
        return mix(CY,cards.BAR,cubic(f,1554,1605))+173*(j-rise)
    minimum=min(min(y(f-.155,1),y(f+.155,1))+r1.ink[1]
                -max(y(f-.155,0),y(f+.155,0))-r0.ink[3]
                for f in np.arange(1565,1589,.0625))
    assert minimum>38
    # Compare the curved caption transfer to the *other* preset, including
    # the full outline and shadow allowance. A temporary overlap with the
    # backing tile is intended. An overlap with its type is not.
    tile=cards.phrase(cut.DOWN,cards.TILE_FONT,490)
    w,h=inkdim(tile)
    clear=[]
    for f in np.arange(1676,1697.06,.0625):
        x,z,size=cards.caption_trip(f)
        left=cards.UI_LEFT-cards.BLADE*.5-.5*w
        bottom=467+.5*h
        l=left-x-.5*w*size/cards.TILE_FONT
        b=z-.5*h*size/cards.TILE_FONT-bottom
        clear.append((math.hypot(max(0,l),max(0,b)),f))
    dist,t=min(clear)
    assert dist>18
    # At contact the physical outline releases at its depressed size.
    # At pickup it has exact target-screen coordinates and cap height.
    a=cards.caption_trip(1676)
    b=cards.caption_trip(1697)
    r=cards.plate_rect(1697)
    assert a==(1424.,659.,cards.TILE_FONT*cards.press_scale(1676))
    assert b==(r.centerX(),r.top()+r.height()*.75,r.width()/W*122)
    return dict(instruction_min_clearance=round(minimum,3),preset_gap=round(dist,3),at=float(t))

def audition_marks():
    residual=[]
    for f in (1974,2000,2032,2056):
        order=cut.UP if f<2015 else cut.DOWN
        old=cards.phrase(order,audition.AW/W*122,490)
        for i,k in enumerate(order):
            part=old.select(k)
            ax,ay=part.anchor()
            x,y,z=audition.marker(f,order,k,i,ax,ay)
            current=[x+z*(v-ax) if j%2==0 else y+z*(v-ay)
                     for j,v in enumerate(part.ink)]
            if f in (1974,2056):
                target=[CX+v if j%2==0 else audition.TOP+.75*audition.AH+v
                        for j,v in enumerate(part.ink)]
            else:
                w=cards.phrase((k,),106,490)
                base=cards.phrase(('three',),106,490).baseline
                target=[audition.slot(i)+v if j%2==0 else audition.P_FOOT+base-w.baseline+v
                        for j,v in enumerate(w.ink)]
            residual.extend(abs(a-b) for a,b in zip(current,target))
    assert max(residual)<.001
    gate=0.
    for start,last in ((1974,2000),(2032,2056)):
        for f in np.arange(start,last+.1,.125):
            q,areas=audition.slots(f)
            # The full shutter is shared by the three contiguous clips.
            assert all(l.right()<=r.left()+.0005 for l,r in zip(areas,areas[1:]))
            pairs=zip(audition.slots(f-.1215)[1],audition.slots(f+.1215)[1])
            gate=max(gate,max(abs(u-v) for a,b in pairs for u,v in zip(tuple(a),tuple(b))))
    assert gate<16
    assert audition.position(1974,'three')==141 and audition.position(2056,'three')==120
    return dict(joins=[1974,2000,2032,2056],worst_error=round(float(max(residual)),6),
                widest_aperture_travel_per_shutter=round(gate,3))

def first_ink():
    dot=intro.I_DOT
    lens=intro.LENS
    x=dot.anchor()[0]-intro.VID.anchor()[0]
    target=(lens[0]/W-.5)*intro.FILM_W
    error=abs(x-target)
    assert error<.5
    # At the name exchange, neither the right part of the old line nor
    # the left edge of the newly revealed name may extend past the mask.
    margins=[]
    for t in (189.85,190.,190.15):
        area=intro.copy_area(t)
        for ink in (intro.NEXT,intro.PRODUCT):
            l,z,r,b=ink.ink
            margins.extend([CX+l-area.left(),area.right()-CX-r,
                            CY+z-area.top(),area.bottom()-CY-b])
    assert min(margins)>101
    title=run(demo.HEAD_A,128)
    gap=[]
    for f in np.arange(411,431,.0625):
        p=ease(f-.16,400,431)
        lower=mix(CY,112,p)+title.ink[3]*(1-p*18/128)
        gate=ui.shot_window(f+.16)
        gap.append(gate.top()-lower)
        assert gate.top()<=ui.scan_position(f+.16)<=gate.bottom()
    assert min(gap)>19
    prefix=demo.CUT_LINE.select('the video.')
    width=inkdim(prefix)[0]
    boundary=(width+10)*out(774,758,778)-4
    assert boundary>=width
    return dict(lamp_to_dot=round(error,4),name_margin=round(min(margins),3),
              scan_clearance=round(float(min(gap)),3),last_period_margin=round(boundary-width,3))

def exchange_registration():
    """Keep the original shaped outlines, from pickup through registration."""
    import exchange as e
    def contour(v):
        points=np.array([tuple(v.path.getPoint(i)) for i in range(v.path.countPoints())])
        return points-v.anchor()
    errors={}
    for k,a,b in [('count',demo.OLD_COUNT,demo.NEW_COUNT)]+[
            (s.key,e.SOURCES[s.key],e.TARGETS[s.key]) for s in e.ARCS]:
        assert a.path.getVerbs()==b.path.getVerbs()
        errors[k]=float(np.max(np.abs(contour(a)-contour(b))))
    assert max(errors.values())<.001
    for frame,group in ((944,e.SOURCES),(981,e.TARGETS)):
        for s in e.ARCS:
            p=e.pose(s,frame)
            assert abs(-s.side*p.x-group[s.key].anchor()[0])<.001
            assert (p.y,p.z,p.angle,p.turn,p.aperture)==(0,1,0,0,1)
            assert e.pose(s,991).aperture==0
    for f in np.arange(977,984.01,.125):
        p=e.pose(e.ARCS[0],f)
        assert p.x==e.TARGETS['ow'].anchor()[0] and p.y==e.land(f)
        assert p.z==1 and p.angle==0 and p.turn==0
    return dict(control_point_errors_px=errors,suffix_starts=977,
                drop_px=-e.land(977),baseline=981,clear=991)

def check():
    assert json.loads((ROOT/'edit.json').read_text(encoding='utf-8'))==plan.EDIT
    assert all(0<=f<LENGTH and 0<=x<W and 0<=y<H for f,x,y in PICKS)
    script=[r['line'] for r in plan.EDIT if 'line' in r]
    assert len(script)==20 and script[-1]=='Descript'
    action=word_registration()
    registration=dict(source_cuts=action,clearance=dict(trim=line_clearance(),transfer=text_clearance()),
                      tape=unfolding(),caption=caption_clearance(),audition=audition_marks(),
                      opening=first_ink(),retitle=exchange_registration(),
                      signature=list(ending.BRAND_LAYER.ink),
                      rehearsal_frames=cut.duration(cut.FULL),comparison_frames=cut.duration(cut.DOWN),
                      editorial_phrases=len(script),reading_seconds=sum(r['read_until']-r['readable']
                                     for r in plan.EDIT if 'line' in r)/FPS)
    dump(ROOT/'details.json',PICKS)
    dump(PROOF/'registration.json',registration)
    dump(PROOF/'inputs.json',manifest())
    print({k:v for k,v in registration.items() if k!='source_cuts'})
if __name__=='__main__':check()
