"""Independent 360-pixel legibility strips from the finished H.264, no scene metadata."""
from inspection import V,ROOT,np,cv,budget,save,decode,bar,argparse,json
from collections import Counter
def luminance(rgb):
    return rgb.astype('float32')@np.array([.2126,.7152,.0722],dtype='float32')
def digits(rgb):
    r,g,b=rgb.astype('float32').transpose(2,0,1)
    return ((r>212)&(g<141)&(g>27)&(b<87)).astype('uint8')
def neutral(rgb):
    r,g,b=rgb.astype('float32').transpose(2,0,1)
    return ((b>176)&(r>205)&(r-b<34)&(g-b<27)).astype('uint8')
def groups(mask,minimum):
    n,labels,metrics,points=cv.connectedComponentsWithStats(mask,connectivity=8)
    keep=[(points[i,0],metrics[i],labels==i) for i in range(1,n) if metrics[i,-1]>=minimum]
    return sorted(keep,key=lambda t:t[0])
def top_stroke(face,y):
    # Compare the uppermost stroke to the adjacent background at the same x.
    xa=np.nonzero(face.any(axis=0))[0]
    if len(xa)<7:return []
    x=xa[3:-3]
    top=face[:,x].argmax(axis=0)
    sel=(top>3)&(top<top.min()+5)&(top<len(face)-3)
    diff=y[top[sel]+2,x[sel]]-y[top[sel]-3,x[sel]]
    if not len(diff):return []
    return np.percentile(diff,[10,50,90]).round(2).tolist()
def letter(y,rgb,k):
    blocks=groups(neutral(rgb),130)
    out={'frame':k,'separate_white_shapes':len(blocks)}
    if len(blocks)!=7:return out
    s,e,i=blocks[0],blocks[2],blocks[5]
    out['s_relative_area']=round(float(s[1][4]/i[1][3]**2),5)
    out['e_top_contrast']=top_stroke(e[2],y)
    out['s_height']=int(s[1][3])
    return out
def contact(path,dest,anchor,keys,rows,labels=True):
    tiles=[]
    for k,img in decode(path,*anchor,output=(360,202)):
        if 125<=k<=205:
            rows.append(letter(luminance(img),img,k))
        if 357<=k<=413:
            blocks=groups(digits(img),125)
            row={'frame':k,'separate_orange_shapes':len(blocks)}
            if len(blocks)==2:
                left,right=blocks[0][2],blocks[1][2]
                y=(left.any(axis=1)&right.any(axis=1))
                gap=(right[y].argmax(axis=1)+left[y,::-1].argmax(axis=1)-left.shape[1])
                row['minimum_empty_columns']=int(gap.min())
            rows.append(row)
        if k in keys:
            tiles.append(np.vstack([bar(360,f'Frame  {k}'),img]) if labels else img)
    if len(tiles)%3:raise ValueError(len(tiles))
    board=np.vstack([np.hstack(tiles[i:i+3]) for i in range(0,len(tiles),3)])
    save(board,dest)
def tire(path,dest):
    ys=[]
    tiles=[]
    for k,frame in decode(path,55,109,output=(360,202)):
        y=luminance(frame)
        ys.append(y)
        if k in (76,77,78,79,80,81,82,83,84,85,86,87,88,89,90,91,92,93,94,95):
            tiles.append(np.vstack([bar(240,f'Frame  {k}'),frame[:69,36:276]]))
    arr=np.array(ys)
    delta=arr[1:-1]-(arr[:-2]+arr[2:])*.5
    inner=delta[:,8:32,110:167]
    counts=(abs(inner)>28.).sum(axis=(1,2))
    cut=arr[:,22:26].mean(axis=1)
    strip=cv.resize(cut.astype('uint8'),(1200,176),interpolation=cv.INTER_LINEAR)
    save(np.vstack([np.hstack(tiles[i:i+5]) for i in range(0,len(tiles),5)]+[np.repeat(strip[:,:,None],3,axis=2)]),dest)
    return dict(y_line=24,upper_crop_p95=round(float(np.percentile(abs(inner),95)),3),
                max_greater_than_28=int(counts.max()),worst_frame=int(np.argmax(counts)+56))
def check(path):
    logging=[]
    budget(ROOT)
    contact(path,V/(path.stem+'-ridge.png'),(109,218),
        [109,110,112,115,118,121,125,133,145,159,172,184,199,205,212],logging)
    contact(path,V/(path.stem+'-bends.png'),(327,436),
        [328,337,344,351,358,366,383,412,425],logging)
    wheel=tire(path,V/(path.stem+'-wheel.png'))
    print('Wheel',wheel,flush=True)
    s=[v.get('s_relative_area') for v in logging if 's_relative_area' in v]
    e=[v['e_top_contrast'][1] for v in logging if v.get('e_top_contrast')]
    standard=Counter(v['separate_white_shapes'] for v in logging if 'separate_white_shapes' in v)
    small=Counter(v['separate_orange_shapes'] for v in logging if 'separate_orange_shapes' in v)
    print('Letters',standard,'digits',small,flush=True)
    if s and e:print('S area',min(s),max(s),'E top contrast',min(e),max(e),flush=True)
    (V/(path.stem+'-micro.json')).write_text(json.dumps(dict(width=360,wheel=wheel,frames=logging),indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source')
    check(ROOT/p.parse_args().source)
