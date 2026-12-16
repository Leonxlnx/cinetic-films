from plates import *
import optics

def still(p,index):
    p.clear()
    if index==0:
        p.brand(960,173,85)
        with p.scope():
            p.clip(0,0,1920,1080)
            memories(p,-220,330,770,883,[(107,'Night to dawn'),(105,'5 years ago'),(110,'Göreme')])
    elif index==1:
        masthead(p,131)
        memories(p,65,278,563,731,[(107,'Highlights'),(105,'5 years ago'),(117,'Göreme')])
    elif index==2:
        thumb_grid(p,[130,109,108,124,112,107],-49,-310,667,9,3)
        nav(p,108,801)
        p.tap(1561,801,108,108,5)
    elif index==3:
        searchbox(p,'balloons',170)
        p.label('Best match',118,362,49,INK,470,0)
        thumb_grid(p,[107,105,117,112,109,104,108,130,115,116],88,456,342,10,5)
        p.glyph('tune',1724,357,64,SUB)
    elif index==4:
        photo(p,105,0,0,1920,1080)
        starbar(p,0,star=1)
        actionbar(p)
    elif index==5:
        photo(p,112,0,0,1920,1080)
        p.box(0,0,1920,1080,0,0,.49)
        with p.scope(960,0,1.08,960,0):
            create(p,117,364,1192,.84,3)
        p.tap(985,936,667,664,6)
    elif index==6:
        p.label('6 selected',240,105,53,INK,500,0)
        p.glyph('close',120,105,67)
        p.glyph('more_vert',1778,105,68)
        thumb_grid(p,[130,124,117,115,112,109,108,107,105,104],89,230,341,9,5,None,[1,0,1,0,1,.74,1,1,0,0],active=True)
    elif index==7:
        with p.scope():
            p.clip(121,-459,1678,874,77)
            photo(p,107,121,-556,1678,974,ay=.51)
        playbar(p,511,'0:00','0:09',False)
        timeline(p,[107,108,109,112,117],181,616,1558,248,selected=1,pos=.40,fit=True,dots=.76)
    elif index==8:
        p.label('Music',960,112,54,INK,500)
        p.glyph('close',203,112,68)
        with p.scope(258,287):
            for i,t in enumerate(['On device','All','Bright','Chill']):
                x=163+i*338
                w=360 if i==0 else 265
                p.box(*C(x,0,w,121),62,SKY if i==0 else PALE)
                if i==0:p.glyph('check',x-115,0,49,ONSKY)
                p.label(t,x+27*(i==0),0,45,ONSKY if i==0 else SUB,495)
        p.box(187,478,1546,251,40,0xeff3fa)
        p.box(228,507,193,193,24,BLUE,1,9)
        p.box(235,514,179,179,16,ONSKY)
        p.glyph('pause',324,601,73,WHITE)
        p.label('So Good',496,560,58,INK,500,0)
        p.label('LiQWYD • 2:11',496,651,45,SUB,400,0)
        button(p,1469,602,'Select','arrow_forward',353,137,size=48)
    elif index==9:
        beatpanel(p,press=.6)
        p.tap(1233,688,234,234,hold=4,radius=72)
    elif index==10:
        photo(p,108,0,0,1920,1080)
    elif index==11:
        photo(p,130,0,0,1920,1080)
    elif index==12:
        p.glyph('close',192,94,58)
        p.label('Share',960,94,49,INK,500)
        photo(p,112,282,199,1356,621,r=36,ay=.29)
        check(p,360,275,45,1)
        for t,g,x,w in [('Create link','link',490,398),('Add to album','add',960,462),('Copy','content_copy',1394,294)]:
            button(p,x,929,t,g,w,106,primary=False)
    elif index==13:
        p.brand(960,540,95)
def board(name='v1',ids=range(14),width=720,cols=2):
    out=ROOT/'proof'
    h=width*9//16
    hgrid=(h+9)*math.ceil(len(ids)/cols)-9
    sheet=sk.Surface((width+9)*cols-9,hgrid)
    c=sheet.getCanvas()
    c.clear(0xff2e3336)
    p=Camera(width)
    for j,k in enumerate(ids):
        guard.budget(ROOT)
        still(p,k)
        c.drawImage(p.snap(),(j%cols)*(width+9),(j//cols)*(h+9))
    sheet.makeImageSnapshot().save(str(out/(name+'.jpg')),sk.EncodedImageFormat.kJPEG,95)
if __name__=='__main__':
    optics.PRELIGHT=True
    if len(sys.argv)>1:board(sys.argv[1],[int(i) for i in sys.argv[2:]],576,2)
    else:board('v1',range(14),512)

