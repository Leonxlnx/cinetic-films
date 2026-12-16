"""Offline reimport and mask audit of both optional poster assets with resvg."""
from export_posters import *
from render import Layer
import json

def readback(svg):
    from resvg_py import svg_to_bytes
    png=svg_to_bytes(svg_string=ET.tostring(svg,encoding='unicode'),skip_system_fonts=True)
    pixels=cv.imdecode(np.frombuffer(png,np.uint8),cv.IMREAD_UNCHANGED)
    if pixels is None:raise ValueError('Decode failed.')
    if pixels.shape[2]==3:pixels=cv.cvtColor(pixels,cv.COLOR_BGR2BGRA)
    return pixels

def extend(doc,margin):
    outerW=1920+2*margin
    outerH=1080+2*margin
    doc.set('width',str(outerW))
    doc.set('height',str(outerH))
    doc.set('viewBox',f'0 0 {outerW} {outerH}')
    art=doc.find("./*[@id='Artwork']")
    art.set('transform',f'translate({margin} {margin})')
    return art

def isolate(parent,omit):
    for child in list(parent):
        if child.get('id') in omit:parent.remove(child)
        else:isolate(child,omit)

def reference(j):
    floating=Layer(1920,1080)
    floating.begin()
    for word in headings(float(j)):stamp(floating.c,*word)
    imprint(floating.c)
    score(floating.c,j)
    floating.end()
    return floating.pixel[:,:,3]

def evaluate(name,data,j,stage,proof):
    guard.budget(ROOT)
    margin=48
    doc=ET.fromstring(data)
    art=extend(doc,margin)
    all_pixels=readback(doc)
    rgba=all_pixels[margin:-margin,margin:-margin]
    outer=all_pixels[:,:,3].copy()
    outer[margin:-margin,margin:-margin]=0
    leak=int(np.count_nonzero(outer))
    if leak:raise ValueError(f'{leak} pixels outside the frame mask')
    if int(rgba[:,:,3].min())<254:raise ValueError('The opaque artboard has a hole.')
    isolate(art,{'Ball','Cast','Core','Grain','Court'})
    vector=readback(doc)[margin:-margin,margin:-margin,3]
    target=reference(j)
    maskA=vector>127
    maskB=target>127
    iou=np.count_nonzero(maskA&maskB)/np.count_nonzero(maskA|maskB)
    if iou<.98:raise ValueError(f'Text outlines changed (IoU {iou:.5f}).')
    def picture(g,b):poster(g,float(j),0.,0.,1.)
    actual=stage.photo(picture,0.)
    expected=np.frombuffer(actual,np.uint8).reshape((1080,1920,3))
    rendered=cv.cvtColor(rgba,cv.COLOR_BGRA2RGB)
    err=cv.absdiff(rendered,expected)
    mae=float(err.mean())
    if mae>10.:raise ValueError('Imported artwork differs significantly from film artwork.')
    name=name.stem
    cv.imwrite(str(proof/(name+'.png')),rgba)
    cv.imwrite(str(proof/(name+'-outlines.png')),vector)
    small=cv.resize(rgba[:,:,:3],(800,450),interpolation=cv.INTER_AREA)
    cv.imwrite(str(proof/(name+'-proof.jpg')),small,[cv.IMWRITE_JPEG_QUALITY,96])
    return dict(poster=name,sha256=hashlib.sha256(data).hexdigest(),
                shape='1920x1080',leaked_pixels=leak,outline_IoU=round(iou,6),
                mean_RGB_error_0_to_255=round(mae,4))

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path,nargs='?',default=ROOT/'posters')
    parser.add_argument('--out',type=Path,default=S/'poster-check')
    parser.add_argument('--lib',type=Path,help='Optional local resvg-py installation directory')
    args=parser.parse_args()
    if args.lib:sys.path.insert(0,str(args.lib.resolve()))
    import resvg_py
    names=[args.source/(k+'.svg') for k in ['Serve','Ace']]
    a,b=[n.read_bytes() for n in names]
    ids=verify(a,0)
    if ids!=verify(b,1):raise ValueError('Layer names or order do not agree.')
    args.out.mkdir(exist_ok=True,parents=True)
    stage=Stage(1920,1)
    try:
        result=dict(renderer='resvg',layer_order=[n for tag,n in ids],
                    frames=[evaluate(name,data,j,stage,args.out) for j,(name,data) in enumerate(zip(names,[a,b]))])
    finally:stage.close()
    report=json.dumps(result,indent=2)
    (args.out/'import.json').write_text(report,encoding='utf-8')
    print(report)
if __name__=='__main__':main()
