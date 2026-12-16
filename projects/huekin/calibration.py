"""Independent checks for the color and type matches drawn in picture.py.

Only a still plot and numerical samples are produced here. The solid color
values are the actual design inputs, not colors guessed from a moving frame.
"""
from picture import *
import hashlib,json,csv,datetime
OUT=ROOT/'evidence'
OUT.mkdir(exist_ok=True)
def independent(v):
 channels=(int(web(v)[i:i+2],16)/255 for i in (1,3,5))
 lin=[u/12.92 if u<=.04045 else pow((u+.055)/1.055,2.4) for u in channels]
 return sum(a*b for a,b in zip(lin,[.2126,.7152,.0722]))
def check(p,target=4.5):
 a,b=sorted([independent(p.ink)+.05,independent(p.field)+.05])
 measured=b/a
 assert abs(p.value-measured)<1e-12
 printed=float(p.readout.split(':')[0])
 assert printed<=measured+1e-12 and measured-printed<.010000000001
 signal=ratio(quantized_signal(p.ink),quantized_signal(p.field))
 return dict(ink=web(p.ink),field=web(p.field),ratio=round(measured,8),label=p.readout,
  passes=measured>=target,ideal_signal_ratio=round(signal,8))
def minimum(pairs):
 return {'count':len(pairs),'minimum':min(check(p)['ratio'] for p in pairs),
  'signal_min':min(check(p)['ideal_signal_ratio'] for p in pairs),
  'different_pairs':len(set(pairs))}
def curves():
 ledger=[]
 for name,fn,start,end in [('Fix the text',tune,1007,1097),('Fix the field',rewrite_time,1554,1650),('Change the hue',chosen_pair,2165,2232)]:
  for f in range(start,end+1):
   p=fn(f)
   assert p.value>=4.5 if name=='Change the hue' else True
   ledger.append(dict(action=name,frame=f,**check(p)))
 with (OUT/'values.csv').open('w',encoding='utf8',newline='') as fp:
  writer=csv.DictWriter(fp,fieldnames=ledger[0].keys());writer.writeheader()
  writer.writerows(ledger)
 return ledger
def anchor_error(x,y):return round(max(abs(a-b) for a,b in zip(x,y)),6)
def transform_ink(bounds,x,y,z):return [(u*z+(x if i%2==0 else y)) for i,u in enumerate(bounds)]
def typography():
 # Compare the shaped contours, including periods and glyph offsets.
 p3=display(P3,123,448,-.023)
 p4,x,y,z=crossover(354)
 ad=p4.piece('e',1).anchor()
 old=OLD_E
 after=(ad[0]*z+x,ad[1]*z+y)
 p7=display(P7,192,450,-.023)
 p8=display(P8,140,450,-.023)
 a=transform_ink(p7.piece('ink').ink,960,269,.823)
 b=transform_ink(p8.piece('ink').ink,*ink_via_pink(988))
 p9=display(P9,140,450,-.023)
 px,py=p8.piece('the').anchor()
 qx,qy=p9.piece('the').anchor()
 t1=transform_ink(p8.piece('the').ink,936,264,1)
 t2=transform_ink(p9.piece('the').ink,936+px-qx,264+py-qy,1)
 u,v=date_title(),invitation()
 x0=u.piece('May 16').anchor()[0]-v.piece('May 16').anchor()[0]
 dx=u.piece('S').anchor()[0]-v.piece('S').anchor()[0]-x0
 date_error=anchor_error(u.piece('May 16').ink,transform_ink(v.piece('May 16').ink,x0,0,1))
 starter_error=anchor_error(u.piece('S').ink,transform_ink(v.piece('S').ink,x0+dx,0,1))
 centers=dict(e=anchor_error(old,after),ink=anchor_error(a,b),the=anchor_error(t1,t2),S=starter_error,May16=date_error)
 assert max(centers.values())<.005,centers
 # Measure the solid letter spans on either side of the ink sleeve.
 gap=min(bounds(carrier(f))[0]-(936+p8.piece('the').ink[2]) for f in np.arange(1004.,1100.,.125))
 assert gap>9
 name,h,width,center_x,name_center=lockup(SIZE)
 mark_position=seal_positions(2603)
 assert mark_position==seal_positions(2699)
 l,t,r,d=name.ink
 ox=mark_position[3]+h*.5+SIZE*.193
 left=mark_position[3]-h/2
 right=ox+r-l
 top=min(540+t,540-h/2);base=max(540+d,540+h/2)
 cx=(left+right)/2;cy=(top+base)/2
 assert abs(cx-960)<.01 and abs(cy-540)<.01
 return dict(transfers_in_native_pixels=centers,ink_clearance=round(gap,2),signature_bounds=(left,top,right,base),signature_center=(cx,cy))
def screen_arms():
 x,y,width=SLIDER_X,BASE,SLIDER_W
 values=[(3,LOST.reach(3)),(4.5,FIXED),(7,LOST.reach(7))]
 out=[]
 for t,p in values:
  k=PINX-at_ratio(t)*width
  actual=FIX_X(p.ink)
  assert actual<=k+1.e-6
  out.append(dict(target=t,guide_x=round(k,3),passing_x=round(actual,3),over_travel=round(k-actual,3),result=check(p,t)))
 first_cross=min(range(1007,1097),key=lambda f:abs(FIX_X(tune(f).ink)-PINX))
 assert first_cross==1032
 assert all(v['result']['passes'] for v in out)
 return dict(stops=out,crossing=first_cross,pin_x=PINX)
