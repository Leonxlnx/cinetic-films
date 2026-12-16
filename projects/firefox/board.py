"""Independent pre-animation plates. Editable views for the direction review."""
from player import *
from life import *
from controls import *
from PIL import Image,ImageDraw
from footage import DIR
def outer(c,w=WIDTH,h=HEIGHT):
    shadow(c,0,0,w,h,13,.44,'#04031D',s=.96)
    rect(c,-.52,-.52,w+1.04,h+1.04,'#F9FAFE',13,.6,.92)
    clip(c,0,0,w,h,13.3)
def desk(c,flipped=False):
    with local(c):
        if flipped:c.translate(1920,0);c.scale(-1,1)
        photo(c,'desk.jpg',-4,-4,1928,1088,zoom=1.09)
        rect(c,0,0,W,H,'#312447',op=.19)
def first(c):
    pose(c,(625,343),(954,544),1.69,-.38,1.3,-1.7)
    x,y,w,h=window(c)
    with region(c,x,y,w,h):px,py=new_page(c,w,h,.84,0,.4)
    pointer(c,x+px+16,y+py+12,'hand')
def first_macro(c):
    pose(c,(639,333),(960,496),2.59,-.34,.32,-1.5)
    x,y,w,h=window(c)
    with region(c,x,y,w,h):px,py=new_page(c,w,h,.12,0,.16)
    pointer(c,x+px+75,y+py-28,'arrow',.97)
def dive(c):
    desk(c)
    pose(c,(640,360),(959,543),1.32,-1.36,-4.7,4.2)
    outer(c)
    x,y,w,h=window(c,'dive')
    with region(c,x,y,w,h,7):below(c,'f327.png',w,h,t=2,focus=(.06,.08))
    pointer(c,885,525,size=1.13)
def pip(c):
    pose(c,(752,411),(986,505),1.78,-.31,-.27,.14)
    x,y,w,h=window(c,'dive')
    with region(c,x,y,w,h,8):below(c,'f765.png',w,h,caption_op=0,t=3,appear=1,hot=1,focus=(.24,.33),zoom=1.16)
    pointer(c,x+w-42,y+.7*h-22,'hand',.99)
def pip_macro(c):
    pose(c,(1095,416),(981,478),3.66,-1.43,-3.3,1.7)
    x,y,w,h=window(c,'dive')
    with region(c,x,y,w,h,8):below(c,'f327.png',w,h,caption_op=0,t=3,appear=1,hot=.16,focus=(.04,.02))
    pointer(c,x+w-35,y+.7*h-18,'hand',.91)
def midnight(c):
    desk(c)
    pose(c,(640,360),(958,551),1.31,-.72,-2.46,3.8)
    outer(c)
    x,y,w,h=window(c,'depth',0,SIDE,1,1,'depth',1)
    with region(c,x,y,w,h,8):depth_chart(c,w,h,3700)
    float_window(c,'f668.png',769,326,454,9.3,.96,focus=(.09,.20),zoom=1.04)
    pointer(c,141,153,size=1.15)
def french(c):
    pose(c,(640,318),(961,499),1.56,-.52,1.1,-.38)
    x,y,w,h=window(c,'french',0,SIDE,1,1,'translate',.91,.73)
    with region(c,x,y,w,h,7):index_page(c,w,h)
    translator(c,928,43,hot=.91,pressed=.13)
    float_window(c,'f765.png',892,469,331,11.8,ui=.02,focus=(.32,.19),zoom=1.13)
    pointer(c,924,266,'arrow',1.14)
def macro_translate(c):
    pose(c,(778,201),(943,480),2.48,-1.24,2.52,-3.3)
    x,y,w,h=window(c,'french',0,SIDE,1,1,'translate',.91,.73)
    with region(c,x,y,w,h,7):index_page(c,w,h)
    translator(c,928,43,hot=1,pressed=.12)
    pointer(c,924,266,'arrow',1.04)
