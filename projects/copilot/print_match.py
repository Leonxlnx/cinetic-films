"""Compare the camera's flat opening with an exact sampled frame of after.svg."""
from film import *
from xml.etree import ElementTree as ET
import hashlib

def reference(path,step=2,scale=2):
    # Read the file people can actually open. Sample both the 48 paths and
    # their moving gradient endpoints at the open hold, 4.0 s into the loop.
    tree=ET.fromstring(path.read_bytes())
    for node in tree.iter():
        node.tag=node.tag.removeprefix('{http://www.w3.org/2000/svg}')
    for node in tree.iter():
        for animation in list(node):
            if animation.tag!='animate':continue
            assert step in (0,2)
            assert animation.attrib['keyTimes'].split(';')[step]==('0' if step==0 else '.5')
            node.set(animation.attrib['attributeName'],animation.attrib['values'].split(';')[step])
            node.remove(animation)
    tree.attrib['xmlns']='http://www.w3.org/2000/svg'
    # Keep the SVG in the same header-free form as the source files.
    # The Expat reader in Skia rejects the non-standard 'utf8' label.
    raw=ET.tostring(tree,encoding='utf-8',xml_declaration=False)
    pic=sk.SVGDOM.MakeFromStream(sk.MemoryStream(raw))
    if pic is None:raise ValueError(('Could not parse sampled SVG',path,step,raw[:100]))
    surface=sk.Surface(1920*scale,1080*scale)
    c=surface.getCanvas();c.scale(scale,scale)
    pic.render(c)
    rgb=surface.makeImageSnapshot().toarray()[:,:,[2,1,0]]
    return cv.resize(rgb,(1920,1080),interpolation=cv.INTER_AREA)

def errors(a,b):
    # Compare coverage and interior ink separately. The SVG has .58 px
    # matching strokes on all path edges to prevent browser hairlines.
    def mask(x):return np.max(np.abs(x.astype('i2')-np.int16([8,12,16])),axis=2)>28
    m,n=mask(a),mask(b)
    area=int((m|n).sum())
    close=cv.distanceTransform((~n).astype('u1'),cv.DIST_L2,5)
    far=cv.distanceTransform((~m).astype('u1'),cv.DIST_L2,5)
    q=np.r_[close[m],far[n]]
    clean=cv.erode((m&n).astype('u1'),np.ones((7,7),'u1')).astype(bool)
    diff=cv.absdiff(a,b)
    # A same-size contour can still have an ink error along the inner crease.
    return dict(reference_area=int(m.sum()),camera_area=int(n.sum()),coverage_iou=round(float((m&n).sum())/area,7),
                max_outside_px=round(float(q.max()),4),farther_than_1px=int((q>1.).sum()),
                interior_mae=round(float(diff[clean].mean()),5),interior_p99=round(float(np.quantile(diff[clean],.99)),4))

def inspect(filename='print-match',frame=2047):
    file=ROOT/'extras'/'after.svg'
    reference_image=reference(file)
    camera=Film(1920,2.)
    test=camera.frame(frame,samples=6)
    result=errors(reference_image,test)
    result.update(frame=frame,output_hash=hashlib.sha256(test).hexdigest(),
                  reference=hashlib.sha256(file.read_bytes()).hexdigest())
    print(result,flush=True)
    path=ROOT/'research'/filename
    path.mkdir(exist_ok=True,parents=True)
    photos=[reference_image,test,cv.convertScaleAbs(cv.absdiff(reference_image,test),alpha=5.)]
    view=Image.new('RGB',(3*479,288+3*207),(14,18,24))
    p=ImageDraw.Draw(view)
    for i,photo in enumerate(photos):
        image=Image.fromarray(photo)
        x=i*479
        view.paste(image.resize((472,266),Image.Resampling.LANCZOS),(x,0))
        p.text((x+4,267),['Generated SVG','Camera at full opening','Absolute difference, 5x'][i],(191,203,224))
        for k,(u,v) in enumerate([(885,251),(966,541),(1294,774)]):
            view.paste(image.crop((u-236,v-101,u+236,v+101)),(x,288+k*207))
    view.save(path/'comparison.png')
    (path/'measurements.json').write_text(json.dumps(result,indent=2),'utf8')
    return result
def models(folder):
    # Test the three *real* SVG files at both stationary poses.
    # This removes the cinematic lights and camera angle but retains
    # every source vertex and the face/return color calculations.
    from press import view
    records=[]
    lens=Film(1920,2.)
    st=lens.stage
    sheet=Image.new('RGB',(3*391,6*238),(12,17,26))
    pen=ImageDraw.Draw(sheet)
    for name,pair in [('before',(0.,0.)),('between',(1.,0.)),('after',(1.,1.))]:
        file=ROOT/'extras'/(name+'.svg')
        for step in (0,2):
            budget(ROOT)
            def expose(t,tm):
                st.open()
                st.press.draw(t,view(d=2300.),split=pair,spread=(step*.5,)*2,amount=0.)
            before=reference(file,step=step)
            after=lens.lens.output(expose,2047./60.,1)
            data=errors(before,after)
            data.update(svg=name,phase=step,frame=None,source=hashlib.sha256(file.read_bytes()).hexdigest())
            print(name,step,data['coverage_iou'],data['interior_mae'],data['max_outside_px'],flush=True)
            index=len(records)
            for x,pic in enumerate((before,after,cv.convertScaleAbs(cv.absdiff(before,after),alpha=5.))):
                thumb=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)
                sheet.paste(Image.fromarray(thumb),(x*391,index*238))
                pen.text((x*391+4,index*238+218),name+'  '+str(step)+'  '+['SVG','Renderer','Difference x5'][x],(172,198,219))
            records.append(data)
            if name=='after' and step==2:
                authentic=lens.frame(2047,samples=6)
                delta=cv.absdiff(after,authentic)
                data['frame']=2047
                data['lit_comparison']=dict(mae=round(float(delta.mean()),7),peak=int(delta.max()),
                                            over_8=int((delta.max(axis=2)>8).sum()))
    folder.mkdir(exist_ok=True,parents=True)
    sheet.save(folder/'six-states.jpg',quality=97,subsampling=0)
    (folder/'six-states.json').write_text(json.dumps(records,indent=2),'utf8')
    return records
if __name__=='__main__':inspect()
