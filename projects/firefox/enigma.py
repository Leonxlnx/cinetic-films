"""Produce a local shaded relief from actual NCEI bathymetry. Editorial use only."""
from source import *
import numpy as np
from math import cos,radians
import cv2
cv2.setNumThreads(1)
BASE='https://oceanwatch.pifsc.noaa.gov/erddap/griddap/ETOPO_2022_v1_15s'
AREA='.csv?z[(10.92):1:(11.92)][(143.78):1:(145.78)]'
CRUISE='https://www.ncei.noaa.gov/waf/okeanos-rov-cruises/ex1605l1/'
WIDTH=2560
HEIGHT=1400
SPAN_KM=48.0
ANCHOR=(.405,.546)
PAPER='#F5F9F8'
MINT='#D3E7E1'
LONGITUDE,LATITUDE=144.8044641,11.42904194
KX=111.36*cos(radians(LATITUDE))
KY=110.67
def get_records():
    catalog=page(CRUISE,'dive04')
    target=catalog.find('a',href=lambda s:s and 'DIVE04_Path.kml' in s)['href']
    kml=grab(target,'refs/dive04.kml')
    grid=grab(BASE+AREA,'refs/etopo.csv',timeout=50)
    return kml,grid
def project_route(kml):
    src=kml.read_text('utf8')
    path=[(float(i),float(j)) for i,j in re.findall(r'([\d.]+),([\d.]+),0',src)]
    a=np.asarray(path,dtype=np.float64)
    assert a.shape==(5097,2)
    a[:,0]=(a[:,0]-LONGITUDE)*KX
    a[:,1]=-(a[:,1]-LATITUDE)*KY
    # Loosely simplify subpixel navigation fluctuations, preserving both endpoints.
    from scipy.ndimage import gaussian_filter1d
    b=gaussian_filter1d(a,4,axis=0,mode='nearest')
    b[0]=a[0];b[-1]=a[-1]
    track=cv2.approxPolyDP(b.astype(np.float32),.014,False).reshape(-1,2)
    return track.tolist()
def elevations(p):
    rows=np.loadtxt(str(p),delimiter=',',dtype=np.float64,skiprows=2)
    lat=np.unique(rows[:,0]);lon=np.unique(rows[:,1])
    elev=rows[:,2].reshape(len(lat),len(lon)).astype('float32')
    return lat,lon,elev
def project_map(lat,lon,elev,w,h):
    x=np.arange(w);y=np.arange(h)
    dx=SPAN_KM/w
    lons=(x-w*ANCHOR[0])*dx/KX+LONGITUDE
    lats=LATITUDE-(y-h*ANCHOR[1])*dx/KY
    # Resample the local geographic grid in an equal-distance tangent plane.
    from scipy.interpolate import RectBivariateSpline
    fit=RectBivariateSpline(lat,lon,elev,kx=3,ky=3)
    z=fit(lats[::-1],lons)[::-1].astype('float32')
    return z,dx
def palette(v):
    return [int(v[i:i+2],16) for i in (5,3,1)]
def relief(z,dx,style=0):
    # Subtle relief, engraved 200 m contours and a heavier 1 km index.
    gy,gx=np.gradient(z)
    slope=np.sqrt(gx*gx+gy*gy)
    light=(gx*.70+gy*.68)/(dx*1e3)
    light=light/np.sqrt(1+(slope/(dx*1000))**2)
    depth=-z
    vals=[1900,2600,3200,3820,4420,5000,5600,6200]
    if style==0:
        inks=['#E6EED8','#C1E5CF','#8ACCC0','#5BB0A9','#33828A','#195D6E','#14445A','#0F3048']
    else:
        inks=['#E8EDD1','#D7E5CB','#BADFD1','#ADD8CF','#8AC9BF','#6EAEA9','#528E97','#416A80']
    pigments=np.asarray([palette(i) for i in inks],dtype='float32')
    pitch=200
    step=np.round(depth/pitch).astype(np.int32)
    index=(step%5==0).astype(np.float32)
    close=np.abs(depth-pitch*step)
    distance=close/np.maximum(slope,.025)
    weight=(.52+.29*index)*(1.13 if style==0 else .97)
    line=np.exp(-.5*(distance/weight)**2)*(.23+.16*index)
    color=np.empty((*depth.shape,3),dtype='uint8')
    for ch in range(3):
        data=np.interp(depth,vals,pigments[:,ch]).astype(np.float32)
        data+=light*(88 if style==0 else 69)
        data=data*(1-line)+(212 if style==0 else 56)*line
        color[:,:,ch]=np.uint8(np.clip(data+.5,1,253))
    return color
def make(w=WIDTH,h=HEIGHT,alt=False,offline=False):
    guard.budget(ROOT,10)
    kml,g=((ROOT/'refs'/'dive04.kml',ROOT/'refs'/'etopo.csv') if offline else get_records())
    points=project_route(kml)
    hfile=ROOT/'files'/'dive-track.json'
    info={'span_km':SPAN_KM,'w':w,'h':h,'anchor':ANCHOR,'km':points}
    hfile.write_text(json.dumps(info,separators=(',',':')),encoding='utf-8')
    z,dx=project_map(*elevations(g),w,h)
    for i in range(2 if alt else 1):
        art=relief(z,dx,i)
        guard.budget(ROOT,10)
        name='enigma' if not i else 'enigma-alt'
        if not cv2.imwrite(str(ROOT/'files'/(name+'.png')),art,[cv2.IMWRITE_PNG_COMPRESSION,2]):raise RuntimeError('write')
        mini=cv2.resize(art,(960,525),interpolation=cv2.INTER_AREA)
        cv2.imwrite(str(ROOT/'style'/(name+'.jpg')),mini,[cv2.IMWRITE_JPEG_QUALITY,96])
    print(f'NCEI ETOPO 2022 and DIVE04. Depth range {float(z.min()):.1f} to {float(z.max()):.1f}. {len(points)} simplified route points.',flush=True)
if __name__=='__main__':make(alt=True)

