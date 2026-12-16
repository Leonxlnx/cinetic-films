from seams import *
def inspect():
    lens=Camera(FORMATS['preview'])
    q=lens.ui
    f=q.press.font['text'][0]
    glyph=f.get_nominal_glyph(ord('+'))
    r=q.press.rect['text:'+str(glyph)]
    print('plus',glyph,r['ink'],r['cell'])
    plate=Image.open(CACHE/'type.png').convert('L')
    x,y=r['x'],r['y']
    sub=np.array(plate.crop((x,y,x+r['w'],y+r['h'])))
    u,v=np.where(sub>64)
    t=sub[(min(u)+max(u))//2]
    print('local extents',sub.shape,(u.min(),u.max()),(v.min(),v.max()))
    print('h profile',[(i,float(sub[i].sum()/255))for i in range(len(sub))if abs(i-sub.shape[0]*.5)<=10])
    print('v profile',[(i,float(sub[:,i].sum()/255))for i in range(sub.shape[1])if abs(i-sub.shape[1]*.5)<=10])
    print('native plus',status_pos(q))
    lens.finish()
if __name__=='__main__':
    inspect()
    run('preview','joins-4',[394,431,467,529,548,638,660,662,700,906,1040,1543,1668,1846,2005,2154,2244,2305,2458,2503])
