"""Headless offline smoke test. All browser temporaries stay in this project."""
from pathlib import Path
import sys, os, time, json, hashlib
Z=Path(__file__).resolve().parent
sys.path.insert(0,str(Z.parent))
import guard
guard.gentle()
sys.path.insert(0,str(Z.parents[1]/'work'/'webtest'))
from playwright.sync_api import sync_playwright
from pack import bundle,fallback,LEVELS
TEMP=Z/'render'/'browser-test'
TEMP.mkdir(parents=True,exist_ok=True)
for k in ('TEMP','TMP','TMPDIR'):os.environ[k]=str(TEMP)
guard.budget(Z,10)
target=Z/'Anthesis.html'
if '--poster' in sys.argv:fallback(single=True)
if '--complete' in sys.argv:fallback()
bundle(target)
label=sys.argv[1] if len(sys.argv)>1 else 'web'
errors=[]
requests=[]
results=[]
start=time.monotonic()
def note(*data):
    print(f'{time.monotonic()-start:6.2f}s',*data,flush=True)
def request(evt):
    if not evt.url.startswith(('data:','file:','blob:','about:')):requests.append(evt.url)
def problem(exc):
    errors.append(str(exc));note('script error',exc)
observations=r"""
window.addEventListener('DOMContentLoaded',()=>console.info('markup ready'));
window.addEventListener('load',()=>console.info('load'));
window.proofMeasurements={longestCall:0,programChecks:0,parallel:false,drawn:0};
const stages=window.WebGL2RenderingContext&&window.WebGL2RenderingContext.prototype;
if(stages){
  const get=stages.getExtension;
  stages.getExtension=function(name) {
    const result=get.call(this,name);
    if(name==='KHR_parallel_shader_compile')window.proofMeasurements.parallel=!!result;
    return result;
  };
  for(const name of ['compileShader','getShaderParameter','linkProgram','getProgramParameter','drawArraysInstanced','drawElementsInstanced','drawArrays']){
    const std=stages[name];
    let last=0;
    stages[name]=function(...args){
      const t=performance.now();
      if(last===0)console.info('first',name);
      const result=std.apply(this,args);
      const dt=performance.now()-t;
      window.proofMeasurements.longestCall=Math.max(dt,window.proofMeasurements.longestCall);
      if(name==='getProgramParameter')window.proofMeasurements.programChecks++;
      if(name==='drawArrays')window.proofMeasurements.drawn++;
      if(dt>250||name==='linkProgram')console.info('completed',name,Math.round(dt));
      last++;
      return result;
    };
  }
}
"""

def matches_art(page,state):
    """Match the actual CSS to the film's hand-drawn range and header."""
    from site_art import View
    width,height=state['view']
    v=View(float(width),float(height))
    read=page.evaluate("""() => {
      const area = q=> {const a=document.querySelector(q).getBoundingClientRect();
        return [a.left+a.width*.5,a.top+a.height*.5,a.width,a.height];};
      const current=document.getElementById('phase');
      return {rail:area('.scale'),grip:area('#handle'),bud:area('#bud'),bloom:area('#open'),
          reading:area('#status'),line:area('h1'),value:Number(current.value),
          accessible:current.getAttribute('aria-valuetext')};
    }""")
    # At rest every center is anchored to the same CSS pixel as the
    # drawings in the film. The text linebox differs between rasterizers.
    checks=dict(
        side=state['label'][0]-v.side,
        heading=read['line'][1]-v.head,
        length=read['rail'][2]-v.rail,
        center=read['rail'][0]-width*.5,
        height=read['rail'][1]-v.base,
        diameter=read['grip'][2]-v.knob,
        grip=read['grip'][0]-v.dot(read['value']/100.),
        bud=read['bud'][0]-width*.5+v.icon_distance,
        bloom=read['bloom'][0]-width*.5-v.icon_distance,
        readout=read['reading'][0]-read['grip'][0],
    )
    maximum=max(abs(n) for n in checks.values())
    if maximum>.51:raise ValueError((state,checks))
    expected={0:'Closed',100:'Fully open'}.get(read['value'],f"{read['value']}% open")
    assert read['accessible']==expected
    state['alignment']={name:round(error,4) for name,error in checks.items()}
    state['value']=read['value']
    state['max_error_px']=round(maximum,4)
    note('controls',width,height,read['value'],'max offset',round(maximum,4),'px')

