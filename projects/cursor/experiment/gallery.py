"""Side-by-side phone-size contact sheets. No interaction with the release."""
from up import *
from PIL import Image,ImageDraw,ImageFont
import io
def face(size=14):
    return ImageFont.truetype('assets/ibm.ttf',size)
def shot(b,f,key,w):
    b.c.clear(color(PAPER))
    draw(b.c,f,key)
    snap=b.surface.makeImageSnapshot()
    src=Image.frombytes("RGBA",(b.w,b.h),snap.tobytes(),"raw","BGRA").convert('RGB')
    return src.resize((w,round(w*9/16)),Image.Resampling.LANCZOS)
def compare(name,frames,versions='ABC',w=320,per=2):
    b=Board(w*2)
    h=round(w*9/16)
    gap=8
    block=(w+gap)*len(versions)
    out=Image.new('RGB',(per*block+gap,(h+29)*ceil(len(frames)/per)+gap),0x111111)
    dd=ImageDraw.Draw(out)
    tx=face()
    for i,f in enumerate(frames):
        for j,key in enumerate(versions):
            x=(i%per)*block+gap+(w+gap)*j
            y=i//per*(h+29)
            dd.text((x+4,y+4),key+"   "+str(f),fill="#efdcae" if key=='B' else "#b8d7dc" if key=='C' else "#bfbfba",font=tx)
            out.paste(shot(b,f,key,w),(x,y+27))
    out.save(EX/(name+'.jpg'),quality=98,subsampling=0)
    print(name,out.size,pulse())
def story(name,frames,key,per=4,w=320):
    compare(name,frames,key,w,per)
if __name__=="__main__":
    gated()
    base=sys.argv[1]
    compare(base+'1',[1054,1064,1092,1099,1113,1124,1134,1140,1148,1155],per=2)
    compare(base+'2',[1160,1166,1178,1194,1201,1207,1215,1223,1225,1250],per=2)
    story(base+'-leap',[*range(1118,1166,2)],'B')
    story(base+'-fold',[*range(1101,1140,2),*range(1141,1183,2),*range(1191,1217,2)],'C',6)
