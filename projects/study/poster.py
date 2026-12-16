"""Gallery jacket for Why five? All forms come from the film itself."""
from incipit import *
from PIL import Image
from chat import page_icon,PEN
def mark(c,x,y,u=1.,tone=PEN,ink=BLACK,style=0):
    xf(c,x,y,u)
    if style==0:
        page_icon(c,62.,71.,1.97,tone)
        text(c,'Study mode',167.,8.,76.,tone,'Book',-.035)
        text(c,'in ChatGPT',167.,99.,58.,ink,'Book',-.035)
    elif style==1:
        page_icon(c,40.,43.,1.21,tone)
        text(c,'Study mode',114.,12.,76.,tone,'Book',-.035)
        text(c,'in ChatGPT',600.,12.,58.,ink,'Book',-.035)
    elif style==2:
        page_icon(c,45.,51.,1.5,tone)
        text(c,'Study mode',130.,7.,102.,tone,'Book',-.035)
        text(c,'in ChatGPT',130.,120.,75.,ink,'Book',-.035)
    c.restore()
def monolith(c,x=812.,y=24.,k=1.30):
    t=1.02
    xf(c,x,y,k)
    mask=four()
    for j in range(18,-1,-1):
        col=tint(0x121314,0xADAFB1,(j/18.)**1.4)
        translated(c,mask,j*1.95,j*1.01,paint(col))
    c.drawPath(mask,gradient([(18,380),(786,682)],[0x2B2C2F,0x000001]))
    facets(c,.524,1)
    ledger(c,t);side(c,t);pointmark(c,t)
    c.restore()
def name(c,x,y,h,ink,k='Semibold',ls=-.039):
    text(c,'Why',x+9.*h/251.,y,h,ink,k,ls)
    text(c,'five?',x,y+h*1.162,h*.886,ink,k,ls)
def render(c,n=0):
    c.clear(color(PAPER))
    if n==0:
        name(c,90.,97.,283.,BLACK)
        mark(c,97.,823.,1.092)
        monolith(c,858.,-88.,1.084)
    elif n==1:
        name(c,86.,118.,279.,BLACK,'Strong',-.044)
        mark(c,93.,802.,1.131)
        monolith(c,938.,-182.,1.278)
    elif n==2:
        name(c,86.,97.,284.,BLACK)
        mark(c,94.,823.,1.091)
        monolith(c,886.,52.,.946)
    elif n==3:
        c.clear(color(PEN))
        mark(c,93.,81.,1.10,WHITE,WHITE,2)
        name(c,84.,418.,278.,WHITE)
        monolith(c,915.,-118.,1.22)
    else:
        raise ValueError(n)

def print_cover(out):
    guard.budget(PROJECT)
    s,c=sheet(3840)
    render(c,0)
    cover=Image.fromarray(pixels(s))
    cover.resize((1920,1080),Image.Resampling.LANCZOS).save(out,quality=98,subsampling=0)
    with Image.open(out) as image:
        if image.size!=(1920,1080) or image.mode!='RGB':raise ValueError(out)
        image.verify()

if __name__=='__main__':print_cover(PROJECT/'poster.jpg')

