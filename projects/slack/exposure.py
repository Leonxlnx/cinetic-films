"""A bounded shortcut for the fully covered, dimmed desktop behind the dialog.

Stage supplies its own BGRA raster memory. At the edges of the camera move
the original clipped Skia painting still applies. No device pixels or
separate processes are inspected.
"""
from contextlib import contextmanager
import cv2

raster=None

@contextmanager
def stage(c,array):
    global raster
    old=raster
    raster=(c,array)
    try:yield
    finally:raster=old

def darken_when_covered(c,w,h,r,amount,tint):
    if raster is None or c is not raster[0]:return False
    a=raster[1]
    m=c.getTotalMatrix()
    if abs(m.getSkewX())+abs(m.getSkewY())>.00001:return False
    sx,sy=m.getScaleX(),m.getScaleY()
    x,y=m.getTranslateX(),m.getTranslateY()
    if sx<0 or sy<0:return False
    if x+r*sx>=-1. or x+(w-r)*sx<a.shape[1]+1.:return False
    if y+r*sy>=-1. or y+(h-r)*sy<a.shape[0]+1.:return False
    k=(255-round(float(amount)*255))/255.
    cv2.multiply(a,(k,k,k,1.),dst=a)
    offset=tuple(round(((tint>>shift)&255)*(1.-k)) for shift in (0,8,16))
    cv2.add(a,(*offset,0),dst=a)
    return True
