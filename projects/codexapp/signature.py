"""The active insertion point becomes the underscore of the signed application."""
from again import *
BRAND=2598.
COLOR=0x141627
def polar(scene,mode,f):
    q=scene.ui
    settle=coast(f,2499.,BRAND)
    recovery=coast(f,2470.,BRAND)
    if mode==1:
        scene.clear((.974,.983,.998))
    elif mode==0:
        scene.clear((.954,.976,1.))
        q.sky(.27-.18*recovery,.363-.311*settle,.77-.37*settle)
    else:
        scene.clear((.94,.968,1.))
        q.sky(.47-.35*recovery,.82,.643-.514*settle)
    scene.flush()
def brand_size(f):
    return 371.-26.*coast(f,2486.,2537.)-162.*ease(f,2518.,2574.,1.76)
def final_size(q):
    h,size,gap=110.,183.,39.
    mark=q.press.rect['word']
    b=mark['fit']
    w=h*(b[2]+2.*b[0])
    x=960.-.5*(w+gap)
    return x,540.,size,gap,w,h
def solid(scene,f,mode=0):
    q=scene.ui
    polar(scene,mode,f)
    x,y,end,gap,w,h=final_size(q)
    sx,sy=arc((960.,540.),(x,y),ease(f,2518.,2574.,1.883),-5.,.0)
    size=brand_size(f)
    # A quiet contact cast by the white icon's actual masking contour.
    settle=coast(f,2486.,BRAND)
    width=size*.97
    z=.923-.51*settle
    if mode!=1:q.shadow(sx-width*.5,sy-width*.5,width,width,size*.232,z,.521-.31*settle,0x35448c)
    open=coast(f,2543.,2563.)
    if open>.0001:
        px=max(sx+.5*size+gap,x+.5*end+gap+31.*(1.-snap(f,2540.,2574.)))
        t=coast(f,2544.,2568.)
        lens=1.96*(1.-t)
        q.symbol('word',px,y-h*.5,h,COLOR,open,blur=lens,center=False)
    q.app(sx,sy,size)
    scene.flush()
def source_bar(q):
    cam,limit,lead=ask_look(q,CLOSE_UP)
    cx,cy=point(cam,147.2,766.3)
    z=cam[2]
    return cx,cy,1.72*z,21.*z
def destination_bar(f):
    size=brand_size(f)
    return (960.+(246.5-208)*size/400.,540.+(250.4-208)*size/400.,23.4*size/400.,79.3*size/400.)
def arc0(first,last,f,v):
    # x, y, full dimensions, angle, near-side perspective.
    knots=[
       (CLOSE_UP,*first,.0,.0),
       (2449.,first[0]+38.,506.,19.,219.,-6.,.04),
       (2456.,643.,489.,72.,637.,-23.,.203),
       (2463.,924.,521.,119.,1034.,-48.,.263),
       (2469.,1083.,586.,78.,498.,-71.,.188),
       (2478.,last[0]+12.,last[1]+13.,31.,107.,-87.,.037),
       (DROP,*last,-90.,.0)]
    if v!=0:
        knots=[
          (CLOSE_UP,*first,.0,.0),
          (2449.,first[0]+34.,516.,16.,192.,-2.,.011),
          (2456.,621.,520.,46.,489.,-14.,.079),
          (2464.,932.,538.,97.,889.,-42.,.131),
          (2470.,1025.,567.,69.,493.,-68.,.086),
          (2477.,last[0]+5.,last[1]+4.,27.,117.,-87.,.011),
          (DROP,*last,-90.,.0)]
    free=study_path(knots,f,.756)
    # Once the optical surfaces meet, the two underscores share a single contour.
    return pair(free,(*last,-90.,.0),smooth(f,2472.,2479.5))
def caret(scene,f,mode=0):
    if f<CLOSE_UP:return last_active(scene,f)
    if f>=DROP:return solid(scene,f,mode)
    if 'stroke'not in scene.programs:scene.compile('stroke',source('iris.glsl')+'\n'+source('stroke.glsl'))
    q=scene.ui
    first=source_bar(q)
    last=destination_bar(f)
    x,y,w,h,ang,bias=arc0(first,last,f,mode)
    last_active(scene,f,beam=False)
    scene.keep('back')
    solid(scene,f,mode)
    scene.keep('fore')
    material=coast(f,CLOSE_UP,2455.)*(1.-coast(f,2471.,2483.))
    polish=coast(f,2469.,2484.)
    alpha=1.-coast(f,2477.,DROP)
    journey=smooth(f,2451.,2473.)if mode==0 else smooth(f,2455.,2472.)
    passLight=align(f,2452.,2474.,-2.1,2.1,smooth)
    corner=mix(.638,1.,coast(f,2445.,2464.))
    if mode!=0:corner=.638-.409*coast(f,2442.,2456.)+.771*coast(f,2464.,2480.)
    zoom=max(1.,h/first[3])**(.773 if mode!=0 else 1.)
    blur=coast(f,2445.,2461.)*4.95 if mode==0 else 4.1*coast(f,2450.,2462.)
    unlock=4.63*(1.-coast(f,2467.,2480.))if mode==0 else 3.39*(1.-coast(f,2467.,2478.))
    # The first and last few thousandths resolve over the original native plane.
    weight=smooth(f,CLOSE_UP,CLOSE_UP+.81)*(1.-smooth(f,DROP-4.,DROP))
    if f<CLOSE_UP+.81:
        last_active(scene,f,beam=True)
    if weight<.99999:
        scene.gl.enable(gl.BLEND)
        scene.gl.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
    scene.full('stroke',scene.image,('fore','back'),stroke=(x,y,w,h),spin=(radians(ang),bias,corner,passLight),
               act0=(journey,material,polish,alpha),rack=(zoom,blur,unlock,weight),initial=first)
    scene.gl.disable(gl.BLEND)
def stage_close(scene,f):caret(scene,f,scene.unit)
if __name__=='__main__':
    posebook(stage_close,'sign',[
       [2324,2342,2356,2367,2381,2393,2411,2422,2439],
       [2441,2449,2456,2461,2465,2471,2477,2481,2486],
       [2492,2512,2531,2544,2552,2561,2573,2586,2598]])
