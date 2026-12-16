from master import *
from screen import proof
import balance,film,rail
from PIL import Image,ImageDraw,ImageFont
SAMPLES=[(95,720,455),(341,1453,635),(386,815,521),(470,969,521),(603,1093,605),(617,934,516),(1058,973,358),(1147,842,503),(1369,1387,682),(1472,755,250),(1644,1013,612),(1806,752,327),(2216,1024,482),(2294,987,812),(2377,804,624),(2489,1335,446)]
def shutter_tests():
    cell=432
    proof1=Image.new('RGB',(cell*4,4*265),'#100D1C')
    proof2=Image.new('RGB',(cell*4,4*265),'#100D1C')
    brush=ImageDraw.Draw(proof1);brush2=ImageDraw.Draw(proof2)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    for i,(f,x,y) in enumerate(SAMPLES):
        guard.budget(ROOT,10)
        fn=rail.act if f>=2367 else film.act
        img,n=exposure(fn,f,W,H,'master',True)
        still=Image.fromarray(cv2.cvtColor(np.asarray(img),cv2.COLOR_BGRA2RGB))
        left=min(max(0,x-cell//2),W-cell);top=min(max(0,y-122),H-243)
        px=i%4*cell;py=i//4*265
        proof1.paste(still.resize((cell,243),Image.Resampling.LANCZOS),(px,py))
        proof2.paste(still.crop((left,top,left+cell,top+243)),(px,py))
        for b in (brush,brush2):b.text((px+3,py+245),f'{f} ({n})',font=font,fill='#D8D2DF')
    proof1.save(ROOT/'style'/'shutter-A.jpg',quality=96,subsampling=0)
    proof2.save(ROOT/'style'/'edges-A.jpg',quality=96,subsampling=0)
def run():
    guard.budget(ROOT,10)
    balance.test()
    proof('rail',[2367,2371,2375,2380,2384,2390,2398,2405,2406,2411,2418,2424,2430,2445,2457,2472,2485,2495,2513,2579],416,4,'hover-B',832)
    proof('rail',[2385,2406,2450,2552],544,2,'hover-native-B',1920,True)
    p=export('film',2044,2057,'cuts/joint-test.mp4',1920,'master',native=True,validate=True)
    try:validate_stream(p,13)
    except AssertionError:print(json.dumps(inspect_file(p)['streams'],indent=1),flush=True)
    shutter_tests()
if __name__=='__main__':run()

