"""Measure how much of a match cut really lines up on its authored beat."""
from pathlib import Path
import sys,argparse,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import render as r
import cinema
from clockwork import FPS,T,FRAMES
import cv2 as cv
import numpy as np

PROJECT=""" // Register the full silhouette of each key to its vector cap at a flat gate.
 bool cap=(u_profile==1&&data.x==18.)||(u_profile==2&&(data.x==13.||data.x==16.));
 if(cap&&u_flat>.0){
     vec4 fixedQ=u_cam*u_obj*vec4(p.xy,.0,1.);
     q.xy=mix(q.xy,fixedQ.xy*(q.w/fixedQ.w),u_flat);
 }
"""
def matched_surface():
    original=cinema.source
    def modified(name):
        text=original(name)
        if name=='machinery.vert' and 'Register the full silhouette' not in text:
            return text.replace(' q.xy+=u_shift',PROJECT+' q.xy+=u_shift')
        return text
    cinema.source=modified

def shots(studio,beat,n,offset):
    pair=[]
    for b in (beat-offset,beat+offset):
        q=np.frombuffer(r.photo(studio,b*T,n),'u1').reshape(studio.h,studio.w,3)
        pair.append(cv.cvtColor(q,cv.COLOR_RGB2BGR))
    return pair

def overlay(rgb,w):
    if w==rgb.shape[1]:return rgb
    return cv.resize(rgb,(w,round(rgb.shape[0]*w/rgb.shape[1])),interpolation=cv.INTER_AREA)
def accents(a):
    x=a.astype('f')
    hot=(x[:,:,2]-x[:,:,0]>55.)&(x[:,:,2]>174.)
    return hot
def cut(studio,beat,pair,size):
    a,d=pair
    delta=np.abs(a.astype('f')-d)
    gate=delta.max(2)
    lit=accents(a);hot=accents(d)
    m=np.count_nonzero(hot^lit)
    mismatch=m/max(1,np.count_nonzero(hot|lit))
    gray_a=cv.cvtColor(a,cv.COLOR_BGR2GRAY)
    gray_d=cv.cvtColor(d,cv.COLOR_BGR2GRAY)
    a_edges=cv.Canny(gray_a,43,92)
    d_edges=cv.Canny(gray_d,43,92)
    # Symmetric contour distance in final-frame pixels.
    norm=1920./studio.w
    def distance_edges(src,dst):
        gate=cv.distanceTransform(255-dst,cv.DIST_L2,5)
        return gate[src>0]*norm
    geo=np.r_[distance_edges(a_edges,d_edges),distance_edges(d_edges,a_edges)]
    med,upper=np.percentile(geo,[50.,93.]) if len(geo)>0 else (0.,0.)
    result=dict(beat=beat,mad=round(float(delta.mean()),3),changed=round(float((gate>31.).mean()),6),
                yellow_mismatch=round(float(mismatch),6),median_px=round(float(med),3),p93_px=round(float(upper),3))
    print(result,flush=True)
    mask=np.dstack((d_edges.astype('f'),.7*d_edges+.22*a_edges,a_edges.astype('f'))).clip(0,255).astype('u1')
    row=np.hstack([overlay(panel,size) for panel in [a,d,(delta*2.).clip(0,255).astype('u1'),mask]])
    foot=np.full((26,row.shape[1],3),22,'u1')
    note=f'{beat:.2f}  /   mean delta {delta.mean():.2f}  /  high change {(gate>31.).mean()*100.:.2f}%  /  yellow error {mismatch*100.:.1f}%  /   edge p93 {upper:.1f} px'
    cv.putText(foot,note,(9,18),cv.FONT_HERSHEY_DUPLEX,.48,(154,194,228),1,cv.LINE_AA)
    return np.vstack([row,foot]),result
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('-w',default=768,type=int)
    args.add_argument('-q',default=0,type=int)
    args.add_argument('-n',default=1,type=int)
    args.add_argument('-b',type=float,nargs='+',default=[18.64,24.,36.,40.06,46.86,52.,92.,93.21])
    args.add_argument('--size',default=320,type=int)
    args.add_argument('--name',default='joins')
    args.add_argument('--offset',default=.000001,type=float)
    args.add_argument('--project',action='store_true')
    a=args.parse_args()
    if a.project:matched_surface()
    s=r.Studio(a.w,a.q)
    r.prepare_stage(s);r.prepare_resonator(s)
    panels=[];metrics=[]
    for b in a.b:
        panel,counts=cut(s,b,shots(s,b,a.n,a.offset),a.size)
        panels.append(panel);metrics.append(counts)
    cv.imwrite(str(r.F/(a.name+'.png')),np.vstack(panels))
    (r.C/(a.name+'.json')).write_text(json.dumps(metrics,indent=2),encoding='utf8')

