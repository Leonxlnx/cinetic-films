from art import *
from debug import chrome,scrub
def finale(c,b,st):
 # A user takes control of the dawn terminator in the finished Atlas app.
 daylight=e(b,58.25,61.93,1.76)
 hi=1.-smooth(b,61.94,63.38)
 press=bell(b,58.26,.14)
 approach=e(b,56.31,58.15,1.84)
 depart=e(b,61.51,63.28,1.85)
 if b<63.45:
    chrome(c,b,hi)
    y=968+220*depart
    scrub(c,b,960,y,708,daylight,hi,press)
    px=676+568*daylight
    pointer(c,mix(1572,px,approach)+109*depart,y+mix(208,3,approach)-82*sin(pi*approach)+198*depart,(1.39-.23*press),hi,-8-13*daylight)
 # From full sphere to the surface, then a sunrise from the night side.
 dive=e(b,61.28,65.75,2.14)
 coast=smooth(b,63.5,73.28)
 claim=e(b,69.26,73.76,1.76)
 turn=e(b,77.04,80.22,2.06)
 r=expmix(377*(1.+.037*sin((b-56.59)*.812)),2440,dive)
 r=expmix(r,1760,coast)
 earlyLon=13.4-1.6*(b-43)+95+44*smooth(b,56.6,63.62)
 lon=mix(earlyLon,137-2.67*(b-64),dive)
 lat=mix(34-6*sin((b-35)*.41),14.7-.64*(b-65),dive)
 roll=-9-14*daylight+47*dive-33*coast+18*turn
 x=mix(960,1310-50*(b-65),dive)
 y=mix(487,r+148+37*coast+409*claim,dive)
 x=mix(x,960,turn);y=mix(y-r,494-111,turn) if b>76. else y
 theta=mix(49+78*daylight,149+9*sin((b-63)*.42),dive)
 theta=mix(theta,128,claim)
 angle=mix(34,116-2.8*(b-64),dive)
 source=(.9*bell(b,65.37,1.36)+.74*smooth(b,70.78,73.12))*(1-turn)
 r=expmix(r,111,turn)
 if b>76.:y+=r
 z=expmix(3.8,1.44,dive)
 z=expmix(z,1.89,coast)
 z=expmix(z,4.1,turn)
 close=e(b,77.48,80.24,2.29)
 aperture=expmix(3450,111,close)
 xr=mix(960,x,close);yr=mix(540,y,close)
 if b<=80.52:
    st.update(globe=(x,y,r,z),axis=(lon,lat,roll),sun=(angle,theta,1.-.53*turn,source),build=(1.,0.,0.,1.),crop=(xr,yr,aperture,aperture),corner=aperture)
 if b>71.54 and b<79.43:
    rise(c,'Give your ideas time',960,317.-6*(b-73),141+1.7*(b-73),b,71.94,.97,W,'Medium',-.041,.305,77.63)
 if b>79.79:
    # The disc gives way to the app's original photographic mark.
    zoom=out(b,80.02,82.31)
    pos=e(b,80.28,81.89,2.14)
    floatin=1.+.053*exp(-.39*(b-79.8))-.0029*(b-81.0)
    mx=mix(960,654,pos)
    size=expmix(227,296,zoom)
    xf(c,960,514,floatin);c.translate(-960,-514)
    c.save()
    c.clipRect(rect(mx+118,264,700*pos,424))
    rise(c,'Codex',mix(1375,1087,pos),481,202,b,80.71,1.07,INK,'Semibold',-.049)
    c.restore()
    c.save();c.clipPath(sk.Path().addCircle(mx,494,156*smooth(b,79.8,80.5)),doAntiAlias=True)
    mark(c,mx,494,size);c.restore()
    if b<80.84:
        c.save();c.clipPath(sk.Path().addCircle(mx,494,139),sk.ClipOp.kDifference,True)
        rr(c,0,0,1920,1080,0,W,smooth(b,79.94,80.51));c.restore()
    rise(c,'Persistent mode with GPT-6.3 Astra',960,704,58,b,81.29,1.09,0x44464b,'Regular',-.021,.113)
    c.restore()
