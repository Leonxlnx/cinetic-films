"""The result is a geographically anchored field note. Captured pixels are reused."""
from pair import *
SHOT_BOX=(16,8,576,576)
MOVE_PAGE=70
TAB_X=24
TAB_Y=304
PAPER='#FEF9F1'
PENCIL='#203930'
INK2='#425E58'
LINEN='#FFFEFC'
HEADER=60
GRASS='#116751'
MARINE='#073E40'
ORANGE='#F36340'

@memo(1)
def capture_bitmap():
    # A 2x-density display. Render only the selected rectangle, without UI.
    x,y,bw,bh=SHOT_BOX
    base,c=canvas(bw*2,bh*2)
    c.clear(argb(CREAM))
    c.scale(2,2)
    c.translate(-x,-y)
    guide_area(c,SPLIT_W,1,1,scroll=MOVE_PAGE)
    return sk.Image.fromarray(np.asarray(base.makeImageSnapshot()),sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)

@memo(1)
def route():
    return json.loads((ROOT/'files'/'dive-track.json').read_text('utf-8'))
def partial_route(points,portion):
    """Interpolate by actual projected length, including the small turn offshore."""
    if portion>=1:return points
    legs=[math.dist(a,b) for a,b in zip(points,points[1:])]
    distance=sum(legs)*max(0,portion)
    traced=[points[0]]
    for i,leg in enumerate(legs):
        if distance<leg:
            traced.append(mix(points[i],points[i+1],distance/leg))
            break
        distance-=leg
        traced.append(points[i+1])
    return traced
def chart_projection(w,h,pan=0):
    data=route()
    x0,y0=data['anchor']
    mag=1.018+.010*pan
    scale=max(w/data['w'],h/data['h'])*mag
    px=scale*data['w']/data['span_km']
    points=[(x*px+x0*w,y*px+y0*h) for x,y in data['km']]
    return px,mag,(x0,y0),points
def relief_chart(c,w,h,pan=0,portion=1):
    im=picture('enigma.png')
    px,mag,anchor,points=chart_projection(w,h,pan)
    # Same tangent plane as the relief. The chart and route only move together.
    with region(c,0,0,w,h):
        photo(c,im,0,0,w,h,anchor=anchor,zoom=mag)
        origin=points[0];end=points[-1]
        path=poly(points)
        if portion<1:
            draw(c,path,'#001B27',4.6,.31,blur=1.1)
            draw(c,path,WHITE,2.1,.64)
        trace=partial_route(points,portion)
        if portion>0:
            done=poly(trace)
            draw(c,done,'#001B27',6.9,.45,blur=1.9)
            draw(c,done,WHITE,5.3,.96)
            draw(c,done,'#ED5B2F',3.3,1)
        if 0<portion<1:
            d=4.4*span(portion,.01,.095,.934,1)
            circ(c,*trace[-1],d+1,WHITE)
            circ(c,*trace[-1],d,'#E34420')
        circ(c,*origin,4.6,WHITE)
        circ(c,*origin,2.4,'#D94413')
        stop=smooth(portion,.938,1)
        circ(c,*end,7+1.5*stop,WHITE)
        circ(c,*end,5+stop,tint('#196E7D','#E34420',stop))
        circ(c,*end,3.8,WHITE,1-stop)
        # Cartographic label, anchored clear of the actual recorded path.
        tx,ty=origin[0]-10,origin[1]-94
        text='Enigma Seamount'
        web(c,text,tx,ty+1,23.5,'#052532',475,.5,-.011,.86,blur=1.7)
        web(c,text,tx,ty,23.5,WHITE,475,.5,-.011)
        # A scale marks real kilometres. The archive is cited in the map.
        sx=28;sy=h-30
        seg(c,sx,sy,sx+px*5,sy,MARINE,1.4)
        for u in [sx,sx+px*5]:
            seg(c,u,sy,u,sy-5,MARINE,1.4)
        caption(c,'5 km',sx+px*2.5,sy-12,12.4,MARINE,.5)
        caption(c,'NOAA NCEI    ·    ETOPO 2022',w-19,h-15,11.3,MARINE,1)
    return end

def notebook_header(c,w,after=0):
    rect(c,0,0,w,HEADER,LINEN)
    emblem(c,'notes',40,HEADER/2,27)
    web(c,'Logbook',62,HEADER/2,21.5,GRASS,520)
    # This map editor has the field notebook open at one expedition.
    chevron(c,191,HEADER/2,-90,4.3,'#77958E')
    caption(c,'The Marianas',218,HEADER/2,15,PENCIL)
    if after>0:
        icon(c,'check',w-227,HEADER/2,15.2,GRASS,after)
        caption(c,'Saved',w-211,HEADER/2,13,GRASS,op=after)
    icon(c,'search',w-119,HEADER/2,16.3,GRASS)
    caption(c,'Search',w-101,HEADER/2,13,PENCIL)
    for i in (-1,0,1):circ(c,w-31+i*5,HEADER/2,1.29,PENCIL)
def shape_note(w,h,paste=0):
    size=min(432,w*.358,h-148)
    x=w*.523
    midy=HEADER+(h-HEADER)*.495
    body_h=lerp(150,size+91,paste)
    return x,midy-body_h/2,size,body_h
def insertion(w,h):
    x,y,d,_=shape_note(w,h)
    return x+31,y+108
def sheet(c,w,h,paste=1,caret=1,entered=1):
    x,y,d,tall=shape_note(w,h,paste)
    total=d+44
    anchor=HEADER+(h-HEADER)*.495
    shadow(c,x,y,total,tall,12,.26,'#002934',.74)
    flap=poly([(x+3,anchor-12),(x-10,anchor),(x+3,anchor+12)],True)
    draw(c,flap,LINEN)
    with local(c,x,y):
        rect(c,0,0,total,tall,LINEN,12)
        with region(c,0,0,total,tall,12):
            web(c,'Dive log',24,31+4*paste,20.8,PENCIL,480)
            if paste<.999:
                v=1-smooth(paste,0,.33)
                caption(c,'24 April 2016',24,61,13.2,INK2,op=v)
                seg(c,24,80,total-24,80,'#D4DDD5',.8,v)
                seg(c,31,98,31,118,GRASS,1.6,v*caret)
                if entered<1:caption(c,'Add a note…',31,108,15,INK2,op=v*(1-entered))
            if paste>0:
                v=smooth(paste,.29,.69)
                caption(c,'24 April 2016',138,35,13.2,INK2,op=v)
                cy=69
                with region(c,22,cy,d,max(.2,tall-cy-22),3):
                    # The capture enters at its actual aspect ratio and crop.
                    photo(c,capture_bitmap(),0,0,d,d,op=v)
                rect(c,22,cy,d,min(d,max(.2,tall-cy-22)),'#D9D7CC',2,op=v,sw=.73)
            for k in (-1,0,1):circ(c,total-32+k*5,34,1.2,PENCIL)
def journal_page(c,w,h,paste=1,caret=1,entered=1,saved=1,pan=0):
    with region(c,0,HEADER,w,h-HEADER):relief_chart(c,w,h-HEADER,pan)
    notebook_header(c,w,saved)
    sheet(c,w,h,paste,caret,entered)