def translated(c):
    pose(c,(739,387),(951,536),1.75,-.18,.74,.34)
    x,y,w,h=window(c,'english',0,SIDE,1,1)
    with region(c,x,y,w,h,8):index_page(c,w,h,1)
    float_window(c,'f765.png',830,444,395,14.4,ui=.96,hot=1,focus=(.08,.24),zoom=1.1)
    pointer(c,862,477,'arrow',1.06)

def two(c,plate_pic,side=48,answer=1,ss=False,resize=1,active=1,opening=False):
    x,y,w,h=window(c,'match' if answer else 'english',0,side,1,0,'',0,split=True)
    cy=y+4;hh=h-9;m=(w-14)/2
    with region(c,x+2,cy,m,hh,8):below(c,plate_pic,m,hh,caption_op=0,compact=1,focus=(.270,.24),zoom=1.135,t=16,paused=True)
    px=x+m+10
    with region(c,px,cy,m,hh,8):
        if opening:tab_picker(c,m,hh,1)
        else:
            field(c,m,hh,answer)
            if ss:q=screenshot(c,m,hh,(17,73,m-34,hh-83),hot=.92)
    framing(c,px,cy,m,hh,active)
    split_handle(c,x+m+6,cy,hh,.75*resize)
    if resize>=.1:pointer(c,x+m+6,cy+hh*.52,'resize',1.14)
    if ss:pointer(c,px+q[0]+22,cy+q[1]+3,size=1.1)

def specimen_source():
    path=DIR/'1530.jpg'
    if path.exists():return file(path)
    return 'f765.png'
def match(c):
    two(c,specimen_source())
def match2(c):
    desk(c,True)
    pose(c,(640,360),(948,548),1.316,-.44,-1.9,-2.6)
    outer(c);two(c,specimen_source())
def save(c):
    pose(c,(939,392),(952,487),1.93,-.33,1.6,-.6)
    two(c,specimen_source(),ss=True,resize=0)
def pinned(c):
    pose(c,(161,180),(768,426),2.42,-.49,1.78,-2.1)
    x,y,w,h=window(c,'depth',0,SIDE,1,1,'depth',1)
    with region(c,x,y,w,h,8):depth_chart(c,w,h,3700)
    pointer(c,170,155)
def context(c):
    pose(c,(675,169),(968,575),2.71,-.3,2.3,-2.1)
    x,y,w,h=window(c,'dive',1,0,0,1)
    with region(c,x,y,w,h,7):below(c,'f388.png',w,h,hole=1)
    vertical_menu(c,550,19)
    pointer(c,750,239)
def verify(c):
    desk(c)
    pose(c,(630,360),(947,550),1.38,.36,-1.,-.1)
    outer(c)
    x,y,w,h=window(c,'notes',0,48,1)
    with region(c,x,y,w,h,7):journal(c,w,h)
    pointer(c,457,411)

KEYS=['first_macro','first','dive','pip','midnight','french','macro_translate','translated','match','match2','save','verify']
def render(k,w=1920):
    s,c=canvas(w,round(w*9/16));c.clear(argb('#753E87'));c.scale(w/W,w/W)
    globals()[k](c)
    write(s,'style/'+k+'.jpg')
def sheet(keys=KEYS,out='board-review',width=480,cols=3):
    th=round(width*9/16)
    rows=math.ceil(len(keys)/cols)
    sheet=Image.new('RGB',(width*cols+5*(cols-1),th*rows+5*(rows-1)),'#EEEEF3')
    for i,k in enumerate(keys):
        im=Image.open(ROOT/'style'/(k+'.jpg')).resize((width,th),Image.Resampling.LANCZOS)
        sheet.paste(im,(i%cols*(width+5),i//cols*(th+5)))
    sheet.save(ROOT/'style'/(out+'.jpg'),quality=94)
if __name__=='__main__':
    args=sys.argv[1:]
    if args and args[0]=='test':render(args[1],896)
    else:
        keys=args or KEYS
        for key in keys:
            guard.budget(ROOT,10);render(key);print(key,flush=True)
        sheet(keys)

