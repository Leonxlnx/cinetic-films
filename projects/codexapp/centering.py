from registration import *
from PIL import Image,ImageDraw
from scipy import ndimage as nd
def visible(c):
    q=c.ui
    x,y,end,gap,w,h=final_size(q)
    r=q.press.rect['word']
    art=Image.open(CACHE/'type.png').convert('L').crop((r['x'],r['y'],r['x']+r['w'],r['y']+r['h']))
    icon=Image.open(CACHE/'app.png').convert('RGBA')
    def edge(p,a,b,u,v,t):
        ink=np.asarray(p)>t
        y,x=np.where(ink)
        x0,y0=float(x.min()),float(y.min())
        x1,y1=float(x.max()+1),float(y.max()+1)
        return a+u*x0,b+v*y0,a+u*x1,b+v*y1
    l,t,w0,h0=r['fit']
    output=[]
    for threshold in (10,80,127,254):
        a,b,d,e=edge(icon.getchannel('A'),x-.52*end,y-.52*end,end/400.,end/400.,threshold)
        p,q0,s,u=edge(art,x+end*.5+gap+l*h,y-h*.5+t*h,w0*h/art.width,h0*h/art.height,threshold)
        output.append(dict(alpha=threshold,icon=[a,b,d,e],word=[p,q0,s,u],gap=p-d,center=[(a+s)*.5,(b+e)*.5],type_center=(q0+u)*.5))
    return output
def shotcheck():
    from PIL import ImageChops
    c=Camera(FORMATS['final'])
    t=Image.new('RGB',(1408,660),'#181825')
    g=ImageDraw.Draw(t)
    info={'horizons':visible(c),'first_full_hold':2598,'still':[]}
    print('center',info['horizons'][2])
    calm=c.picture(2598)
    for f in (2572,2583,2593,2596,2597,2598,2601,2699):
        room()
        p=c.picture(f)
        d=ImageChops.difference(calm,p)
        mx=max(a[1]for a in d.getextrema())
        nz=int(np.sum(np.asarray(d).max(axis=2)>0))
        info['still'].append([f,mx,nz])
        print(f,mx,nz)
    calm.crop((453,382,1467,698)).save(V/'lock.png')
    for i,f in enumerate((45,964,1257,2075,2598,326)):
        room()
        p=c.picture(f)
        if f==45:p.crop((468,67,1448,1020)).save(V/'brand-sample.png')
        small=p.resize((464,261),Image.Resampling.LANCZOS)
        x=(i%3)*469;y=(i//3)*322
        t.paste(small,(x,y))
        g.text((x+12,y+272),f'{f}',fill='white')
        g.text((x+12,y+294),f'{f/60.:.3f}s',fill='white')
    t.save(V/'centering.jpg',quality=97,subsampling=0)
    save(SEE/'centering.json',info)
    c.finish()
if __name__=='__main__':shotcheck()
