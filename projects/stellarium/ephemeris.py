"""NASA JPL Horizons, topocentric observer at the Dallas site from Stellarium 26.3."""
from inputs import *
from urllib.parse import urlencode
import numpy as np
from math import *
from functools import lru_cache
API='https://ssd.jpl.nasa.gov/api/horizons.api'
MANUAL='https://ssd-api.jpl.nasa.gov/doc/horizons.html'
SITE=(-96.80667,32.78306,.139)
def url(year,body):
    q=dict(COMMAND=body,OBJ_DATA='NO',MAKE_EPHEM='YES',EPHEM_TYPE='OBSERVER',CENTER='coord@399',
           COORD_TYPE='GEODETIC',SITE_COORD=','.join(map(str,SITE)),START_TIME=f'{year}-04-08 17:20',
           STOP_TIME=f'{year}-04-08 20:05',STEP_SIZE='1 min',QUANTITIES='4,13',EXTRA_PREC='YES',
           CSV_FORMAT='YES',APPARENT='AIRLESS')
    return API+'?format=json&'+urlencode({k:"'"+str(v)+"'" for k,v in q.items()})
@lru_cache(None)
def table(year,body):
    p=A/f'dallas-{year}-{body}.json'
    if not p.exists():get(p,url(year,body),MANUAL,'NASA JPL Horizons')
    resp=json.loads(p.read_bytes())
    if 'error'in resp:raise RuntimeError(resp['error'])
    raw=resp['result'].split('$$SOE')[1].split('$$EOE')[0]
    rows=np.array([[float(z)for z in l.split(',')[3:6]]for l in raw.splitlines()if l.strip()])
    if rows.shape!=(166,3):raise ValueError(rows.shape)
    return rows
def data(year,s,body):
    rows=table(year,body)
    at=(s+40*60)/60.
    i=max(0,min(len(rows)-2,int(at)))
    return rows[i]+(rows[i+1]-rows[i])*(at-i)
def position(year,s):
    az,el,d=data(year,s,10)
    azm,elm,dm=data(year,s,301)
    b=radians(elm)
    a=radians(el)
    delta=radians(azm-az)
    x=cos(b)*sin(delta)
    y=sin(a)*cos(b)*cos(delta)-cos(a)*sin(b)
    r=radians(d/7200.)
    return float(x/r),float(y/r),float(dm/d),float(d/3600.),float(el),float(az)
if __name__=='__main__':
    for year in (2024,2025,2026):
        for body in (10,301):
            v=table(year,body)
            print(year,body,v[80])
        for t in (1080,2175,2438.2,2443,2559):
            print(t,position(year,t))

