"""Read the approach, contact and answer for each of the four product clicks."""
from readout import D,Image,ImageDraw,guard,cv,np,r
from timing import PRESS,EXPORT,OPEN,CHOOSE,FPS,N
import sys
def source(name):
    proof=D/'prev'/f'{name}.mp4'
    if not proof.exists():proof=D/'out'/'masters'/f'{name}.mp4'
    if not proof.is_file():raise FileNotFoundError(name)
    return proof
def compare(name,subtitle,windows,labels,width=272):
    film=source(name)
    folder=D/'prev'/f'{name}-review'
    folder.mkdir(exist_ok=True,parents=True)
    capture=cv.VideoCapture(str(film),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
    per_row=len(windows[0])
    h=round(width*9/16)
    stride=h+19
    board=Image.new('RGB',(per_row*(width+2)-2,len(windows)*stride),(22,25,30))
    note=ImageDraw.Draw(board)
    current=0
    try:
        for i,sequence in enumerate(windows):
            for j,f in enumerate(sequence):
                guard.budget(D)
                if f>=N:raise IndexError(f)
                if current>f or f-current>70:capture.set(cv.CAP_PROP_POS_FRAMES,f)
                else:
                    for tick in range(f-current):
                        if not capture.grab():raise RuntimeError('Missing picture')
                ok,picture=capture.read()
                current=f+1
                if not ok or int(capture.get(cv.CAP_PROP_POS_FRAMES))!=current:raise RuntimeError('Frame index mismatch')
                x=j*(width+2);y=i*stride
                q=cv.resize(picture,(width,h),interpolation=cv.INTER_AREA)
                board.paste(Image.fromarray(q[:,:,::-1]),(x,y))
                note.text((x+4,y+h+1),f'{f}   {labels[i]}',fill=(219,226,240))
    finally:capture.release()
    result=folder/(subtitle+'.png')
    board.save(result)
    print(result,flush=True)
def clicks(name):
    offsets=(-22,-7,0,7,23)
    windows=[[round(t*FPS)+d for d in offsets] for t in (PRESS,EXPORT,OPEN,CHOOSE)]
    compare(name,'contacts',windows,('Send','Export to Sheets','Open Sheets','Select row 2'))
def passages(name):
    windows=((148,157,166,173,179),(213,245,342,360,394),
             (515,526,536,542,549),(596,603,610,615,623),
             (1029,1043,1054,1109,1123),(1645,1663,1686,1714,1732),
             (1748,1755,1765,1776,1793),(1834,1843,1853,1864,1878),
             (2156,2159,2161,2165,2169),(2258,2269,2277,2288,2297),
             (2357,2371,2384,2396,2416),(2534,2541,2549,2557,2569))
    labels=('Counter','Kick and wave','Frequency','Plain text','First show','Three columns',
            'First print','Into the sheet','Return of the row','Twelve strips',
            'Closing line','Four rules')
    compare(name,'transitions',windows,labels,224)
if __name__=='__main__':
    if len(sys.argv)>2 and sys.argv[2]=='--transitions':passages(sys.argv[1])
    else:clicks(sys.argv[1])