def check_layout(page,mode):
    state=page.evaluate("""() => {
      const area = q=> {const a=document.querySelector(q).getBoundingClientRect();
        return [a.x,a.y,a.right,a.bottom];};
      return {
        label:area('h1'), controls:area('nav'), slider:area('#bloom'),
        view:[innerWidth,innerHeight], renderer:document.querySelector('#specimen').dataset.renderer,
        rotation:document.querySelector('#turn').getAttribute('aria-pressed'),
        fallbackViews:window.botanical.levels.length
      }
    }""")
    width,height=state['view']
    assert state['label'][2]<=state['controls'][0]+.5,state
    for target in ['label','controls','slider']:
        left,top,right,bottom=state[target]
        assert min(left,top)>=-.5 and right<width+.5 and bottom<height+.5,(target,state)
    matches_art(page,state)
    results.append(dict(mode=mode,**state))

def check_restore(page):
    """Exercise only the GL context of this isolated offline document."""
    note('checking preferred motion and canvas recovery')
    renderer=page.locator('#specimen')
    turn=page.locator('#turn')
    phase=page.locator('#phase')
    def state():
        return page.evaluate("""() => ({
            reduce:matchMedia('(prefers-reduced-motion: reduce)').matches,
            spinning:document.querySelector('#turn').getAttribute('aria-pressed'),
            drawn:window.proofMeasurements.drawn,
            hidden:document.hidden
        })""")
    def confirm(reduced,count):
        # Keep all overrides on this page so the browser context cannot
        # skip the command that restores its inherited default.
        try:
            page.wait_for_function("""([reduced,count]) =>
              matchMedia('(prefers-reduced-motion: reduce)').matches===reduced &&
              (reduced||window.proofMeasurements.drawn>count+2) &&
              document.querySelector('#turn').getAttribute('aria-pressed')===String(!reduced)
            """,arg=[reduced,count],timeout=8200)
        finally:note('media',state())
    starting=state()
    note('before media',starting)
    assert starting['reduce'] and starting['spinning']=='false'
    count=starting['drawn']
    page.emulate_media(reduced_motion='no-preference')
    confirm(False,count)
    page.emulate_media(reduced_motion='reduce')
    confirm(True,count)
    calm=page.evaluate("""async() => {
      const tick=()=>new Promise(resolve=>requestAnimationFrame(resolve));
      await tick(); await tick();
      const last=window.proofMeasurements.drawn;
      await tick(); await tick(); await tick();
      return window.proofMeasurements.drawn===last;
    }""")
    if not calm:raise ValueError('Reduced motion did not settle on an idle frame')
    ext=page.evaluate("""() => {
      const pond=document.getElementById('pond');
      const gl=pond.getContext('webgl2');
      const endpoint=gl&&gl.getExtension('WEBGL_lose_context');
      if(!endpoint)return false;
      window.restoreLocalCanvas=()=>endpoint.restoreContext();
      endpoint.loseContext();
      return true;
    }""")
    recovery=dict(preference=True,stopped=calm,extension=ext,restored=None)
    note('isolated canvas extension',ext)
    if not ext:return recovery
    page.wait_for_function("() => document.querySelector('#specimen').dataset.renderer==='stills'")
    assert turn.is_hidden()
    phase.press('End')
    page.wait_for_function("""() => document.querySelector('#proof').dataset.frame==='100' &&
      document.querySelector('#proof').complete""")
    note('flat proof after loss',phase.input_value())
    page.evaluate('() => window.restoreLocalCanvas()')
    page.wait_for_function("() => document.querySelector('#specimen').dataset.renderer==='webgl2'",
                           timeout=140000,polling=200)
    assert renderer.get_attribute('data-renderer')=='webgl2'
    assert turn.is_enabled() and turn.get_attribute('aria-pressed')=='false'
    assert phase.input_value()=='100'
    recovery.update(restored=True,retained_value=100)
    check_layout(page,'restored canvas')
    note('restored canvas with selected opening')
    return recovery

