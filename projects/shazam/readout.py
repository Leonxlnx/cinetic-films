"""Shazam iPhone layout measured from Apple's English app guide.

The status elements and tabs are drawn here for the macro camera. Album
imagery is our own. No artists' photographs or account details enter the shot.
"""
from paths import *
from PIL import Image,ImageDraw,ImageFont
import math
P=108.
W=440;H=954
SCALE=4
CENTER=(220.,419.5)

def label(text,family,weight=0,height=93):
    font=ImageFont.truetype(str(PROJECTS/'assets'/f'{family}.ttf'),height)
    a,b,c,d=font.getbbox(text)
    im=Image.new("L",(c-a+32,d-b+32))
    ImageDraw.Draw(im).text((16-a,16-b),text,font=font,fill=255,stroke_fill=255,stroke_width=weight)
    return im.crop(im.getbbox())

class Mask:
    def __init__(self,width=W,height=H,k=SCALE):
        self.k=k
        self.img=Image.new('L',(width*k,height*k))
        self.d=ImageDraw.Draw(self.img)
    def rect(self,x,y,w,h,r=0,value=255):
        self.d.rounded_rectangle((x*self.k,y*self.k,(x+w)*self.k,(y+h)*self.k),r*self.k,fill=value)
    def oval(self,x,y,r,value=255):
        self.d.ellipse(((x-r)*self.k,(y-r)*self.k,(x+r)*self.k,(y+r)*self.k),fill=value)
    def type(self,copy,cx,cy,w,h,family='Strong',weight=0,value=255):
        ink=label(copy,family,weight)
        box=round(w*self.k),round(h*self.k)
        printed=ink.resize(box,Image.Resampling.LANCZOS)
        start=round((cx-w*.5)*self.k),round((cy-h*.5)*self.k)
        self.img.paste(value,(*start,start[0]+printed.width,start[1]+printed.height),printed)
    def status(self):
        self.type('9:41',81.5,32.5,40,14,'Semibold')
        for j,h in enumerate([5,8,11,14]):self.rect(315.5+j*5.7,39.-h,3.8,h,1.4)
        for r in [4.6,8.35,12.25]:
            cx,cy=354,38.5
            k=self.k
            self.d.arc(((cx-r)*k,(cy-r)*k,(cx+r)*k,(cy+r)*k),224,316,255,round(2.96*k))
        self.rect(373,25.5,25,13.4,3.4,132)
        self.rect(374,26.5,23,11.4,2.7,0)
        self.rect(375.5,28.,20.,8.4,1.7)
        self.rect(399,29.9,1.5,4.72,.7,111)
    def gear(self,x,y,r):
        self.oval(x,y,r*.813)
        for j in range(8):
            a=math.tau*j/8
            self.oval(x+r*.873*math.cos(a),y+r*.873*math.sin(a),r*.169)
        self.oval(x,y,r*.334,0)
    def array(self):return np.array(self.img)
def build():
    printMask=Mask()
    printMask.type('Tap to Shazam',220.,256.61,172.5,22.,'Strong')
    listening=Mask()
    listening.type('Listening for music',220.,256.82,236.,23.,'Semibold')
    status=Mask()
    status.status()
    status.gear(397.5,90.16,12.2)
    return np.stack((printMask.array(),listening.array(),status.array()),axis=2)
def icons(g):
    image=build()
    h,w,c=image.shape
    tex=g.texture((w,h),c,image)
    tex.repeat_x=False;tex.repeat_y=False
    tex.build_mipmaps()
    return tex
if __name__=='__main__':
    img=build()
    out=cv.resize(img,(W,H),interpolation=cv.INTER_AREA)
    cv.imwrite(str(F/'status.png'),out)

