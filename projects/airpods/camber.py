"""Compare silhouette clearance across the folded glass’s turning point."""
from cut import *
from PIL import Image,ImageDraw
OPTIONS=[(.0,.0,.0),(.07,.77,-.32),(.38,.47,-.67),(-.21,-.51,-.26),
         (-.41,.03,.87),(.26,-.77,.41),(.42,-.19,-.17)]
def board(width=400):
    film=Film(width*6//5,4)
    h=int(width*9/16)
    frames=[1772,1813,1835,1859]
    out=Image.new('RGB',(len(frames)*(width+8)+8,len(OPTIONS)*(h+28)+8),(13,14,16))
    pen=ImageDraw.Draw(out)
    glass=film.scorestage.glass
    for i,angle in enumerate(OPTIONS):
        glass.camber=angle
        for j,k in enumerate(frames):
            budget(HERE)
            a=film.frame(k/60.)
            f=Image.fromarray(np.ascontiguousarray(a))
            x=8+(width+8)*j;y=8+i*(h+28)
            out.paste(f.resize((width,h),Image.Resampling.LANCZOS),(x,y))
            pen.text((x+1,y+h+3),f'{chr(65+i)}      f{k}     '+str(angle),fill=(191,193,201))
    out.save(HERE/'refrain-f'/'camber.jpg',quality=94)
if __name__=='__main__':board()
