from ui import *
from lens import Camera
import cv2
cv2.setNumThreads(1)
def frame(i):
    if i==0:return Image.open('proofs/pearls-1.jpg').convert('RGB')
    a,s,c=plate()
    if i==1:
        with local(c,960,574,2.77):
            mark(c,0,-157,177,'wordmark')
            c.translate(-WIDTH/2,-90)
            composer(c,QUESTION,photo=square,active=1)
            pointer(c,WIDTH-35,175,'arrow',1.25)
    elif i==2:
        with local(c,960,549,3.98):
            c.translate(-200,-122)
            tabs(c,0,400)
            caption(c,QUESTION,400-198,60,198)
            activity(c,2,114,'Searching the web')
            for j,string in enumerate(['how soap bubbles reflect light','why soap bubble colors move','what happens as a soap film drains']):
                ty=157+j*29
                icon(c,'search',24,ty,MUTE,z=.94)
                txt(c,string,44,ty,14,INK,433)
            line(c,8,136,8,225,HAIR,1)
    elif i==3:
        with local(c,960,480,3.91):
            c.translate(-190,0)
            caption(c,QUESTION,380-198,-70,198)
            activity(c,1,-17,'Completed 3 steps',0)
            w=txt(c,'The film gets thinner at the top.',0,27,17.1,INK,450)
            inline(c,w+9,27,'web.physics.ucsb',1)
            txt(c,'That changes which colors you see.',0,55,17.1,INK,450)
            actions(c,8,105)
    elif i==4:
        with local(c,930,535,5.1):
            c.translate(-174,0)
            activity(c,1,-46,'Completed 3 steps',0)
            w=width(CLAIM,17.1,450)
            rect(c,0,-10,w,23,'#b3d6fd')
            txt(c,CLAIM,0,2,17.1,INK,450)
            inline(c,w+9,2,'web.physics.ucsb',1)
            txt(c,'That changes which colors you see.',0,30,17.1,INK,450)
            actions(c,8,79)
            check_menu(c,174,-34)
            pointer(c,265,-31,'hand',.97)
    elif i==5:
        with local(c,960,532,2.88):
            c.translate(-275,-209)
            sources(c)
            pointer(c,489,212,'arrow')
    elif i==6:
        with local(c,960,545,3.23):
            c.translate(-WIDTH/2,-62)
            composer(c,FOLLOW,h=116,attach=False,v=1,send=1,caret=1)
            pointer(c,232,92,'hand',1.22)
    elif i==7:
        with local(c,960,562,2.14):
            c.translate(-301,-188)
            caption(c,FOLLOW,294,-35,306)
            result(c,0,0,600,378,photo=picture('proofs/pearls-3.jpg'))
            with local(c,296,352,.31):
                dial(c,476)
            pointer(c,558,17,'hand')
    elif i==8:
        c.drawImage(picture('proofs/pearls-0.jpg'),0,-78)
        rect(c,0,950,1920,130,'#04080a')
        with local(c,960,976):
            dial(c,513)
            pointer(c,103,7,'hand',2.45)
    elif i==9:
        c.drawImage(picture('proofs/render-2.jpg'),0,0)
    elif i==10:
        c.drawImage(picture('proofs/pearls-4.jpg'),0,-98)
        rect(c,0,935,1920,145,'#04080a')
        with local(c,960,963):
            dial(c,268)
            pointer(c,250,6,'hand',2.45)
    elif i==11:
        c.clear(color(DARK))
        mark(c,960,537,427,'vertical-lockup',SNOW)
    return Image.fromarray(a).convert('RGB')
def dial(c,n):
    x=0
    txt(c,'Thickness',-579,0,42,SNOW,448)
    rect(c,-334,-3.3,630,6.6,'#626565',3.3)
    v=(n-50)/650
    rect(c,-334,-3.3,630*v,6.6,SNOW,3.3)
    disc(c,-334+630*v,0,18,SNOW)
    txt(c,str(n)+' nm',352,0,42,SNOW,448)
    icon(c,'play',589,0,SNOW,z=2.69)
if __name__=="__main__":
    b=Image.new("RGB",(1920,1620))
    im=Image.open('proofs/pearls-1.jpg').convert('RGB')
    square=image(np.array(im.crop((440,20,1480,1060)).resize((340,340),Image.Resampling.LANCZOS).convert('RGBA')))
    for i in range(12):
        im=frame(i)
        b.paste(im.resize((640,360),Image.Resampling.LANCZOS),(i%3*640,i//3*366))
        im.save('proofs/board-%d.jpg'%i,quality=94,subsampling=0)
    b.crop((0,0,1920,1458)).save("proofs/board-a.jpg",quality=95,subsampling=0)
