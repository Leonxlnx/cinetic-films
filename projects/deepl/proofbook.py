"""Inspect the actual small-screen decoder output at copy and score contacts.

Every image in this proof comes from the same strict, sequential decode as
the duration check. Pictures are copied pixel for pixel at a 384 × 216
viewing size. Empty cells indicate positions outside an excerpt.
"""
from paper import *
import json

def get(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def ranges(p):
 plan=get(ROOT/'edit.json')
 points=get(ROOT/'work/mix1/registered.json')
 def between(i):return p.start<=i<p.stop
 def columns(xs):return [i if between(i) else -1 for i in xs]
 rails={'words':[],'score':[]}
 for b in plan:
  if 'line' not in b:continue
  start=b['readable'];end=b['read_until']
  if not (between(start) or between(end-1)):continue
  rails['words'].append((b['line'],b['role'],columns([start-4,start,end-1,end+3])))
 for x in points:
  c=x['frame']
  if not between(c):continue
  rails['score'].append((x['action'],x['source'],columns([c-4,c,c+4,c+9])))
 if between(2699):
  rails['words'].append(('DeepL','whole mark',[2559,2588,2589,2699]))
 return rails

def beat_strips(p):
 # The opening four bars last 64 sixteenth notes at 135 bpm. Take the nearest
 # real presentation frame to each subdivision. The final riff is compared
 # at the same cadence and the n gets a separate four-frame exposure strip.
 step=60*60/135/4
 strips={'arc':list(range(1737,1801,4))}
 if not p.start:
  strips['opening']=[round(step*i) for i in range(0,64,2)]
  strips['changes']=[1189,1192,1195,1198,1199,1200,1203,1206,1978,1982,1986,1990,1994,1998,2350,2370]
  strips['page']=[784,814,833,849,861,868,872,874,876,878,880,884,890,910,920,933,943,948,954,961,966,974,984,1045]
  strips['joins']=[750,751,752,753,754,755,792,793,985,986,990,991,992,993,994,995]
  for bar in (0,1,2,3,23):
   strips['bar'+str(bar+1)]=[round(step*i) for i in range(16*bar,16*(bar+1))]
 return strips

def requests(rows):
 return {f for items in rows.values() for _,_,pts in items for f in pts if f>=0}

def contact(source,group,number,items):
 guard.budget(ROOT,10)
 pad=7
 rows=len(items)
 h=216;w=384
 height=h+51
 s=sk.Surface((w+pad)*4+pad,height*rows+pad)
 c=s.getCanvas();c.clear(0xffe6edf2)
 for j,(subject,detail,points) in enumerate(items):
  top=pad+height*j
  U(subject,16,pad+2,top+9,500,align=0).draw(c,NAVY)
  U(detail,14,(w+pad)*4-2,top+9,400,align=1).draw(c,MID)
  for col,f in enumerate(points):
   x=pad+col*(w+pad);y=top+22
   if f<0:continue
   image=sk.Image.MakeFromEncoded(sk.Data.MakeFromFileName(str(source/(str(f)+'.png'))))
   assert image.width()==w and image.height()==h
   c.drawImage(image,x,y)
   U('f%04d     %5.3f s'%(f,f/60),13,x+2,y+h+10,450,align=0).draw(c,NAVY)
 save(s,source/(group+'-'+str(number)+'.png'))

def collect(rows,folder,data):
 summary={}
 for name,items in rows.items():
  for j in range(0,len(items),4):
   contact(folder,name,j//4,items[j:j+4])
  summary[name]=len(items)
 # A cue can also land on a stop. Report the visible neighborhood rather
 # than equating maximum local motion with the impact sound.
 samples={int(i):dict(peak=k,mean=mad,changed=change) for i,k,mad,change in data}
 by_cue={}
 for what,kind,pts in rows['score']:
  f=pts[1]
  ticks={i:samples[i] for i in range(f-5,f+6) if i in samples}
  if not ticks:continue
  where=max(ticks,key=lambda i:ticks[i]['mean'])
  by_cue[f]={'action':what,'source':kind,'at':samples.get(f,{}),
      'strongest_local_delta':where,'interval':ticks}
 book=folder/'screening.json'
 book.write_text(json.dumps({'sets':rows,'score_contacts':by_cue},indent=2,ensure_ascii=False),encoding='utf-8')
 return summary
