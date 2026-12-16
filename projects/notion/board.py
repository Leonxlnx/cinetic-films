"""Read the actual encoded frames at beat coordinates into a compact review board."""
from press import *
import argparse,json,subprocess
from fractions import Fraction

def pick(video,beats,target='prev/sheet.jpg',width=330,columns=4,start=0):
    source=HERE/video
    metadata=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
             '-show_entries','stream=nb_frames,avg_frame_rate,color_space','-of','json',str(source)]))
    stream=metadata['streams'][0]
    fps=float(Fraction(stream['avg_frame_rate']))
    count=int(stream['nb_frames'])
    lookup={}
    for i,b in enumerate(beats):
        n=min(max(0,round((.14+b*60./105-start)*fps)),count-1)
        lookup.setdefault(n,[]).append((i,b))
    h=round(width*9/16);rows=int(ceil(len(beats)/columns));step=width+8;side=h+31
    sheet=np.full((rows*side+5,columns*step+4,3),23,'u1')
    # A direct Rec. 709 decode prevents a 601 fallback from shifting the art.
    matrix='in_color_matrix=bt709:' if stream.get('color_space')=='bt709' else ''
    select='+'.join(f'eq(n\\,{j})' for j in sorted(lookup))
    filt=f'select={select},scale={width}:{h}:{matrix}out_range=full:flags=lanczos,format=bgr24'
    proc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-i',str(source),
        '-map','0:v:0','-filter_threads','2','-vf',filt,'-fps_mode','passthrough',
        '-threads','1','-f','rawvideo','-'],stdout=subprocess.PIPE)
    try:
        for j in sorted(lookup):
            guard.budget(HERE)
            buf=proc.stdout.read(h*width*3)
            if len(buf)!=h*width*3:raise RuntimeError('Unexpected end at '+str(j))
            frame=np.frombuffer(buf,np.uint8).reshape((h,width,3))
            for i,b in lookup[j]:
                x=8+(i%columns)*step;y=6+(i//columns)*side
                sheet[y:y+h,x:x+width]=frame
                t=f'{start+j/fps:.2f} s     {b:g} b     f{round(start*fps)+j:04d}'
                cv.putText(sheet,t,(x+2,y+h+17),cv.FONT_HERSHEY_SIMPLEX,.41,(207,202,199),1,cv.LINE_AA)
    finally:
        proc.stdout.close()
        result=proc.wait()
    if result:raise RuntimeError('Frame extraction failed.')
    if not cv.imwrite(str(HERE/target),sheet,[cv.IMWRITE_JPEG_QUALITY,94]):
        raise IOError(target)
    print(target)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('video')
    p.add_argument('--out',default='prev/sheet.jpg')
    p.add_argument('--beat',type=float,nargs='*')
    p.add_argument('--width',type=int,default=330)
    p.add_argument('--columns',type=int,default=4)
    p.add_argument('--start',type=float,default=0.)
    a=p.parse_args()
    pick(a.video,a.beat or [-.21,.84,1.66,4.07,5.70,6.18,7.86,9.12,11.67,12.37,14.2,15.72,
        16.2,18.1,19.5,21.5,23.4,25.4,26.5,27.3,28.8,29.43,30.7,32.,
        32.8,34.4,36.8,37.99,38.2,39.73,41.18,42.6,44.4,45.93,46.6,47.52,
        48.1,49.35,51.26,53.,55.5,57.4,59.,61.,62.7,63.96,64.8,66.5,
        67.5,68.35,69.36,71.5,72.8,74.1,75.21,76.26,76.67,77.1,77.78,81.89],a.out,a.width,a.columns,a.start)