def moving_parts():
 pts=handles(704)
 assert pts==((1115.,538.),(1115.,721.))
 # Conservative rectangles around the two moving control handles.
 gap=2200
 for k in range(6810,7261):
  (x,y),(a,b)=handles(k/10)
  dx=max(abs(x-a)-112,0)
  dy=max(abs(y-b)-137,0)
  gap=min(gap,(dx*dx+dy*dy)**.5)
 assert gap>20
 spans=interval_list()
 assert abs(spans[0][4]+46)+abs(spans[-1][5]-46)<.001
 assert not any(a[4]<bend<a[5] for a in spans for bend in [-32,-10,0,10,32])
 assert all(a[5]==b[4] for a,b in zip(spans[:-1],spans[1:]))
 # Enclose the whole raised date, including its longest extrusion and
 # the projected expansion of the upper bevel. The arch is convex.
 glyph,_=cast()
 frames=np.arange(1138.,1291.01,.25)
 for f in frames:
  arch=portal_mask(f)
  k=1+.64*(1-move(f,1185,1232))
  for x in [960-(glyph.w*.53+12)*k,960+(glyph.w*.53+12)*k]:
   for y in [704-(glyph.h*.53+35)*k,704+(glyph.h*.53+68)*k]:
    assert arch.contains(x,y),('date opening',f,x,y)
 # The full horizontal extent of the two gallery prints gives a
 # conservative clearance beside the 6, even away from the equator.
 date=date_title()
 l=960+date.left;r=960+date.right
 left_clear=l-(-115+100+437)
 right_clear=(2021-106-437)-r
 assert min(left_clear,right_clear)>38
 return dict(handles_at_704=pts,handles_minimum_clearance=round(gap,2),arrow_bars=len(spans),
  gallery_clearance=dict(start=round(left_clear,3),end=round(right_clear,3)),
  raised_date_envelope=dict(first=1138.,last=1291.,samples=len(frames),entirely_inside_arch=True))
def report():
 guard.budget(ROOT,10)
 ledger=curves()
 current=[tune(f) for f in range(1007,1098)]
 inverse_p=[rewrite_time(f) for f in range(1554,1651)]
 linked=[chosen_pair(f) for f in range(2165,2233)]
 lookup=[sample(k/64) for k in range(65)]
 # Also test intermediate colors between the nominal taps.
 dense=[sample(k/1024) for k in range(1025)]
 assert min(minimum(lst)[q] for lst in [linked,lookup,dense] for q in ['minimum','signal_min'])>=4.5
 assert {p.field for p in current}=={PINK}
 assert {p.ink for p in inverse_p+linked}=={BLANC}
 assert current[0]==LOST and current[-1]==FIXED
 assert inverse_p[0]==WHITE and inverse_p[-1]==linked[0]==PAPER and linked[-1]==OTHER
 t1=min(r['frame'] for r in ledger if r['action']=='Fix the text' and r['passes'])
 t2=min(r['frame'] for r in ledger if r['action']=='Fix the field' and r['passes'])
 assert (t1,t2)==(1095,1650),(t1,t2)
 assert chosen(73)[2]==chosen(161)[2]==PINK
 best_inks=[Pair(dark_or_light(q.ink),q.ink) for q in current]
 controls=[Pair(dark_or_light(q.field),q.field) for q in inverse_p if q.value<4.5]
 words=[LOW,HIGH,Pair(BOOK,BERRY),Pair(LIGHT,BERRY),Pair(PINK,BERRY),Pair(BERRY,LIGHT),
  Pair(NIGHT,0xfb487d),Pair(DARK,PAGE),Pair(SPRUCE,POOL),Pair(BOOK,IRIS),Pair(BERRY,CORN),
  Pair(BOOK,FIXED.ink),Pair(BERRY,BOOK),Pair(DUSK,PEAR),Pair(LIGHT,DUSK),
  Pair(TEXT,SURFACE),Pair(QUIET,SURFACE),Pair(WARN,WARN_BG),Pair(OK,OK_BG),PAPER,OTHER]
 assert min(r.value for r in best_inks+controls+words)>4.5
 groups=json.loads((ROOT/'edit.json').read_text(encoding='utf8'))
 text_groups=[e for e in groups if 'line' in e]
 lines=[e['line'] for e in text_groups]
 assert lines==[globals()[f'P{i}'] for i in range(1,20)]+['Huekin']
 seconds=sum((e['read_until']-e['readable']) for e in text_groups)/60
 result={'basis':'Unrounded contrast of two opaque 8-bit sRGB design colors. The auxiliary ideal_signal_ratio projects uniform colors into integer Rec.709 codes and back. It cannot certify compressed video, antialiasing or a display.',
 'states':{key:check(p) for key,p in [('before',FIRST),('lost',LOST),('text corrected',FIXED),('white requested',WHITE),('background corrected',PAPER),('all three violet',OTHER)]},
 'first_passing_positions':[t1,t2],'working_loci':{'linked change':minimum(linked),'rail colors':minimum(lookup),'dense rail test':minimum(dense)},
 'other_colors':{'ink sleeve':minimum(best_inks),'inverse controls':minimum(controls),'editorial and control examples':minimum(words)},
 'anchors':typography(),'meter':screen_arms(),'printing':moving_parts(),'full_read_seconds':round(seconds,3),
 'clock':{'fps':60,'positions':2700,'drop':161,'first_absolute_hold':2603,'hold_frames':97},
 'event':{'date':'2027-05-16','actual_weekday_index':datetime.date(2027,5,16).weekday(),'printed':DATE}}
 assert result['event']['actual_weekday_index']==6
 (OUT/'color-proof.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
 print(json.dumps(result,indent=1))
if __name__=='__main__':report()
