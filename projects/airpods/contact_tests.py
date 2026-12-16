"""Side-by-side 1080 product crops. Camera and pose are held constant per row."""
from cut import *
from PIL import ImageDraw

def compare(master,name,beats,region,scale=.48):
    x0,y0,x1,y1=region
    w=round((x1-x0)*scale);h=round((y1-y0)*scale)
    sheet=Image.new('RGB',(3*(w+6)+6,len(beats)*(h+28)+6),(12,12,14))
    draw=ImageDraw.Draw(sheet)
    for k,b in enumerate(beats):
        for j,g in enumerate((.0,.93,1.21)):
            budget(HERE)
            master.pods.gain=g
            i=Image.fromarray(np.ascontiguousarray(master.frame(b*BEAT))).crop(region)
            x=6+j*(w+6);y=6+k*(h+28)
            sheet.paste(i.resize((w,h),Image.Resampling.LANCZOS),(x,y))
            draw.text((x,y+h+3),f'{b:.2f}     {g:.2f}',(204,205,206))
    sheet.save(CHECK/name)
if __name__=='__main__':
    film=Film(1920,4)
    compare(film,'dock.png',[74.8,75.2,75.76,76.4,77.79,78.16],(518,216,1402,734),.54)
    compare(film,'duet.png',[57.42,58.4,59.86],(548,264,1396,789),.54)
