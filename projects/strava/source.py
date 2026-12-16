"""Fetch the independent map layers and extract official brand marks."""
from pathlib import Path
import sys, json, os, hashlib
BASE=Path(__file__).resolve().parent
sys.path[:0]=[str(BASE.parent), str(BASE/'vendor')]
import guard
guard.gentle()
import requests, cv2 as cv
cv.setNumThreads(2)
import numpy as np
from PIL import Image
from shapely import geometry,ops
from bs4 import BeautifulSoup
import pyproj
from math import *
cache=BASE/'cache'
data=BASE/'assets'
sources={}
useragent={'User-Agent':'StelvioFilm/1.0 arts study (GIS visualisation)'}
def fetch(path,url):
    if not path.exists():
        r=requests.get(url,timeout=80,headers=useragent)
        r.raise_for_status()
        if path.suffix=='.jpg' and not r.content.startswith(b'\xff\xd8'):
            raise ValueError(r.text[:400])
        path.write_bytes(r.content)
    sources[path.name]=dict(url=url,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(path.name,path.stat().st_size,flush=True)
    return path
def marks():
    raw=fetch(cache/'strava.html','https://www.strava.com/')
    root=BeautifulSoup(raw.read_text('utf8'),'html.parser')
    for el in ['echelon','logo']:
        svg=root.select_one(f'svg[aria-labelledby=lopc-desktop-nav-strava-{el}]')
        _,_,w,h=svg.attrs['viewbox'].split()
        del svg.attrs['style']
        svg.attrs.update(width=w,height=h)
        for p in svg.select('path'):
            print(p.attrs.get('fill'))
            p.attrs['fill']='#ffffff'
        (data/f'{el}.svg').write_text(str(svg).replace('viewbox','viewBox'),'utf8')
def typefaces():
    prefix='https://raw.githubusercontent.com/google/fonts/main/ofl/barlowcondensed/'
    for local,source in [('Race.ttf','BarlowCondensed-BlackItalic.ttf'),('Drive.ttf','BarlowCondensed-ExtraBoldItalic.ttf'),('Barlow-OFL.txt','OFL.txt')]:
        fetch(data/local,prefix+source)
def ss38():
    raw=fetch(cache/'routesample.json','https://geoservices1.civis.bz.it/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames=p_bz-TransportNetwork:LinksSequences-Queryable&bbox=611500,5153700,612100,5154100&outputFormat=application%2Fjson')
    road=next(x for x in json.loads(raw.read_bytes())['features'] if x['properties']['ACRONYM']=='SS.38')
    all_parts=ops.linemerge(geometry.shape(road['geometry']))
    climb=next(x for x in all_parts.geoms if x.bounds[0]<623000)
    if climb.coords[0][0]>climb.coords[-1][0]:
        climb=climb.reverse()
    xy=np.array([climb.interpolate(k).coords[0] for k in range(25000)])
    np.save(data/'ss38.npy',xy)
    print(xy[::1000])
def map_data():
    scope='&bbox=610500,5153000,622100,5164100&outputFormat=application%2Fjson'
    for title,layer in [('roads','p_bz-TransportNetwork:LinksSequences-Queryable'),('water','p_bz-Hydrology:Watercourses')]:
        fetch(cache/f'{title}.json',f'https://geoservices1.civis.bz.it/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames={layer}'+scope)
def terrain():
    return fetch(data/'terrain.tif','https://geoservices9.civis.bz.it/geoserver/wcs?service=WCS&version=2.0.1&request=GetCoverage&coverageId=p_bz-Elevation__DigitalTerrainModel-2.5m&format=image/tiff&subset=E(608000,618240)&subset=N(5148800,5159040)')
def aerial(path='aerial',start=(609280,5151360),span=7680,res=4096):
    x,y=start
    return fetch(data/(path+'.jpg'),f'https://geoservices.buergernetz.bz.it/mapproxy/ows?service=WMS&version=1.3.0&request=GetMap&layers=p_bz-Orthoimagery:Aerial-2023-RGB&styles=&crs=EPSG:25832&bbox={x},{y},{x+span},{y+span}&format=image/jpeg&width={res}&height={res}')
def photography():
    for level,x0,y0,span,n in [('outer',609280,5151360,7680,2),
                              ('pass',610800,5152800,3072,3)]:
        for row in range(n):
            for col in range(n):
                length=span//n
                aerial(f'{level}-{row}-{col}',(x0+length*col,y0+length*(n-1-row)),length,1920)
def backdrop():
    # Tilezen Terrarium. Reproject a wider ring of mountains behind the LiDAR.
    proj=pyproj.Transformer.from_crs(25832,3857,always_xy=True)
    X,Y=np.meshgrid(np.linspace(582400,643840,2048),np.linspace(5184640,5123200,2048))
    xm,ym=proj.transform(X,Y)
    z=11
    px=(.5+xm/40075016.68557849)*2**z
    py=(.5-ym/40075016.68557849)*2**z
    x0=int(px.min());y0=int(py.min())
    x1=int(px.max());y1=int(py.max())
    H=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),'float32')
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            image=fetch(cache/f'bg-{x}-{y}.png',f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png')
            b,g,r=cv.split(cv.imread(str(image)).astype('float32'))
            H[256*(y-y0):256*(y-y0+1),256*(x-x0):256*(x-x0+1)]=r*256+g+b/256-32768
    out=cv.remap(H,((px-x0)*256-.5).astype('float32'),((py-y0)*256-.5).astype('float32'),cv.INTER_CUBIC)
    np.save(data/'horizon.npy',out)
if __name__=='__main__':
    cache.mkdir(exist_ok=True)
    data.mkdir(exist_ok=True)
    for job in (marks,typefaces,ss38,map_data,terrain,photography,backdrop):
        try:job()
        except Exception as ex:print(job.__name__,ex)
    (data/'receipt.json').write_text(json.dumps(sources,indent=2),'utf8')
