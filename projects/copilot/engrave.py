"""Contour checks on the two Tab legends, in screen coordinates."""
from reader import *
from fontTools.ttLib import TTFont
import uharfbuzz as hb

def legend(settings,features,tracking):
    font,face,units=instance(*settings)
    buf=hb.Buffer();buf.add_str('Tab');buf.guess_segment_properties()
    hb.shape(font,buf,features)
    glyphs=[v.codepoint for v in buf.glyph_infos]
    parts=face.getPaths(glyphs)
    outline=sk.Path()
    shift=0.
    with TTFont(instance_path(*settings)) as table:
        titles=[table.getGlyphName(n) for n in glyphs]
        counts=[len(table['glyf'][n].coordinates) for n in titles]
    for g,p in zip(parts,buf.glyph_positions):
        outline.addPath(g,shift+p.x_offset,-p.y_offset)
        shift+=p.x_advance+tracking*units
    width=max(0.,shift-tracking*units)
    b=outline.computeTightBounds()
    return dict(shape=outline,units=units,width=width,advance=tracking,
                glyphs=titles,points=counts,box=[b.left(),b.top(),b.right(),b.bottom()])

def flat_mask(key):
    img=sk.Surface(660,310)
    c=img.getCanvas()
    c.clear(0xff000000)
    x,y,r,b=key['box']
    fit=601./(r-x)
    c.translate(330.,155.)
    c.scale(fit,fit)
    c.translate(-.5*(x+r),-.5*(y+b))
    c.drawPath(key['shape'],paint(0xFFFFFF))
    return img.makeImageSnapshot().toarray()[:,:,0]

def compare(out):
    original=legend(MENU,features('Tab',MENU),0.)
    prior=legend(LABEL,{'kern':True,'liga':True},-.03)
    embossed=legend(LABEL,features('Tab',LABEL),TAB_SPACE)
    mask=flat_mask(original)
    sheet=Image.new('RGB',(2*661,2*335),(11,14,20))
    pen=ImageDraw.Draw(sheet)
    data=[]
    for j,key in enumerate((prior,embossed)):
        label='Original legend' if not j else 'Updated legend'
        inside=flat_mask(key)
        union=np.maximum(mask,inside)
        common=np.minimum(mask,inside)
        overlap=round(float(common.sum()/union.sum()),5)
        score=round(float(np.corrcoef(inside.flatten(),mask.flatten())[1,0]),6)
        dist=cv.distanceTransform((inside<127).astype('u1'),cv.DIST_L2,5)
        away=float(dist[mask>128].max()*20./601.)
        summary=dict(label=label,coverage_iou=overlap,correlation=score,edge_at_390=round(away,5),
                  **{n:x for n,x in key.items() if n!='shape'})
        data.append(summary)
        shade=(mask.astype('f4')[:,:,None]/255.)*np.array([226.,226.,226.])+np.array([4.,13.,22.])
        combined=np.dstack((mask,inside,common))
        sheet.paste(Image.fromarray(np.uint8(shade)),(j*661,0))
        sheet.paste(Image.fromarray(combined),(j*661,335))
        pen.text((j*661+11,311),'Printed shortcut   '+str(original['glyphs']),(173,190,224))
        pen.text((j*661+11,649),label+'    '+str(key['glyphs'])+'    intersection / union '+str(overlap),(173,190,224))
        print(label,summary,flush=True)
    assert original['glyphs']==embossed['glyphs']
    assert original['points']==embossed['points']
    assert data[1]['coverage_iou']>data[0]['coverage_iou']
    folder=ROOT/'research'/out
    folder.mkdir(exist_ok=True,parents=True)
    sheet.save(folder/'forms.png')
    (folder/'forms.json').write_text(json.dumps(data,indent=2),'utf8')
    return data

if __name__=='__main__':compare('margin-b')
