"""Check the launch mark and the feature line on the final held frame.

The reference is the original 527 × 69 crop. The authored render lifts its
blue-gray paper to white. Measure contours separately from that small change
in contrast. Nothing from this check is used as artwork.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master
from space import *

def transform(image):
    # After the camera settles the official mark is 1,110 wide, center
    # (960,445) in the 1,920 × 1,080 composition. Sample at texel centers.
    h,w=image.shape[:2]
    dx=(1110./527.)*w/1920.
    dy=(1110./527.)*h/1080.
    matrix=np.float64([[dx,0,w*.5-.5-dx*263.],
                       [0,dy,h*445./1080.-.5-dy*34.]])
    return cv.warpAffine(image,matrix,(527,69),flags=cv.WARP_INVERSE_MAP|cv.INTER_CUBIC)
def matte(pic):
    y=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)
    return np.clip((247.-y.astype('f'))/212.,0.,1.)
def edge(m):
    visible=np.uint8(m>.5)
    return visible>cv.erode(visible,np.ones((3,3),'u1'))
def report(reference,registered):
    reference=matte(reference)
    registered=matte(registered)
    a=edge(reference);b=edge(registered)
    distances=cv.distanceTransform(np.uint8(~a),cv.DIST_L2,cv.DIST_MASK_PRECISE)
    all_d=distances[b] if np.any(b) else [1000.]
    am=reference>.5;bm=registered>.5
    iou=(am&bm).sum()/max(1,(am|bm).sum())
    return dict(coverage_ratio=round(float(registered.sum()/reference.sum()),5),
                median_contour_distance=round(float(np.median(all_d)),3),
                contour_distance_p95=round(float(np.percentile(all_d,95)),3),
                contour_distance_max=round(float(np.max(all_d)),3),mask_iou=round(float(iou),5))
def placement(image):
    h,w=image.shape[:2]
    ink=matte(image)>.48
    grids={}
    for name,l,t,r,b in (('mark',320,314,1600,561),('icon',524,574,714,770),('feature',714,574,1440,770)):
        x0=round(l*w/1920);y0=round(t*h/1080)
        y,x=np.nonzero(ink[y0:round(b*h/1080),x0:round(r*w/1920)])
        if not len(x):continue
        box=[x.min()+x0,y.min()+y0,x.max()+x0+1,y.max()+y0+1]
        grids[name]=list(map(int,box))
    if len(grids)==3:
        mark=grids['mark'];icon=grids['icon'];caption=grids['feature']
        grids.update(icon_clearance_px=caption[0]-icon[2],
                    row_clearance_px=min(icon[1],caption[1])-mark[3],
                    feature_height_px=caption[3]-caption[1],
                    mark_height_px=mark[3]-mark[1])
    return grids
def check(folder,image):
    source=cv.imread(str(ROOT/'refs/first-hero.png'),cv.IMREAD_COLOR)[331:400,387:914]
    rows=[source]
    result={}
    sizes=[1920,390,360,320]
    samples=[]
    for width in sizes:
        if width==1920:pic=image
        else:pic=cv.resize(image,(width,round(width*9/16)),interpolation=cv.INTER_AREA)
        aligned=transform(pic)
        metrics=report(source,aligned)
        metrics.update(placement(pic))
        result[str(width)]=metrics
        rows.append(aligned)
        if width<1000:
            samples.append(cv.copyMakeBorder(pic,2,2,(390-width)//2,(390-width)//2,
                                         cv.BORDER_CONSTANT,value=(235,235,235)))
    master.write(folder/'lockup.json',result)
    cv.imwrite(str(folder/'mark.png'),np.vstack(rows))
    cv.imwrite(str(folder/'feature.png'),np.vstack(samples))
    print('Contour at 1920 and gap at 360',result['1920']['mask_iou'],result['360'].get('icon_clearance_px'),flush=True)
    return result
if __name__=='__main__':
    from finish import grab,END_FRAME
    check(C/'master',grab(ROOT/'final.mp4',END_FRAME-1))
