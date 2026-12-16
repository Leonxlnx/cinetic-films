"""Photo-calibrated mountain relief and cloud map, used by every alpine shot."""
from terrain import *
import moderngl as gl
from scipy.ndimage import distance_transform_edt
def relief(model,camera,sz):
    h,w=model.shape[:2]
    xy=project(model,camera)
    pts=np.dstack((xy[:,:,0]/W,xy[:,:,1]/H,xy[:,:,2]*.001)).astype('f4')
    ctx=gl.create_standalone_context(require=430)
    vs='''#version 430
in vec3 loc;out float elevation;
void main(){
    gl_Position=vec4((2.*loc.xy-1.)*loc.z,loc.z*(loc.z*.12-1.),loc.z);
    elevation=loc.z;
}'''
    fs='''#version 430
in float elevation;out float d;
void main(){d=elevation;}'''
    ids=np.arange(w*h).reshape(h,w)[:-1,:-1].ravel()
    faces=(ids[:,None]+np.array([0,1,w+1,w+1,w,0])).astype('u4')
    shader=ctx.program(vertex_shader=vs,fragment_shader=fs)
    vao=ctx.vertex_array(shader,[(ctx.buffer(pts),'3f','loc')],ctx.buffer(faces))
    fbo=ctx.framebuffer([ctx.texture(sz,1,dtype='f4')],ctx.depth_renderbuffer(sz))
    fbo.use();fbo.clear();ctx.enable_only(gl.DEPTH_TEST)
    vao.render(gl.TRIANGLES)
    depth=np.frombuffer(fbo.read(components=1,dtype='f4'),'f4').reshape(sz[::-1]).copy()
    ctx.release()
    return depth
def fitted_depth(pic,edge,camera):
    depth=relief(dem(),camera,(W,H))
    hole=depth<.01
    first=np.argmax(~hole,0)
    # Adjust the coarser projected shoulder to match the high-frequency
    # photograph silhouette, retaining the sampled face behind it.
    delta=gaussian_filter1d(first-edge,5.)
    delta=np.clip(delta,-70.,65.)
    y,x=np.mgrid[0:H,0:W].astype('f4')
    nearest=distance_transform_edt(hole,return_distances=False,return_indices=True)
    full=depth[tuple(nearest)]
    loaded=cv.remap(full,x,y+np.float32(delta[None]*np.exp(-.5*((y-edge[None])/180.)**2)),cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    # The near side spurs are outside the survey crop. Lay them out close
    # to the camera. Use the actual tonal edges to articulate snow and rock.
    smooth=lambda a:np.clip(a,0.,1.)**2*(3.-2.*np.clip(a,0.,1.))
    west=smooth((380.-x)/174.)*smooth((y-450.)/160.)
    shelf=smooth((y-(393.+.56*x))/86.)*smooth((940.-x)/220.)
    east=smooth((y+1.00*x-1512.)/175.)*smooth((x-816.)/240.)
    near=smooth((y-690.)/160.)
    u=np.maximum.reduce([west,shelf,east,near*.45])
    z=gaussian_filter(loaded,8.0)
    z=z*(1.-u)+u*(6.18-1.6*east-.45*near)
    lum=cv.cvtColor(cv.resize(pic,(W,H),interpolation=cv.INTER_AREA),cv.COLOR_BGR2GRAY).astype('f4')/255.
    z-=.028*(lum-gaussian_filter(lum,7.))
    # Suppress slope spikes in the first few cells behind the silhouette.
    z=np.clip(gaussian_filter(z,3.8),4.4,9.25).astype('f4')
    disp=cv.applyColorMap(np.uint8(np.clip((z-4.4)/4.85,0,1)*255),cv.COLORMAP_TURBO)
    disp[y<edge]=[18,12,10]
    cv.imwrite(str(SCRATCH/'relief.jpg'),disp)
    np.save(CACHE/'relief.npy',z)
    print('Depth',np.round(np.percentile(z,[5,50,95]),3),flush=True)
def alpha(pic,curve):
    h,w=pic.shape[:2]
    # The blue sky is smooth on this exposure. Local color distance recovers
    # the small openings between cable, snow and sky in the lower left.
    back=cv.resize(pic[:,int(.062*w):int(.113*w)],(1,h),interpolation=cv.INTER_AREA)
    back=gaussian_filter1d(back.astype('f4'),7.,axis=0)
    back[int(h*.76):]=back[int(h*.76)]
    out=np.empty((h,w),'f4')
    for j in range(0,h,64):
        q=pic[j:j+64].astype('f4')
        b,g,r=np.moveaxis(q,-1,0)
        err=np.sqrt(np.sum((q-back[j:j+64])**2,axis=-1))
        m=np.maximum((err-10.)/36.,(r-.34*b)/30.)
        y=np.arange(j,j+len(q))[:,None]
        shape=np.clip((y-curve[None]+12.)/7.,0.,1.)
        force=np.clip((y-curve[None]-44.)/32.,0.,1.)
        out[j:j+len(q)]=np.maximum(np.clip(m,0.,1.)*shape,force)
    matte=cv.GaussianBlur(out,(3,3),.52)
    return np.uint8(np.clip(matte*255.+.5,0,255))
def bake_day():
    camera=json.loads((CACHE/'camera.json').read_text('utf8'))
    pic=cv.imread(str(ASSET/'sun.jpg'))
    w=4096;h=round(w*pic.shape[0]/pic.shape[1])
    pic=cv.resize(pic,(w,h),interpolation=cv.INTER_AREA)
    gate=matte(pic)
    edge=np.interp((np.arange(W)+.5)*w/W-.5,np.arange(w),gate)*H/h
    budget(ROOT)
    fitted_depth(pic,edge,camera)
    a=alpha(pic,gate)
    tex=cv.cvtColor(pic,cv.COLOR_BGR2RGBA);tex[:,:,3]=a
    np.save(CACHE/'sun.npy',tex)
    for k in range(0,h,128):
        b=a[k:k+128,:,None].astype('f4')/255.
        pic[k:k+128]=np.uint8(b*pic[k:k+128]+(1.-b)*[239.,211.,250.])
    cv.imwrite(str(SCRATCH/'isolation.jpg'),cv.resize(pic,(W,H),interpolation=cv.INTER_AREA))
def bake_sky():
    sky=cv.imread(str(ASSET/'air.hdr'),cv.IMREAD_UNCHANGED)
    h,w=sky.shape[:2]
    sun=np.unravel_index(sky[:,:,1].argmax(),(h,w))
    cropped=cv.cvtColor(sky[:h//2],cv.COLOR_BGR2RGB).astype('f2')
    np.save(CACHE/'dome.npy',cropped)
    print('Sun',sun,(sun[1]/w,sun[0]/h*2.),flush=True)
if __name__=='__main__':
    bake_day()
    budget(ROOT)
    bake_sky()
