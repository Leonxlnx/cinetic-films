"""Compare native movement, contact and seam crossing on identical motion samples."""
import sys, subprocess as sp, json, csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
cv.setNumThreads(1)
D=S/'return-proof'
start=1967
count=180
moments=[1982,1995,2014,2024,2031,2035,2037,2041,2046,2056,2067,2082,2094,2099,2106,2124]
marks=[2032,2034,2036,2038,2040,2042,2045,2056,2098,2099,2100,2101]
sheet=np.zeros((8*207-4,4*364-4,3),np.uint8)
sheet.fill(43)
pairs={}
crop={}
def read(leg):
    src=D/(leg+'.mp4')
    st=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(src)]))['streams']
    assert st[0]['color_space']==st[0]['color_transfer']==st[0]['color_primaries']=='bt709' and st[0]['color_range']=='tv'
    print(leg,st[0]['r_frame_rate'],st[0]['nb_frames'],st[1]['duration'],flush=True)
    p=sp.Popen(['ffmpeg','-v','error','-threads','2','-i',str(src),'-an','-filter_threads','1','-vf','scale=in_range=tv:in_color_matrix=bt709:out_range=pc:flags=bicubic,format=rgb24','-pix_fmt','rgb24','-f','rawvideo','pipe:1'],stdout=sp.PIPE)
    rows=[]
    for j in range(count):
        guard.budget(ROOT)
        data=np.frombuffer(p.stdout.read(1920*1080*3),np.uint8)
        f=j+start
        im=data.reshape((1080,1920,3))
        if f in moments:
            k=moments.index(f)
            x=(k%4)*364
            y=(k//4*2+int(leg=='C'))*207
            sheet[y:y+203,x:x+360]=cv.resize(im,(360,203),interpolation=cv.INTER_AREA)
        if f in marks:
            if f<2080:
                cx=1100 if f<2044 else 816
                crop[(leg,f)]=im[175:815,cx-415:cx+415].copy()
            else:crop[(leg,f)]=im[290:790,545:1375].copy()
        if f in (2014,2036,2042,2099):
            cv.imwrite(str(D/(leg+'-native-%04d.png'%f)),im[:,:,::-1])
        if 1999<=f<=2087:
            # At this size the only yellow surface is the felt.
            thumb=cv.resize(im,(480,270),interpolation=cv.INTER_AREA)
            mask=cv.inRange(thumb,(119,140,0),(255,255,180))
            mask[cv.subtract(thumb[:,:,1],thumb[:,:,2])<61]=0
            mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((6,6),np.uint8))
            ys,xs=np.where(mask)
            if len(ys):
                w=4*(np.percentile(xs,99.95)-np.percentile(xs,.05)+1)
                h=4*(np.percentile(ys,99.95)-np.percentile(ys,.05)+1)
                rows.append([f,round(xs.mean()*4,1),round(ys.mean()*4,1),round(w),round(h),round(w/h,3)])
    if p.wait()!=0:raise ValueError(src)
    with (D/(leg+'-path.csv')).open('w',newline='') as fp:
        out=csv.writer(fp)
        out.writerow(('frame','center x','center y','width','height','aspect'))
        out.writerows(rows)
    print(leg,'positions',[[float(v) for v in r] for r in rows if r[0] in (2014,2030,2036,2037,2042,2056)],flush=True)
for leg in 'AC':read(leg)
for i,f in enumerate(marks):
    q=np.concatenate([crop[('A',f)],np.full((crop[('A',f)].shape[0],4,3),42,np.uint8),crop[('C',f)]],axis=1)
    cv.imwrite(str(D/('pair-%04d.png'%f)),q[:,:,::-1])
cv.imwrite(str(D/'return-choices.jpg'),sheet[:,:,::-1],[cv.IMWRITE_JPEG_QUALITY,96])
fx='[0:v]scale=360:202:flags=lanczos,setsar=1,format=yuv420p[a];[1:v]scale=360:202:flags=lanczos,setsar=1,format=yuv420p[b];[a][b]hstack=inputs=2,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]'
sp.run(['ffmpeg','-v','error','-threads','2','-i',str(D/'A.mp4'),'-threads','2','-i',str(D/'C.mp4'),'-filter_complex_threads','1','-filter_complex',fx,'-map','[v]','-map','0:a:0','-c:a','copy','-c:v','libx264','-preset','fast','-threads','3','-crf','13','-y',str(D/'phone.mp4')],check=True)
