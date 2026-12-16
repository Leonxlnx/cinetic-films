from example_page import *
import moderngl as gl
def shadercheck():
    src=web_shaders()
    ctx=gl.create_standalone_context(require=430)
    print('ES compatibility', 'GL_ARB_ES3_compatibility'in ctx.extensions,flush=True)
    for k,j in [('vertex','cast'),('vertex','shade'),('screen','field')]:
        p=ctx.program(vertex_shader=src[k],fragment_shader=src[j])
        p.release()
        print('compiled',k,j)
    ctx.release()
def node_run(*args,body=None):
    cmd=['node','--v8-pool-size=1','--single-threaded',*args]
    print('node',args[0])
    subprocess.run(cmd,check=True,input=body,cwd=H)
def verify():
    events=[]
    tests=[]
    node_run('--check',str(H/'mount.js'))
    for i,stem in enumerate(('original','hover','index')):
        p=EX/(stem+'.html')
        scripts=p.read_text('utf8').split('<script>')[-1].split('</script>')[0]
        node_run('--check','-',body=scripts.encode('utf8'))
        js=(EX/stem/'src/motion.js').read_text('utf8')
        checks="""
const a=require('node:assert/strict');
function check(hover) {
  let state=false, x=0, attrs={};
  const calls=[];
  const matchMedia = query => ({matches:hover?query.includes(': hover'):query.includes(': none')});
  const button = {
    setAttribute(k,v) {attrs[k]=v;},
    matches(condition) {return condition===':focus-visible';}
  };
  const document={querySelector(selector) { a.equal(selector,"#symbol"); return button;}};
  function mountSymbol() {
    return {open() {state=true; calls.push('enter');}, close() {state=false; calls.push('leave');},
            follow(e) {x=e.clientX;}, toggle() {state=!state; calls.push(state?'tap-on':'tap-off'); return state;}};
  }
  $JS
  a.equal(state,false);
  button.onpointerenter?.();
  a.equal(state,hover && $INDEX>0);
  button.onpointermove?.({clientX:.819});
  a.equal(x,(hover && $INDEX>0)?.819:0);
  button.onpointerleave?.();
  a.equal(state,false);
  button.onclick?.();
  a.equal(state,!hover && $INDEX===2);
  if (!hover && $INDEX===2) a.equal(attrs['aria-pressed'],'true');
  button.onclick?.();
  a.equal(state,false);
  if (!hover && $INDEX===2) a.equal(attrs['aria-pressed'],'false');
  console.log(hover?'pointer':'touch',JSON.stringify(calls));
}
check(true); check(false);
""".replace('$JS',js).replace('$INDEX',str(i))
        node_run('-',body=checks.encode('utf8'))
        tests.append(dict(file=p.name,sha256=sign(p),parse=True,behaviour='node-mock'))
    save(SEE/'web-test.json',tests)
if __name__=='__main__':
    assert (RAW/'inter-ofl.txt').is_file(), 'Include the Inter OFL when generating this private example.'
    files()
    verify()
    shadercheck()
