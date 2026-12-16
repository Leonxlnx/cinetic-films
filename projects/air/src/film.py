from takes import *
# Project rate 60p. Clip timecodes are expressed as frames.
DURATION=375
NAMES=['Amber','Pearl','Detail','Azure']
# The trimmed Azure lasts five seconds. The animation lead-ins on the other two movies are marked off in the Browser.
LENGTH=[300,240,180,300]
MARK_IN=[50,45,0,0]
MARK_OUT=[300,240,75,300]
STARTS=[125,180,0,75]
GAIN=1.85
def clip(index,frame,grade=1.):
 t=(max(.0,min(float(LENGTH[index]-1),frame))+(60. if index==3 else 0.))/60.
 return subject(index,t,grade,alone=False)
def models(frame,layers=3,grade=GAIN):
 if frame<75:return (clip(2,frame),)
 items=[clip(3,frame-75)]
 for idx in [0,1]:
  if layers & (1<<idx) and frame>=STARTS[idx]:
   items.append(clip(idx,frame-STARTS[idx]+MARK_IN[idx],grade))
 return items
def output_frame(rt,frame,layers=3,grade=GAIN,gpu=False):
 group=models(frame,layers,grade)
 if frame<75:
  top='F2F9FF';base='EAF1FD'
 else:
  top='FAFCFF';base='DFEBF8'
 return rt.draw(group,time=(frame+(0 if frame<75 else -15))*.34/60.,top=top,base=base,gpu=gpu)
def output_clip(rt,index,frame):
 m=clip(index,frame)
 top=['222222','222222','F2F9FF','FAFCFF'][index]
 base=['121212','121212','EAF1FD','DFEBF8'][index]
 return rt.draw((m,),time=(frame+(60 if index==3 else 0))*.34/60,top=top,base=base,shadow=index>=2)
def length(i):
 return MARK_OUT[i]-MARK_IN[i]
def at(i,f):return MARK_IN[i]+f-STARTS[i]
def sheet():
 guard.budget(proj)
 rt=Wings(960,540,samples=2)
 times=[0,24,52,74,75,92,114,124,134,148,174,180,189,207,229,247,261,274,287,309,332,358,368,374]
 imgs=[]
 for j,f in enumerate(times):
  arr=output_frame(rt,f)
  imgs.append(arr)
  if f in [229,261,309,358]:save(arr,proof/f'film-{f}.png')
  if len(imgs)==8 or j==len(times)-1:
   assemble(imgs,f'film{j//8}',536);imgs=[]
 for i,fr in enumerate([.267,.236,.45,1.27]):
  arr=image(rt,i,fr,alone=True)
  imgs.append(arr)
 assemble(imgs,'media-check',536)
 a=output_frame(rt,238,3,1.);b=output_frame(rt,238,3,GAIN)
 assemble([a,b],'grade-check',640)
 print('Tested',guard.report(proj),flush=True)
def generate():
 guard.budget(proj)
 rt=Wings(1920,1080,samples=2)
 for i,fr in enumerate([.267,.236,.45,1.27]):
  a=image(rt,i,fr,alone=True)
  save(a,assets/(NAMES[i]+'.png'))
 for i in range(8):
  a=image(rt,3,.43+i*.86)
  save(cv.resize(a,(512,288),interpolation=cv.INTER_AREA),assets/f'ql{i}.png')
 rt=Wings(352,198,ctx=rt.ctx,samples=2)
 for i in range(4):
  n=24 if i!=2 else 16
  frames=[]
  for j in range(n):
   fr=.5*LENGTH[i]/n+j*LENGTH[i]/n
   frames.append(output_clip(rt,i,fr))
  im=np.vstack([np.hstack(frames[k:k+4]) for k in range(0,n,4)])
  save(im,assets/f'roll{i}.png')
  print('Plate',i,im.shape,guard.report(proj),flush=True)
@lru_cache(4)
def cells(i):
 file=assets/f'roll{i}.png'
 if not file.exists():return [stills()[i]]
 a=np.array(Image.open(file))
 h,w=a.shape[:2];step=w//4
 return [skimage(a[y:y+198,x:x+step]) for y in range(0,h,198) for x in range(0,w,step)]
def cell(i,fr):
 seq=cells(i)
 return seq[int(clip0(fr/LENGTH[i])*len(seq))]
def clip0(x):return min(.99999,max(.0,x))
if __name__=='__main__':
 sheet()
 if '--generate' in sys.argv:generate()
