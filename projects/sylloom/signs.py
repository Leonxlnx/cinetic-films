"""Sketching small relationships for a stroke that has two tempos."""
from stage import *

def drawmark(c,j,bg,a,b):
    if j==0:
        p=curve((92,15),(35,15),(6,15,6,56,35,56),(44,56))
        q=curve((8,85),(65,85),(94,85,94,44,65,44),(56,44))
        line(c,p,a,19)
        line(c,q,b,19)
    if j==1:
        p=curve((88,14),(37,14),(7,14,7,50,37,50),(63,50),(93,50,93,86,63,86),(12,86))
        q=curve((20,86),(36,86,64,14,80,14))
        line(c,p,a,18)
        line(c,q,bg,28)
        line(c,q,b,18)
        line(c,arcseg(p,.13,.86),bg,29)
        line(c,arcseg(p,.13,.86),a,18)
    if j==2:
        p=curve((4,42),(14,20,28,16,43,35),(57,55),(69,75,85,72,96,46))
        q=curve((4,59),(13,85,36,85,48,54),(53,44),(66,12,84,15,96,36))
        line(c,q,b,17)
        line(c,p,bg,27)
        line(c,p,a,17)
    if j==3:
        p=curve((91,20),(31,20),(9,20,9,47,31,47),(65,47),(91,47,91,80,65,80),(6,80))
        q=curve((1,58),(14,58,18,80,35,80),(65,80),(91,80,91,47,65,47),(31,47),(9,47,9,20,31,20),(70,20),(83,20,88,37,97,37))
        line(c,q,b,13)
        line(c,p,a,20,cap='butt')
    if j==4:
        p=curve((16,56),(3,21,32,1,55,18),(82,41))
        q=curve((84,44),(97,79,68,99,45,82),(18,59))
        line(c,p,a,21);line(c,q,b,21)
        line(c,curve((29,41),(71,59)),a,15)
    if j==5:
        p=curve((12,77),(37,77),(68,77,32,23,63,23),(88,23))
        q=curve((88,77),(63,77),(32,77,68,23,37,23),(12,23))
        line(c,q,b,23);line(c,arcseg(p,.09,.91),bg,35);line(c,p,a,23)
    if j==6:
        p=curve((86,15),(37,15),(6,15,6,50,37,50),(58,50),(85,50,85,85,58,85),(14,85))
        q=curve((10,51),(26,51,29,71,42,71),(66,71))
        line(c,p,a,17)
        line(c,curve((14,85),(58,85),(88,85,88,50,58,50),(48,50)),b,17)
        line(c,curve((48,50),(57,50)),bg,17,cap='butt')
    if j==7:
        q=curve((8,76),(22,76,33,63,42,48),(50,36),(59,23,72,16,89,16))
        p=curve((11,16),(31,16,40,26,52,49),(64,72,75,83,89,83))
        line(c,p,a,21);line(c,q,bg,34);line(c,q,b,21)
    if j==8:
        # Flat woven S, one side of the return is invisible.
        p=curve((78,12),(37,12),(8,12,8,50,37,50),(63,50),(92,50,92,88,63,88),(22,88))
        q=curve((14,70),(33,70,42,30,61,30),(86,30))
        line(c,q,b,14);line(c,p,bg,29);line(c,p,a,19)
    if j==9:
        p=curve((88,16),(55,16),(32,16,32,28,32,50),(32,72,32,84,10,84))
        q=curve((90,16),(68,16,68,28,68,50),(68,72,68,84,45,84),(12,84))
        line(c,p,a,21);line(c,q,b,21)
    if j==10:
        p=curve((86,15),(37,15),(6,15,6,50,37,50),(49,50))
        q=curve((14,85),(63,85),(94,85,94,50,63,50),(51,50))
        line(c,p,a,18);line(c,q,b,18)
        line(c,curve((47,42),(53,58)),bg,7,cap='square')
    if j==11:
        p=curve((90,12),(56,12),(27,12,27,51,0,51))
        q=curve((10,88),(44,88),(73,88,73,49,100,49))
        r=curve((5,51),(33,51,25,88,60,88),(85,88))
        v=curve((95,49),(67,49,75,12,40,12),(15,12))
        line(c,p,a,17);line(c,q,a,17);line(c,r,bg,28);line(c,v,bg,28);line(c,r,b,17);line(c,v,b,17)
def marks(c):
    palette=[(PAPER,PURPLE,INK),(INK,LILAC,YOLK),(LILAC,INK,SNOW),(YOLK,INK,CLAY)]
    for j in range(12):
        bot=(j//4)*320;left=(j%4)*420
        bg,a,b=palette[j%4]
        rect(c,left,bot,left+420,bot+320,bg)
        with local(c,left+145,bot+22,1.3):drawmark(c,j,bg,a,b)
        with local(c,left+49,bot+203,.69):drawmark(c,j,bg,a,b)
        say(c,'Sylloom',left+244,bot+240,66,SNOW if bg==INK else INK,555,-.048)
if __name__=='__main__':still(marks,'marks.png',1,1680,960)
