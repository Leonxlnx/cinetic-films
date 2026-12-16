from base import *
from studio import source,VERT
import difflib,base64,re,subprocess
EX=H/'example'
EX.mkdir(exist_ok=True)
JS="""const mark = document.querySelector("#symbol");
const logo = mountSymbol(mark);
"""
HOVER_CODE=JS+"""
if (matchMedia("(hover: hover)").matches) {
  mark.onpointerenter = logo.open;
  mark.onpointerleave = logo.close;
  mark.onpointermove = logo.follow;
  mark.onfocus = () => {
    if (mark.matches(":focus-visible")) logo.open();
  };
  mark.onblur = logo.close;
}
"""
TAP_CODE=HOVER_CODE+"""
if (matchMedia("(hover: none)").matches) {
  mark.setAttribute("aria-pressed", "false");
  mark.onclick = () => {
    const open = logo.toggle();
    mark.setAttribute("aria-pressed", String(open));
  };
}
"""
BASE=source('page.css')
HOVER_CSS=BASE+"""
#symbol:focus-visible {
  outline: 2px solid #3377d0;
  outline-offset: 6px;
  border-radius: 12px;
}
"""
TAP_CSS=HOVER_CSS+"""
#symbol[aria-pressed] {
  touch-action: manipulation;
  -webkit-tap-highlight-color: transparent;
}
"""
def web_shaders():
    common='#version 300 es\nprecision highp float;\nprecision highp int;\nuniform vec2 viewport;\n'+source('common.glsl')
    common=common.replace('return (frag+vec2(.0))/size*vec2(1920.,1080.)-jitter;','return vec2(frag.x,size.y-frag.y)/size*viewport-jitter;')
    common=common.replace('uniform sampler2D castMap;','uniform highp sampler2D castMap;')
    vertex=source('facet.vert').replace('vec2(960.,540.)','(.5*viewport)').replace('-.324*where.z,w);','-.324*where.z,w);\n    gl_Position.y=-gl_Position.y;')
    shade=source('facet.glsl').replace('vec4(max(vec3(.0),color),1.)','vec4(pow(max(vec3(.0),color),vec3(1./2.2)),1.)')
    field=source('field.glsl').replace('xy/vec2(1920.,1080.)','xy/viewport').replace('crop.z<1919.99','crop.z<viewport.x-.1').replace('vec4(adaptiveSky(base,dusk,opts.w),1.)','vec4(pow(max(vec3(.0),adaptiveSky(base,dusk,opts.w)),vec3(1./2.2)),1.)')
    assert 'vec2(frag.x,size.y-frag.y)/size*viewport' in common
    assert '1920.' not in field and '1919.' not in field
    assert '.5*viewport' in vertex and 'gl_Position.y=-gl_Position.y' in vertex
    assert 'pow(max(vec3(.0),adaptiveSky(' in field and 'pow(max(vec3(.0),color)' in shade
    pairs=dict(vertex=vertex,shade=shade,cast=source('cast.glsl'),screen=VERT,field=field)
    return {k:common+'\n'+v for k,v in pairs.items()}
def letter_face(style,name):
    f=H.parent/'assets'/(name+'.ttf')
    url='data:font/ttf;base64,'+base64.b64encode(f.read_bytes()).decode('ascii')
    return '@font-face{font-family:'+style+';src:url('+url+') format("truetype")}\n'
def flat_symbol():
    """The same six paths at zero lift, for WebGL-unavailable devices."""
    from math import sin,cos,pi,radians
    n=68
    path=[]
    scale=.89*.79*282.
    for j in range(6):
        a=j*pi/3.-.174+radians(8.)
        for v in (-1.,1.):
            for h in range(n+1):
                u=.5-.5*cos(h*pi/n)
                if v>0:u=1.-u
                s=max(.0,sin(u*pi))
                w=s**.57
                x=.095+.888*u+v*.061*w
                y=-.09*s-.181*u+.228*(.663+.624*u)*w**.961*v
                op='M'if h==0 and v<0 else 'L'
                path.append(f'{op}{scale*(x*cos(a)-y*sin(a)):.2f} {scale*(x*sin(a)+y*cos(a)):.2f}')
        path.append('Z')
    return '<svg aria-hidden="true" focusable="false" viewBox="-236 -218 472 436"><path fill="#245cff" d="'+''.join(path)+'"/></svg>'

def html(title,css,js):
    preface='<!doctype html>\n<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n<title>Aster · '+title+'</title>\n'
    rules=letter_face('AsterText','Text')+letter_face('AsterBold','Semibold')+css
    markup="""
<body><nav aria-label="Identity">
<strong>Aster</strong><a href="#symbol" aria-current="page">Symbol</a><a href="#type">Type</a><a href="#color">Color</a><button type="button" aria-label="Open menu" aria-expanded="false"></button>
</nav>
<main><canvas aria-hidden="true"></canvas>
<button id="symbol" type="button" aria-label="Aster symbol">[FLAT]</button>
<div class="panel" id="type">Aster</div>
<div class="panel" id="color">#245CFF</div>
</main>
<script>
function activeTab() {
  const location=window.location.hash || '#symbol';
  for(const a of document.querySelectorAll('nav a')) {
    if(a.getAttribute('href')===location) a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }
}
window.addEventListener('hashchange',activeTab);
const nav=document.querySelector('nav');
nav.querySelector('button').addEventListener('click',()=>{
  const state=nav.classList.toggle('expanded');
  nav.querySelector('button').setAttribute('aria-expanded',String(state));
});
nav.querySelectorAll('a').forEach(item=>item.onclick=()=>{
  nav.classList.remove('expanded');
  nav.querySelector('button').setAttribute('aria-expanded','false');
});
activeTab();
"""
    markup=markup.replace('[FLAT]',flat_symbol())
    sourced='const SHADERS = '+json.dumps(web_shaders(),separators=(',',':'))+';\n'+source('mount.js')+'\n'+js
    license=(RAW/'inter-ofl.txt').read_text('utf8')
    return preface+'<!--\n'+license+'\n-->\n<style>'+rules+'</style>\n'+markup+sourced+'</script>\n</body></html>'
def changes(a,b):
    adds=rem=0
    for ln in difflib.ndiff(a.splitlines(),b.splitlines()):
        if ln.startswith('+ '):adds+=1
        if ln.startswith('- '):rem+=1
    return adds,rem
def files():
    data=[]
    for stem,title,js,css in (
        ('original','Symbol',JS,BASE),
        ('hover','Hover',HOVER_CODE,HOVER_CSS),
        ('index','Touch',TAP_CODE,TAP_CSS)):
        (EX/(stem+'.html')).write_text(html(title,css,js),'utf8')
        src=EX/stem/'src'
        src.mkdir(exist_ok=True,parents=True)
        for file,body in (('motion.js',js),('aster.css',css)):(src/file).write_text(body,'utf8')
        data.append((js,css))
    stats=[]
    for n in range(2):
        before,after=data[n],data[n+1]
        records=[]
        values=[]
        for i,k in enumerate(('src/motion.js','src/aster.css')):
            p=before[i];q=after[i]
            plus,minus=changes(p,q)
            diff=list(difflib.unified_diff(p.splitlines(),q.splitlines(),fromfile=k,tofile=k,lineterm=''))
            records.append(dict(path=k,plus=plus,minus=minus,diff=diff))
            values+=[plus,minus]
        print('pass',n+1,'real diff',values)
        stats.append(dict(files=records,values=values))
    save(EX/'changes.json',stats)
if __name__=='__main__':files()
