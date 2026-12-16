"""The fictional web journal. Text metrics match the editor inspector."""
from press import *
SITE_W=1200.
SITE_H=756.
PAGE=0xFFEFCE
INK=0x210C07
TEXT_INK=0xE42A0B
FONT_SIZE=182.
SPACING=-.02
ARTICLE_WIDTH=735.
ARTICLE_X=9.
ARTICLE_Y=92.
CONTENT='to write.'
BASELINE=624.
TEXT_X=67.
def plate_rect():
    return (ARTICLE_X,ARTICLE_Y,ARTICLE_WIDTH,ARTICLE_WIDTH*9/16)
def issue_header(c):
    title(c,47,26,118,46,INK)
    label(c,'Water in stone',600,29,30,INK,.5,'Italic')
    label(c,'Index',1119,39,19,INK,1)
    line(c,1131,43,1153,43,2,INK);line(c,1131,52,1153,52,2,INK)
    line(c,47,89,1153,89,1.8,INK)
def issue_footer(c):
    line(c,47,665,1153,665,1.8,INK)
    label(c,'Field journal',47,690,19,INK)
    label(c,'Issue No. 1',600,690,19,INK,.5)
    label(c,'Next',1116,690,19,INK,1)
    arrow(c,1141,699,23,INK,90)
def type_box(k='Text',text=CONTENT):
    w=width(text,FONT_SIZE,k,SPACING)
    return (TEXT_X,BASELINE-FONT_SIZE*.788,w,FONT_SIZE*.97)
def word(c,k='Text',text=CONTENT,i=TEXT_INK,o=1.):
    txt(c,text,TEXT_X,BASELINE,FONT_SIZE,i,k,SPACING,0,o=o,base=0.)
def impression(c,tone=0):
    x,y,w,h=plate_rect()
    xf(c,x,y,w/1920.)
    layout(c,False,(TEXT_INK,INK))
    c.restore()
def article(c,k='Text',text=CONTENT,show=True,detail=1080,typing=False):
    rr(c,0,0,SITE_W,SITE_H,0,PAGE)
    issue_header(c);issue_footer(c)
    crop(c,plate('walls','slate',detail),757,115,396,522,1.02,.52,.56)
    impression(c)
    if show:word(c,k,text)
    if typing:
        x=TEXT_X+width(text,FONT_SIZE,k,SPACING)
        line(c,x+3,BASELINE-FONT_SIZE*.82,x+3,BASELINE+FONT_SIZE*.085,2.8,BLUE)
def articles(c,k='Text'):
    c.clear(color(0x171717))
    xf(c,120,11,1.4);article(c,k)
    c.restore()
if __name__=='__main__':
    tiles=[]
    for k in ('Text','Roman'):
        pic,c=sheet(768);articles(c,k)
        tiles.append(pixels(pic))
    encode(S/'article.jpg',np.vstack(tiles))
