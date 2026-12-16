"""Measure the narrowest horizontal opening between every pair in the face."""
from letter import *
from signet import SIGN,SUB
@lru_cache(maxsize=180)
def edges(settings,index):
    font,face,units=instance(*settings)
    surf=sk.Surface(1480,1360)
    c=surf.getCanvas()
    c.clear(0)
    c.translate(185.,960.)
    c.drawPath(face.getPaths([index])[0],paint(0xFFFFFF))
    alpha=surf.makeImageSnapshot().toarray()[:,:,3]>127
    present=np.any(alpha,axis=1)
    return present,np.argmax(alpha,1)-185,1480-np.argmax(alpha[:,::-1],1)-185
def details(words,settings):
    font,face,units=instance(*settings)
    buf=hb.Buffer();buf.add_str(words);buf.guess_segment_properties()
    hb.shape(font,buf,{'kern':True,'liga':True})
    glyphs=list(zip(buf.glyph_positions,buf.glyph_infos))
    result=[]
    for i,((a,u),(b,v)) in enumerate(zip(glyphs,glyphs[1:])):
        pair=words[u.cluster:v.cluster+1]
        if ' ' in pair:continue
        p,left,right=edges(settings,u.codepoint)
        q,head,tail=edges(settings,v.codepoint)
        rows=p&q
        if not np.any(rows):continue
        space=head[rows]+a.x_advance+b.x_offset-right[rows]-a.x_offset
        result.append((i,pair,int(space.min()),int(np.quantile(space,.13))))
    return result
if __name__=='__main__':
    for s,k in [('GitHub Copilot',SIGN),('Next edit suggestions',SUB),
            ('Change one thing.',TITLE),('And the other half?',TITLE)]:
        print(s)
        print(' '.join(f'{pair} {gap}/{median}' for i,pair,gap,median in details(s,k)))
