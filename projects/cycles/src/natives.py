"""Isolated native still inspections and timing. Only marked crops are retained, never a sequence."""
from ink import *
import reply
from PIL import ImageDraw,ImageFont
import psutil
PLANS={
 'work':[(0,880,540),(32,934,412),(91,1126,613),(188,1108,545),
  (286,714,514),(334,464,232),(481,1120,271),(568,989,902),
  (651,1388,762),(698,812,472),(726,1051,514),(958,690,523),
  (1034,1261,441),(1135,251,801),(1230,934,590),(1267,651,417),
  (1369,1174,650),(1428,615,560),(1697,984,556),(1809,534,475),
  (2077,944,606),(2099,1150,531),(2360,945,730),(2586,975,531)],
 'second':[(10,1209,542),(15,1268,528),(18,1298,560),(22,1325,547),
  (50,1195,747),(78,1153,638),(84,1118,604),(88,1101,612),
  (90,1101,610),(92,1101,620),(95,1101,612),(97,1101,612),
  (163,1061,626),(173,1061,626),(186,1150,567),(210,838,549),
  (216,664,566),(221,672,560),(224,645,551),(232,552,552)],
 'end':[(1874,819,573),(1898,1520,717),(2084,1226,521),(2091,1157,530),
  (2148,610,471),(2213,1050,200),(2245,706,568),(2290,1244,394),
  (2334,944,681),(2351,906,739),(2359,964,733),(2365,986,752),
  (2390,850,740),(2408,986,476),(2420,1012,471),(2447,959,699),
  (2518,985,537),(2527,968,523),(2541,1049,483),(2573,722,528)]}
def details(points,name,w=401,h=224,cols=4,full=False,scene=reply.scene):
 gap=4;caption=20
 board=Image.new('RGB',(cols*(w+gap)+gap,((len(points)+cols-1)//cols)*(h+caption+gap)+gap),(40,42,50))
 draw=ImageDraw.Draw(board)
 font=ImageFont.truetype(str(FONT),13)
 begin=time.perf_counter()
 costs=[];fetch=[]
 for j,(f,x,y) in enumerate(points):
  x=max(w//2,min(W-w//2-1,int(x)));y=max(h//2,min(H-h//2-1,int(y)))
  l=x-w//2;t=y-h//2
  if j%6==0:guard.budget(proj,10)
  a=time.perf_counter()
  d=Desk(1920) if full else Desk(w,h,scale=1.)
  if full:scene(d,float(f))
  else:
   with d.pose(-l,-t):scene(d,float(f))
  b=time.perf_counter()
  img=d.image()
  raw=np.asarray(img)
  c=time.perf_counter()
  if not j:print('raw',raw.dtype,raw.shape,raw.strides,raw.flags.c_contiguous,img.colorType(),flush=True)
  rgb=img.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
  if full:rgb=rgb[t:t+h,l:l+w]
  tile=Image.fromarray(rgb).convert('RGB')
  ix=gap+(j%cols)*(w+gap);iy=gap+(j//cols)*(h+caption+gap)
  board.paste(tile,(ix,iy));draw.text((ix+4,iy+h+2),f'{f:04d}   {x} / {y}',font=font,fill='#DDE1FF')
  costs.append(round(1000*(b-a),2));fetch.append(round(1000*(c-b),2))
  del img,raw,rgb,d
 board.save(proof/(name+'.png'))
 span=round(time.perf_counter()-begin,3)
 print(name,span,'costs',costs,'fetch',fetch,flush=True)
 print('RAM MiB',round(psutil.Process().memory_info().rss/2**20,2))
 if full:(proof/(name+'-timing.json')).write_text(json.dumps(dict(frames=points,costs=costs,fetch=fetch,span=span)),encoding='utf-8')
if __name__=='__main__':
 guard.budget(proj,10)
 key=sys.argv[1]
 details(PLANS[key],sys.argv[2],full='full' in sys.argv)
