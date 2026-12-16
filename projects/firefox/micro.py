from camera import *
import timeit,time,cv2,io
cv2.setNumThreads(1)
def ms(name,fn,n=3):
    start=time.perf_counter();cpu=time.process_time()
    for _ in range(n):fn()
    print(name,round((time.perf_counter()-start)*1000/n,3),round((time.process_time()-cpu)*1000/n,3),flush=True)
guard.budget(ROOT,10)
w=1280;h=720
s,c=canvas(w,h)
black=ink('#002233')
a=ink('#A9162D',.16)
white=A(Color=argb(WHITE),AntiAlias=False)
raw=A(Color=argb('#80112255'),AntiAlias=False)
img=picture('desk.jpg')
r=R(0,0,w,h)
color=argb('#752D4D')
im=file(DIR/'1530.jpg').makeRasterImage()
arr=im.toarray(colorType=sk.kBGRA_8888_ColorType)
print('cv2',cv2.__version__,cv2.useOptimized(),arr.shape,'Skia',sk.__version__)
for name,fn in [
    ('clear',lambda:c.clear(color)),('opaque',lambda:c.drawRect(r,black)),
    ('transp',lambda:c.drawRect(r,a)),('opaque-no-aa',lambda:c.drawRect(r,white)),
    ('transp-no-aa',lambda:c.drawRect(r,raw)),('grad',lambda:rect(c,0,0,w,h,grad((0,0),(w,h),[UI,WHITE]))),
    ('copy',lambda:c.drawImage(im,0,0)),('scale',lambda:c.drawImageRect(im,r,LINEAR)),
    ('desk',lambda:photo(c,'desk.jpg',0,0,w,h)),('cv2',lambda:cv2.resize(arr,(w,h))),
    ('cv2area',lambda:cv2.resize(arr,(w,h),interpolation=cv2.INTER_AREA)),('copyN',lambda:arr.copy()),
    ('pycolors',lambda:np.clip(arr[:,:,:3]+0,0,255)),('readjpeg',lambda:cv2.imread(str(DIR/'1530.jpg'))),
    ('write',lambda:memoryview(s.makeImageSnapshot())),
    ('gradient',lambda:browser_back(c)),
    ('shadow',lambda:shadow(c,0,0,w,h,14,.5)),
    ('cursor',lambda:pointer(c,w/2,h/2,'arrow',1)),
]:ms(name,fn)

