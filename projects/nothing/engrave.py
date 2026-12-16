"""Crisp physical pad print and laser etching maps. No canned textures."""
from typework import *
from machine import *

def carve(w,h,k):
    sf=surface(round(w*k),round(h*k))
    can=sf.getCanvas();can.clear(0);can.scale(k,k);can.translate(w*.5,h*.5)
    return sf,can
def mask(sf):
    return pixels(sf)[:,:,3].copy()

def arc(can,letters,size,radius,top=True,weight=485,spacing=.067):
    item=word(letters,weight,spacing=spacing)
    k=size/item.units
    paint=fill('#ffffff')
    sign=1 if top else -1
    for gl,gx,gy,cl,_ in item.chars:
        if gl.isEmpty():continue
        middle=gl.computeTightBounds().centerX()
        x=(gx+middle-item.mid[0])*k
        angle=180.*x/(pi*radius)*sign
        can.save()
        can.rotate(angle+(0. if top else 180.))
        can.translate(0.,-radius+item.mid[1]*k*(1. if top else -1.))
        can.scale(k*sign,-k*sign)
        can.translate(-middle,gy)
        can.drawPath(gl,paint)
        can.restore()
def face():
    sf,can=carve(37.,27.,50)
    # Restrained die ink on the body.
    identity.icon(can,0.,0.,6.78,'#ffffff')
    return mask(sf)
def ring():
    sf,can=carve(52.,52.,39)
    arc(can,'Kiprill',2.93,21.61,True,510,.025)
    arc(can,'1 : 2.8    28 mm',2.25,21.59,False,488,.063)
    for sign in (-1,1):
        for j in range(-2,3):
            can.save()
            can.rotate(sign*90.+j*3.4)
            r=21.52
            line(can,0.,-r-.76,0.,-r+.76,.18,'#ffffff',.72 if j else .98)
            can.restore()
    return mask(sf)
def keymark():
    sf,can=carve(19.,12.,69)
    text(can,'Print',0.,0.,4.51,'#ffffff',520,spacing=-.015)
    return mask(sf)
def output():
    sf,can=carve(25.,6.,68)
    identity.icon(can,0.,0.,2.313,'#ffffff')
    return mask(sf)
def dial():
    sf,can=carve(22.,22.,60)
    for j in range(12):
        if j==0:continue
        can.save();can.rotate(j*30.)
        line(can,0.,-8.68,0.,-7.17,.303,'#ffffff',.92)
        can.restore()
    return mask(sf)
