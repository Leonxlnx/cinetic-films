"""Follow the three colored words in the delivered moving type.

The clock is the film’s, even in the eight-second proofs. For each word take
the location of the actual dark ink in the encoded luma. Use the composition
to pick the search window only. Read chroma from the Cb plane independently.
"""
import bench as b
from PIL import Image,ImageDraw,ImageFont
import json,numpy as np,math,sys,os
from functools import lru_cache

A=1785
Z=1855
TAPS=(1802,1821,1848)
DEEP='#193997'
INK='#14211e'
GREY='#4a5f58'
PAPER='#f6f7ed'
TINTS=('#0952d9','#006f65','#b0480b')
NAMES=('loop,','the','two')

@lru_cache(28)
def rig(size):return ImageFont.truetype(str(b.path('assets/inter.ttf')),size)

def monitor(d,t,data):
 if not A<=t<Z:return None
 from edits import words
 Y=data[:d.height]
 cb=data[d.height:].reshape(2,d.height//2,d.width//2)[0]
 scale=d.width/1920
 row=[]
 for expected,reading in zip(NAMES,list(words(t,d.variant=='B'))[6:9]):
  assert reading.word.text==expected
  x,y,r,v=reading.bounds
  l=math.floor(x*scale)-1
  u=math.floor(y*scale)-1
  k=math.ceil(r*scale)+1
  z=math.ceil(v*scale)+1
  # The unprinted paper has code value 227. Very faint quantization
  # at the outer edge carries no useful location information.
  diff=np.maximum(211.-Y[u:z,l:k].astype(np.float32),0.)
  mass=float(diff.sum())
  if not mass:
   row.append(None)
   continue
  xx=((np.arange(l,k)+.5)*diff.sum(axis=0)).sum()/mass/scale
  yy=((np.arange(u,z)+.5)*diff.sum(axis=1)).sum()/mass/scale
  chroma=cb[(u+1)//2:z//2,(l+1)//2:k//2]
  p=float(np.quantile(chroma,.88))
  row.append([round(float(xx),4),round(float(yy),4),round(float(p),2)])
 return row

def save(d,captured):
 assert d.first<=A and d.last>=Z
 result=[captured[i]for i in range(A,Z)]
 data=dict(shot=d.name,begin=A,stop=Z,units='master pixels and 8-bit Cb',words=NAMES,observed=result)
 misses=sum(1 for row in result for word in row if word is None)
 data['no_ink']=misses
 if not misses:
  values=np.array(result)
  steps=np.sqrt(np.sum(np.diff(values[:,:,:2],axis=0)**2,axis=-1))
  frame,word=np.unravel_index(steps.argmax(),steps.shape)
  data.update(peak_motion_frame=int(A+1+frame),peak_motion_word=NAMES[word],
    peak_motion=round(float(steps[frame,word]),3),
    weakest_ink_Cb=round(float(values[1802-A:Z-A,:,2].min()),1),
    average_motion=round(float(steps.mean()),3))
  print(d.name,'Words at',int(A+1+frame),'largest move',data['peak_motion'],
        'px, minimum Cb',data['weakest_ink_Cb'],flush=True)
 b.write(d.prefix+'-carry.json',data)
 return data

def compare():
 proof=[b.read('tests/test-'+j+'-carry.json')for j in ('a','b')]
 if any(q['no_ink'] for q in proof):
  print('Missing words in the decoded study',flush=True)
  return
 w=1440
 h=773
 img=Image.new('RGB',(w,h),PAPER)
 g=ImageDraw.Draw(img)
 def note(x,y,name,size=15,color=INK,pin='lm'):
  g.text((x,y),name,fill=color,font=rig(size),anchor=pin)
 note(36,38,'The line break',26)
 note(36,73,'Where the dark strokes appear in the decoded picture. Each dot is one frame. The vertical rules are the three accents in the score.',17,GREY)
 for j,(color,word)in enumerate(zip(TINTS,NAMES)):note(1128+93*j,37,word,22,color)
 for i,item in enumerate(proof):
  x=94+i*703
  y0=170
  y1=476
  wi=570
  he=232
  note(x,y0-49,('A     Every word travels','B     Direct line break')[i],22)
  values=np.array(item['observed'])
  for axis,(name,lo,hi)in enumerate([('Horizontal position',0,1280),('Vertical position',384,704)]):
   y=(y0,y1)[axis]
   note(x,y-15,name,14,GREY)
   for p in np.linspace(lo,hi,5):
    u=round(y+(p-lo)/(hi-lo)*he)
    g.line((x,u,x+wi,u),fill='#cdd9d0')
    note(x-10,u,str(int(p)),13,GREY,'rm')
   def xpos(f):return x+int(round((f-A)*wi/(Z-1-A)))
   for f in TAPS:
    u=xpos(f)
    g.line((u,y,u,y+he),fill='#68766e')
    note(u,y+15+he,str(f),13,GREY,'mm')
   for j,color in enumerate(TINTS):
    pos=values[:,j,axis]
    pts=[(xpos(f+A),round(y+(p-lo)/(hi-lo)*he))for f,p in enumerate(pos)]
    g.line(pts,fill=color,width=2)
    for vx,vy in pts:g.ellipse((vx-1.6,vy-1.6,vx+1.6,vy+1.6),fill=color)
    for f in TAPS:
     vx,vy=pts[f-A]
     g.ellipse((vx-4,vy-4,vx+4,vy+4),outline=color,width=2,fill=PAPER)
  msg=f"Maximum step of {item['peak_motion']:.1f} pixels at frame {item['peak_motion_frame']}"
  note(x,748,msg,16)
 img.save(b.path('proof/carry.png'))
if __name__=='__main__':compare()
