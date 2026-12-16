"""The non-WebGL site shows the actual static silhouette, with no network or new art."""
from studio import *
from example_page import flat_symbol
import re,subprocess
def verify():
    lens=Lens(320,.997,0)
    ctx=lens.gl
    verts=source('facet.vert')
    program=ctx.program(vertex_shader=lens.common+'\n'+verts,varyings=['where'])
    x=np.arange(69,dtype='f4')/68.
    vals=np.stack([np.r_[x,x[::-1]],np.r_[x*0.,x*0.+1.]],axis=1).astype('f4')
    p=ctx.buffer(vals)
    v=ctx.vertex_array(program,[(p,'2f','grid')])
    dst=ctx.buffer(reserve=6*len(vals)*3*4)
    lens.output.use()
    fields=pose(.0,282.,rot=(.0,.0,8.),n=6,spin=-.31,focus=.253,shine=-2.,model=8,finish=4)
    bind(program,dict(time=.0,castOnly=0,**fields))
    v.transform(dst,gl.POINTS,vertices=len(vals),instances=6)
    coords=np.frombuffer(dst.read(),dtype='f4').reshape(-1,3)
    path=flat_symbol()
    xy=np.array([(float(x),float(y))for x,y in re.findall(r'[ML]([-\d.]+)\s+([-\d.]+)',path)],'f4')
    delta=xy-coords[:,:2]*282.
    error=np.sqrt(np.sum(delta*delta,axis=1))
    assert ctx.error=='GL_NO_ERROR'
    assert len(xy)==828 and np.allclose(coords[:,2],0.)
    assert error.max()<.15
    ctx.release()
    result=dict(points=len(xy),maximum=float(error.max()),mean=float(error.mean()))
    print('pre-lift paths', result)
    exercise=r"""
const fs=require('node:fs');
const vm=require('node:vm');
const assert=require('node:assert/strict');
for(const name of ['original','hover','index']) {
    const html=fs.readFileSync('example/'+name+'.html','utf8');
    assert.equal((html.match(/<path fill="#245cff"/g)||[]).length,1);
    const script=html.split('<script>').pop().split('</script>')[0];
    const sample=script.slice(script.indexOf('const SHADERS'));
    const button={setAttribute(){}};
    const canvas={getContext(kind){assert.equal(kind,'webgl2');return null;}};
    let label='';
    const view={matchMedia:q=>({matches:q.includes('none')}),
        document:{
            querySelector:q=>q==='#symbol'?button:canvas,
            documentElement:{classList:{add:k=>{label=k;}}}
        }
    };
    vm.runInNewContext(sample,view,{timeout:3500});
    assert.equal(label,'still');
    assert.equal(button.disabled,true);
    console.log(name, 'static paths when WebGL 2 is unavailable');
}"""
    subprocess.run(['node','-'],cwd=H,input=exercise,text=True,check=True)
    save(SEE/'zero-paths.json',result)
if __name__=='__main__':verify()
