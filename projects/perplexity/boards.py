"""Small static boards for design reviews. Unrelated key poses only."""
from frame import *
import importlib

def page(ed,name,poses,width=560,cols=2,native=()):
    smallh=int(round(width*9/16))
    sheet=Image.new("RGB",(width*cols,smallh*ceil(len(poses)/cols)),(31,35,34))
    for j,(fn,f) in enumerate(poses):
        t=time.monotonic()
        if isinstance(fn,str):
            parts=fn.split('.')
            m=importlib.import_module(parts[0])
            fn=getattr(m,parts[1] if len(parts)>1 else 'draw')
        array=ed.sample(f,fn)
        t1=time.monotonic()
        im=Image.fromarray(array).convert("RGB")
        if j in native:
            im.save(P/'proofs'/f'{name}-{j}.png')
        v=im.resize((width,smallh),Image.Resampling.LANCZOS)
        sheet.paste(v,(j%cols*width,j//cols*smallh))
        print(name,j,'frame',f,fn.__name__,'draw',round(1000*(t1-t)),'ms','all',round(1000*(time.monotonic()-t)),flush=True)
    sheet.save(P/'proofs'/f'{name}.jpg',quality=96,subsampling=0)
def series(module,ts):
    return [(module,t) for t in ts]
def search_a(ed):
    page(ed,'open-b',series('opening',[74,144,153,170]),width=564)
    page(ed,'answer-a',series('answer',[266,289,351,467,501,557]),width=610)
def paper_film_a(ed):
    page(ed,'release-a',series('wetprint',[625,653,674,699,723,751,777,797]),width=558,native=[3])
def paper_film_b(ed):
    page(ed,'release-b',series('wetprint',[626,650,661,677,699,718,729,751,775,789]),width=554,native=[4,5])
def computer_a(ed):
    page(ed,'computer-a',series('computer',[812,848,879,964,1037,1107,1136,1184]),width=596,native=[4,5])
def study_a(ed):
    page(ed,'study-a',series('study',[1190,1278,1369,1387,1443,1517,1595,1684,1754,1810]),width=607,native=[3,8])
def split_b(ed):
    page(ed,'split-b',series('computer',[1047,1098,1112,1127,1149,1183]),width=569,native=[3])
def split_c(ed):
    page(ed,'split-c',series('computer',[1088,1105,1120,1133])+series('study',[1597,1777]),width=564)
def end_a(ed):
    page(ed,'end-a',series('finale',[2377,2432,2454,2483,2508,2528,2542,2600]),width=584,native=[1,2,4,5,7])
def closing_a(ed):
    page(ed,'return-a',series('return_to_subject',[1865,1922,1995,2075,2102,2150,2235,2317]),width=569,native=[5])
def end_b(ed):
    page(ed,'end-b',series('finale',[2432,2454,2483,2508,2528,2542]),width=624,native=[1,4])
def return_b(ed):
    page(ed,'return-b',series('return_to_subject',[1909,1953,2066,2070]),width=624)
if __name__=="__main__":
    width=int(sys.argv[1]) if len(sys.argv)>1 else 1280
    ed=Edit(width,2 if width>=1920 else 1)
    for name in sys.argv[2:] or ['search_a','paper_film_a']:
        globals()[name](ed)
    ed.close()

