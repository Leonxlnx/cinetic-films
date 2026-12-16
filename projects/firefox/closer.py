"""Listen to and see the changed last movement. Check high-speed controls."""
from master import *
import film
from PIL import Image,ImageDraw,ImageFont
ANCHORS=[
 (95,720,455),(341,1453,635),(383,1251,481),(617,934,516),
 (628,1038,571),(774,637,690),(1468,755,250),(1644,1013,612),
 (1937,266,929),(1978,995,727),(2161,1413,582),(2176,1085,741),
 (2188,1044,738),(2216,1024,482),(2377,804,624),(2481,1256,519)]
def inspect_motion():
    cell=432
    proof1=Image.new('RGB',(cell*4,4*265),'#100D1C')
    proof2=Image.new('RGB',(cell*4,4*265),'#100D1C')
    brush=ImageDraw.Draw(proof1);brush2=ImageDraw.Draw(proof2)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    for i,(f,x,y) in enumerate(ANCHORS):
        guard.budget(ROOT,10)
        before=time.monotonic()
        img,n=exposure(film.act,f,W,H,'master',True)
        still=Image.fromarray(cv2.cvtColor(np.asarray(img),cv2.COLOR_BGRA2RGB))
        left=min(max(0,x-cell//2),W-cell);top=min(max(0,y-122),H-243)
        px=i%4*cell;py=i//4*265
        proof1.paste(still.resize((cell,243),Image.Resampling.LANCZOS),(px,py))
        proof2.paste(still.crop((left,top,left+cell,top+243)),(px,py))
        for b in (brush,brush2):b.text((px+3,py+245),f'{f} ({n})',font=font,fill='#D8D2DF')
        print(f'{f} {n} exposure(s) {time.monotonic()-before:.2f} seconds',flush=True)
    proof1.save(ROOT/'style'/'shutter-B.jpg',quality=96,subsampling=0)
    proof2.save(ROOT/'style'/'edges-B.jpg',quality=96,subsampling=0)
def review_tail(path,whole=False):
    guard.budget(ROOT,10)
    cap=cv2.VideoCapture(str(path),cv2.CAP_FFMPEG,[cv2.CAP_PROP_N_THREADS,1]) if hasattr(cv2,'CAP_PROP_N_THREADS') else cv2.VideoCapture(str(path))
    if not cap.isOpened():raise RuntimeError('No video')
    if whole:cap.set(cv2.CAP_PROP_POS_FRAMES,1883)
    selected=[1883,1926,1927,1937,1948,1970,1977,1981,
              1997,2018,2022,2023,2032,2045,2056,2103,
              2151,2159,2164,2170,2179,2180,2181,2182,
              2191,2204,2217,2238,2271,2324,2361,2367,
              2373,2390,2405,2406,2421,2445,2452,2474,
              2476,2479,2481,2485,2491,2498,2506,2550,
              2592,2614,2615,2616,2617,2633,2686,2699]
    gw=294;gh=165;cols=8
    board=Image.new('RGB',(cols*(gw+2)-2,7*(gh+19)),'#130F1F')
    brush=ImageDraw.Draw(board)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',13)
    f=1883;prev=None;repeats=[]
    while True:
        valid,im=cap.read()
        if not valid:break
        if prev is not None and np.array_equal(prev,im):repeats.append(f)
        prev=im
        if f in selected:
            x=(selected.index(f)%cols)*(gw+2);y=(selected.index(f)//cols)*(gh+19)
            view=Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2RGB)).resize((gw,gh),Image.Resampling.LANCZOS)
            board.paste(view,(x,y));brush.text((x+3,y+gh+1),f'{f}',font=font,fill='#D8D2DF')
        f+=1
    cap.release()
    print('Last index',f-1,'frame repeats',repeats,flush=True)
    assert f==2700
    board.save(path.with_name('tail-02.jpg'),quality=94,subsampling=0)
if __name__=='__main__':
    inspect_motion()
    # One scored proof covers the complete edit and all of the new movement.
    # Only the inspection board needs a separate look at the final passage.
    from production import rehearsal
    rehearsal()
    review_tail(ROOT/'cuts'/'rough-02.mp4',whole=True)

