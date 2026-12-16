"""Windward | weighted temporal coverage of brush impressions. This is a material test, not a movie."""
from opening import *
from PIL import Image,ImageDraw,ImageFont
import json
GROUPS=[
 ('dry',MACRO,DRY),
 ('full',ICON,HEAD),
 ('base',RIG,SKELETON),
 ('hull',RIG,HULL_INK),
 ('upper',RIG,UPRIGHT),
 ('main2',RIG,SAIL),
 ('jib',RIG,JIB_PAINT),
 ('mark',CLOTH,TERN),
]
def surface(name,pose,group,width=960):
 strip=Frame(width)
 strip.draw(name,pose)
 values=wash(width,group,pose,complete=False).values
 final=wash(width,group,pose,complete=True).values
 a=strip.pix[:,:,3].astype('f')/255.
 visible=a>.03
 b=strip.pix[:,:,:3].astype('f')
 color=np.array([219,243,255],dtype=np.float32)*a[...,None]
 density=np.abs(color-b).mean(axis=-1)/255.
 weight=a*.56+density*.44
 residual=(values>=group[-1].b+1.)
 hist=np.bincount(np.int32(np.rint(final[visible]-group[0].a+6)),weights=weight[visible])
 hist/=hist.sum()
 hi=hist[-4:].sum()
 k=strip.k
 left=group[0].a;end=group[-1].b
 print('%s %.3f miss, %.3f finish, %.3f peak at %d, %.0f native pixels pending'%(name,weight[residual].sum()/weight.sum(),hi,hist.max(),hist.argmax()+left-6,a[residual].sum()/(k*k)),flush=True)
 elapsed=np.clip((values-left)/(end-left),0.,1.)
 white=np.array([230.,230.,222.])
 scratch=np.array([250.,71.,28.])
 base=np.array([6,33,45])
 ramp=np.array([31.,220.,207.])[None,None,:]*(1-elapsed[...,None])+white*elapsed[...,None]
 ramp=np.where(residual[...,None],scratch,ramp)
 colors=(base+a[...,None]*(ramp-base)).astype(np.uint8)
 return colors,dict(name=name,miss=float(weight[residual].sum()/weight.sum()),finish=float(hi),highest=float(hist.max()),frame_highest=int(hist.argmax()+left-6))
def main():
 test=[]
 width=484
 unit=round(width*9/16)
 board=Image.new('RGB',(width*2,(unit+24)*4),'#13293A')
 label=ImageDraw.Draw(board)
 face=ImageFont.truetype(str(D/'src/Figtree.ttf'),16)
 for i,g in enumerate(GROUPS):
  assert_budget()
  colors,r=surface(*g)
  rgb=Image.fromarray(colors).resize((width,unit),Image.Resampling.LANCZOS)
  x=width*(i%2);y=(unit+24)*(i//2)
  board.paste(rgb,(x,y))
  cap=f"{r['name']}   {r['miss']*100:.2f} %   last 4f   {r['finish']*100:.2f} %    peak   f{r['frame_highest']}"
  label.text((x+15,y+2+unit),cap,font=face,fill='#D7DBC5')
  test.append(r)
 board.save(D/'stills/fields.jpg',quality=97,subsampling=0)
 (D/'review/fields.json').write_text(json.dumps(test,indent=2),encoding='utf-8')
if __name__=='__main__':main()