def test_fallback(ctx):
    """Simulate an unavailable context before any of the page code loads."""
    page=ctx.new_page()
    page.emulate_media(reduced_motion='reduce')
    page.on('pageerror',problem);page.on('request',request)
    page.set_default_timeout(62000)
    page.add_init_script("""
    const obtain=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(kind,...args) {
      if(kind==='webgl2')return null;
      return obtain.call(this,kind,...args);
    };
    """)
    page.set_viewport_size(dict(width=390,height=844))
    page.goto(target.as_uri(),wait_until='commit')
    page.wait_for_function("""() => document.querySelector('#specimen')?.dataset.renderer==='stills'
      && document.querySelector('#proof')?.complete && document.querySelector('#proof').naturalWidth>0""")
    assert page.locator('#turn').is_hidden()
    assert page.locator('#pond').is_hidden()
    check_layout(page,'phone without WebGL')
    proof=page.locator('#proof')
    assert proof.get_attribute('data-frame')=='21'
    page.screenshot(path=str(Z/'review'/f'{label}-proof-phone.jpg'),quality=96)
    count=page.evaluate('() => window.botanical.levels.length')
    notice=page.locator('#field-notes .plate')
    if '--complete' in sys.argv:assert count==len(LEVELS)
    if count==len(LEVELS):
        for key,expected in [('End',100),('Home',0),('End',100)]:
            page.locator('#phase').press(key)
            page.wait_for_function("""value => document.querySelector('#proof').dataset.frame===String(value)
                && document.querySelector('#proof').complete""",arg=expected)
            assert int(page.locator('#phase').input_value())==expected
    for w,h in [(320,640),(728,338),(1360,765)]:
        page.set_viewport_size(dict(width=w,height=h))
        page.evaluate('() => new Promise(resolve=>requestAnimationFrame(resolve))')
        check_layout(page,'image view')
        box=proof.bounding_box()
        assert box['x']<=.5 and box['y']<=.5
        assert box['x']+box['width']>=w-.5 and box['y']+box['height']>=h-.5
    if count==len(LEVELS):
        proof_state=page.evaluate("""() => {
          const handle=document.getElementById('handle');
          const s=getComputedStyle(handle);
          const ringWidth=parseFloat(s.outlineWidth), gap=parseFloat(s.outlineOffset);
          const top=handle.getBoundingClientRect().top-ringWidth-gap;
          const status=document.getElementById('status').getBoundingClientRect();
          return {focus:document.activeElement.id,ringWidth,clearance:top-status.bottom};
        }""")
        note('focused slider',proof_state)
        assert proof_state['focus']=='phase' and proof_state['ringWidth']>=2 and proof_state['clearance']>=1.
        results[-1]['focus_check']=proof_state
    page.screenshot(path=str(Z/'review'/f'{label}-proof-wide.jpg'),quality=96)
    page.locator('#notes').click()
    assert notice.is_visible() and str(count) in notice.inner_text()
    page.locator('#field-notes button').click()
    assert page.locator('#field-notes').is_hidden()
    page.close()
    note('offline fallback',count,'verified view(s)')

