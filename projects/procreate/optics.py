"""Windward | local type contrast, edge and fold proof. Produces still crops only."""
from opening import *
from current import linepoint,waterclock,liquidframe,line_offset,line_strength,ride
from PIL import Image,ImageDraw,ImageFont
import json
import opening
NOTE=D/'review/type-study.json'
def color_power(pix):
 a=pix[...,:3].astype(np.float32)/255
 a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
 return .2126*a[...,2]+.7152*a[...,1]+.0722*a[...,0]
def treatment(m,f,j):
 q=m.copy()
 if not j:return q
 x,y=q[:,:,2],q[:,:,3]
 s=ease(f,512,553)*ease(f,667,625)
 station=np.clip((x+348)/252,0,1)
 strip=y+328+33*station*(1-station)+.045*(x+206)
 stage=np.exp(-((x+206)/146.)**4)
 # Sail cloth casts a shallow shadow into the hollow under the upper seam.
 if j==1:
  factor=.10*np.exp(-(strip/56)**2)*stage
 elif j==2:
  factor=(.152-.064*station)*np.exp(-(strip/46)**2)*stage
 elif j==3:
  factor=(.231-.112*station)*np.exp(-(strip/68)**2)*stage
 else:raise ValueError(j)
 q[:,:,4]*=(1-factor*s)
 return q
def specimen(f,j=0):
 assert_budget()
 pane=Frame()
 pane.clear(RICE)
 if f<700:
  pane.draw('base',CLOTH)
  m=treatment(thread_pressure(f,shade=False),f,j)
  pane.mesh('main2',m,CLOTH)
  pane.draw('jib',CLOTH)
  strip=np.s_[416:632,619:1301]
  lay=thread
 else:
  liquidframe(pane,f,line_strength(f),line_offset(f))
  strip=np.s_[424:640,619:1301]
  lay=lambda c,g:ride(type('Sheet',(),{'c':c}),g)
 before=pane.pix[strip].copy()
 if j:
  with saved(pane.c,0,-6):lay(pane.c,f)
 else:lay(pane.c,f)
 after=pane.pix[strip].copy()
 mask=Frame()
 if j:
  with saved(mask.c,0,-6):lay(mask.c,f)
 else:lay(mask.c,f)
 mask=mask.pix[strip][...,3]
 glyphs=mask>239
 if f<700:glyphs[157:]=False
 if f>1300:glyphs &= (after[...,2]<73)
 y,x=np.nonzero(glyphs)
 if len(y)<150:return after,None
 bright=color_power(after)
 plain=color_power(before)
 contrast=(np.maximum(bright,plain)+.05)/(np.minimum(bright,plain)+.05)
 limits=[]
 for p0,p1 in [(0,1),(0,.33),(.33,.66),(.66,1)]:
  local=(x>=x.min()+p0*(x.max()-x.min()))&(x<=x.min()+p1*(x.max()-x.min()))
  if local.sum()<32:continue
  rr=contrast[y[local],x[local]]
  limits.append([float(np.quantile(rr,.10)),float(np.quantile(rr,.50)),float(np.mean(rr>3))])
 return after,dict(frame=f,variation=j,stats=np.around(np.asarray(limits),2).tolist(),top=int(y.min()),bottom=int(y.max()))
def main():
 rows=[(568,i) for i in range(4)]+[(592,i) for i in range(4)]+[(614,i) for i in [0,2]]+[(1414,0),(1463,0)]
 file=D/'stills/hem.jpg'
 plate=Image.new('RGB',(1364,241*((len(rows)+1)//2)),(7,28,44))
 draw=ImageDraw.Draw(plate)
 font=ImageFont.truetype(str(D/'src/Figtree.ttf'),16)
 out=[]
 for index,(f,k) in enumerate(rows):
  a,r=specimen(f,k)
  assert r
  out.append(r)
  a=Image.fromarray(cv.cvtColor(a,cv.COLOR_BGRA2RGB))
  x=(index%2)*682;y=(index//2)*241
  plate.paste(a,(x,y))
  stat=r['stats'][0]
  caption='f%d   %d       %0.2f    %0.2f   %0.1f%%'%(f,k,stat[0],stat[1],stat[2]*100)
  draw.text((x+15,y+217),caption,font=font,fill='#DCD4BB')
  print(f,k,r['stats'],flush=True)
 plate.save(file,quality=97,subsampling=0)
 NOTE.write_text(json.dumps(out,indent=2),encoding='utf-8')
if __name__=='__main__':main()
