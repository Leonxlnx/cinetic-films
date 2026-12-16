"""Nova shortcuts. Compare the 80% in-content search field with its older width."""
from opening import *
def smaller(c,w,h):
    sea='#040B2D'
    rect(c,0,0,w,h,sea)
    with local(c,1.8,29.8,.902):
        background(c,w,h)
url_lens=lens(
 (0,640,349,2.403,0,0,0,960,540),
 (9,622,359,2.248,0,0,0,960,540),
 (26,550,392,1.932,-.16,.39,-.47,959,537),
 (43,539,404,1.858,-.04,.11,-.18,955,536),
 (65,540,405,1.839,0,0,0,953,538),
 (83,542,404,1.849,0,0,0,953,538),
 (88,543,404,1.854,0,0,0,953,538))
def preview(c,t,field=726.4):
    lens=home_lens if field==654 else url_lens
    xy=handmove(t,6,66,(923,535),(922,642),(733,596),GO_FILMS,1.19,1.87)
    on=(602.5<=xy[0]<=677.5 and 415<xy[1]<=518)
    pressed=tap(t,FIRST_CLICK,d=3.5)
    with local(c):
        mount(c,lens(t))
        x,y,w,h=content_box()
        with region(c,x,y,w,h):
            smaller(c,w,h)
            mx=w/2;my=h*.416
            icon(c,'logo',mx-60,my-83,64)
            icon(c,'word',mx+39,my-82,105*80/359,WHITE)
            lx=mx-field/2
            rect(c,lx,my-23,field,51,UI,27,.038,blur=9)
            rect(c,lx,my-26,field,52,WHITE,26)
            rect(c,lx+.5,my-25.5,field-1,51,'#CEC9DA',25.5,sw=1)
            icon(c,'search',lx+28,my,20,LABEL)
            label(c,'Search or enter address',lx+52,my,16,FADED)
            for i,(name,desc) in enumerate([('notes','Dive log'),('depth','Soundings'),('dive','Dive films'),('plankton','Plankton'),('map','Ocean map')]):
                tx=mx+(i-2)*87;ty=my+103
                hot=arrive(t,52,58,1.9) if i==2 else 0
                size=64+11*hot
                z=1-(pressed*.075 if i==2 else 0)
                with local(c,tx,ty-5.5*hot,z):
                    center_rect(c,0,1.5,size-1,size-1,'#241738',12,.035,blur=3)
                    center_rect(c,0,0,size,size,WHITE,12)
                    emblem(c,name,0,.4,35)
                if i==2:icon(c,'/global/icons/more.svg',tx+23.5,ty-29,16,TEXT,arrive(t,55,61,1.9))
                mid(c,desc,tx,ty+47,12.5,WHITE)
        pointer(c,*xy,'hand' if on else 'arrow',1.045,pressed,smooth(t,8,19))
def old_width(c,t):preview(c,t,654)
act=preview