with sync_playwright() as pw:
    chrome=Path('C:/Program Files/Google/Chrome/Application/chrome.exe')
    with pw.chromium.launch(headless=True,executable_path=str(chrome),args=['--disable-background-networking','--disable-sync','--no-first-run','--disable-default-apps','--mute-audio','--no-pings']) as b:
        ctx=b.new_context(offline=True,viewport=dict(width=1344,height=756),device_scale_factor=1)
        note('context ready')
        page=ctx.new_page()
        page.emulate_media(reduced_motion='reduce')
        page.add_init_script(observations)
        page.set_default_timeout(100000)
        page.set_default_navigation_timeout(125000)
        page.on('pageerror',problem)
        page.on('request',request)
        page.on('console',lambda msg:note(msg.type,msg.text[:1220]))
        page.goto(target.as_uri(),wait_until='commit')
        note('committed')
        page.wait_for_function('() => document.getElementById("specimen")?.dataset.renderer',timeout=142000,polling=200)
        actual=page.locator('#specimen').get_attribute('data-renderer')
        shader_checks=page.evaluate("() => window.proofMeasurements")
        note('Actual renderer',actual,shader_checks)
        assert actual=='webgl2',errors
        check_layout(page,'wide')
        for id,button in [('start',None),('opened','open'),('bud','bud')]:
            if button:page.locator('#'+button).click()
            page.evaluate('() => document.fonts.ready')
            page.evaluate('() => new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
            page.screenshot(path=str(Z/'review'/f'{label}-{id}.jpg'),quality=94)
            note('desktop',id,page.locator('#phase').input_value())
        slider=page.locator('#phase')
        box=slider.bounding_box();x,y=box['x']+8,box['y']+box['height']/2
        page.mouse.move(x,y);page.mouse.down()
        page.mouse.move(x+.7*box['width'],y,steps=4);page.mouse.up()
        print('drag',slider.input_value(),flush=True)
        assert 60<=int(slider.input_value())<=82
        amount=int(slider.input_value())
        page.keyboard.press('ArrowLeft')
        assert int(slider.input_value())==amount-1
        note('keyboard',slider.input_value())
        page.locator('#pond').focus()
        page.keyboard.press('ArrowUp')
        assert page.locator('#turn').get_attribute('aria-pressed')=='false'
        page.mouse.move(657,318)
        page.mouse.down()
        page.mouse.move(506,402,steps=2)
        page.mouse.up()
        page.mouse.wheel(0,-95)
        page.wait_for_function('(a)=>Number(document.querySelector("#phase").value)<a',arg=amount-1)
        note('orbit and wheel',slider.input_value())
        page.locator('#notes').click()
        assert page.locator('dialog').is_visible()
        page.keyboard.press('Escape')
        assert not page.locator('dialog').is_visible()
        page.set_viewport_size(dict(width=390,height=844))
        page.evaluate('() => new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))')
        page.screenshot(path=str(Z/'review'/f'{label}-mobile.jpg'),quality=97)
        check_layout(page,'narrow')
        note('narrow screen',slider.input_value())
        page.locator('#notes').click()
        page.screenshot(path=str(Z/'review'/f'{label}-notes.jpg'),quality=94)
        assert page.locator('#field-notes .plate').is_hidden()
        if results[0]['fallbackViews']>0:
            assert page.locator('.origin img').evaluate('e=>e.naturalWidth===388 && e.naturalHeight===388')
            assert page.locator('#subject').evaluate('e=>e.clientHeight < 48')
        page.keyboard.press('Escape')
        page.locator('#turn').press('Space')
        assert page.locator('#turn').get_attribute('aria-pressed')=='true'
        page.locator('#turn').press('Space')
        assert page.locator('#turn').get_attribute('aria-pressed')=='false'
        assert page.locator('#specimen').get_attribute('data-renderer')=='webgl2'
        if '--complete' in sys.argv or '--recover' in sys.argv:
            assert results[0]['fallbackViews']==len(LEVELS)
            shader_checks['recovery']=check_restore(page)
        page.close()
        if results[0]['fallbackViews']>0:test_fallback(ctx)
        ctx.close()
        note('closed')
        if errors:print('Errors',errors,flush=True)
        assert not errors and actual=='webgl2' and not requests,(errors,requests)
payload=dict(sha256=hashlib.sha256(target.read_bytes()).hexdigest(),bytes=target.stat().st_size,layouts=results,shader_checks=shader_checks,blocked_requests=requests,errors=errors)
if '--complete' in sys.argv or '--match' in sys.argv:
    from web_pair import compare
    payload['optical_tests']=compare(label)
(Z/'review'/f'{label}-browser.json').write_text(json.dumps(payload,indent=2))
print(guard.report(Z),flush=True)
