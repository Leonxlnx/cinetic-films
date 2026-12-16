"use strict";
const $=q=>document.querySelector(q);
const canvas=$('canvas'), screenbox=$('#screen'), playbtn=$('#play'), track=$('#track'), msg=$('output'), main=$('main'), clock=$('#clock');
let frame=0, playing=false, loaded=false, rate=1, timer=0, first=0, stop=0, current=0,repeat=true,quiet=false, raf=0, node, ear, clip, masterGain, live=false;
const count=DATA.frames, dur=count/60;
let gl,bright,internal,byte,pipe,geo,compileMask,renderKey=-1;
const show=s=>msg.textContent=s;
const pos=x=>x.toFixed(2).replace('.',',');
function err(e){console.error(e);show('Laden fehlgeschlagen. '+String(e).slice(0,320))}
async function decode(s){
    const src=Uint8Array.from(atob(s),x=>x.charCodeAt(0));
    const stream=new Blob([src]).stream().pipeThrough(new DecompressionStream('deflate'));
    return new Response(stream).arrayBuffer()
}
function glsl(kind,s,name){
    const obj=gl.createShader(kind);
    gl.shaderSource(obj,"#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;\n"+s);
    gl.compileShader(obj);
    if(!gl.getShaderParameter(obj,gl.COMPILE_STATUS))throw new Error(name+' / '+gl.getShaderInfoLog(obj));
    return obj
}
function program(vert,frag,id){
    const p=gl.createProgram();
    const a=glsl(gl.VERTEX_SHADER,vert,id+'.vert'),b=glsl(gl.FRAGMENT_SHADER,frag,id+'.frag');
    gl.attachShader(p,a);gl.attachShader(p,b);gl.linkProgram(p);
    if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(id+' / '+gl.getProgramInfoLog(p));
    gl.deleteShader(a);gl.deleteShader(b);
    const u={};
    for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){
        const s=gl.getActiveUniform(p,i);u[s.name]={loc:gl.getUniformLocation(p,s.name),type:s.type}
    }
    return {p,u}
}
function tex(w,h,n,bits=8,data=null,wrap=false,mip=false){
    const slot=gl.createTexture(),t=gl.TEXTURE_2D;
    gl.bindTexture(t,slot);
    let fmt=[0,gl.RED,gl.RG,gl.RGB,gl.RGBA][n];
    let ic=bits===16?gl.RGBA16F:bits===32?gl.RGBA32F:[0,gl.R8,gl.RG8,gl.RGB8,gl.RGBA8][n];
    let pt=bits===16?gl.HALF_FLOAT:bits===32?gl.FLOAT:gl.UNSIGNED_BYTE;
    gl.texImage2D(t,0,ic,w,h,0,fmt,pt,data);
    const sampling=bits===32?gl.NEAREST:gl.LINEAR;
    gl.texParameteri(t,gl.TEXTURE_MIN_FILTER,mip?gl.LINEAR_MIPMAP_LINEAR:sampling);
    gl.texParameteri(t,gl.TEXTURE_MAG_FILTER,sampling);
    gl.texParameteri(t,gl.TEXTURE_WRAP_S,wrap?gl.REPEAT:gl.CLAMP_TO_EDGE);
    gl.texParameteri(t,gl.TEXTURE_WRAP_T,wrap?gl.REPEAT:gl.CLAMP_TO_EDGE);
    if(mip){gl.texParameteri(t,gl.TEXTURE_MAX_LEVEL,6);gl.generateMipmap(t)}
    return {slot,w,h}
}
class Stage{
    constructor(){
        this.assets={};
        this.fb={};
        this.passes={};
        this.last=0;
        const s=DATA.programs;
        for(let key of ['iris','soft','develop','aurore','portraits','desk','pulse']){
            this.passes[key]=program(key==='portraits'?s.cast:s.tri,s.library+'\n'+s[key],key)
        }
        this.passes.display=program(s.tri,'in vec2 st;out vec4 fragColor;uniform sampler2D src;void main(){fragColor=vec4(texture(src,vec2(st.x,1.-st.y)).rgb,1.);}','display');
    }
    async prepare(){
        for(const [name,d] of Object.entries(DATA.textures)){
            const buffer=await decode(d),[w,h,n]=new Uint32Array(buffer,0,3);
            const floats=name.startsWith('!');
            const a=floats?new Float32Array(buffer,12):new Uint8Array(buffer,12);
            this.assets[name]=tex(w,h,n,floats?32:8,a,name==='salt',(name.startsWith('@')||['desktop','icons'].includes(name)))
            delete DATA.textures[name];
        }
    }
    target(key,div=1,bits=16){
        if(!this.fb[key]){
            let w=Math.max(1,Math.floor(canvas.width/div)),h=Math.max(1,Math.floor(canvas.height/div));
            let out=tex(w,h,4,bright?bits:8);
            out.fb=gl.createFramebuffer();
            gl.bindFramebuffer(gl.FRAMEBUFFER,out.fb);
            gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,out.slot,0);
            if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Grafikspeicher');
            this.fb[key]=out;
        }
        return this.fb[key]
    }
    draw(name,out,f,uniforms={},count=0){
        const {p,u}=this.passes[name],w=out.w,h=out.h;
        gl.bindFramebuffer(gl.FRAMEBUFFER,out.fb||null);
        gl.viewport(0,0,w,h);
        gl.useProgram(p);
        if(u.frame)gl.uniform1f(u.frame.loc,f);
        if(u.quick)gl.uniform1f(u.quick.loc,1);
        if(u.size)gl.uniform2f(u.size.loc,w,h);
        let unit=0;
        for(let [k,obj] of Object.entries(uniforms)){
            if(!u[k])continue;
            const {type,loc}=u[k];
            if(type===gl.FLOAT)gl.uniform1f(loc,obj);
            else if(type===gl.INT)gl.uniform1i(loc,obj);
            else {
                if(typeof obj==='string')obj=this.assets[obj];
                gl.activeTexture(gl.TEXTURE0+unit);
                gl.bindTexture(gl.TEXTURE_2D,obj.slot);
                gl.uniform1i(loc,unit++);
            }
        }
        if(count>0){
            gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
            gl.drawArraysInstanced(gl.TRIANGLES,0,6,count);gl.disable(gl.BLEND)
        }else gl.drawArrays(gl.TRIANGLES,0,3);
        return out
    }
    first(f){
        let xyz=this.target('done',1,8);
        if(f<=128){
            let t=this.draw('iris',this.target('base'),f,{crest:'crest',salt:'salt',words:'words'});
            const inputs={src:t};
            for(let d of [2,4,8,16,32]){
                t=this.draw('soft',this.target('b'+d,d),f,{src:t,spread:d===2?.75:1});
                inputs['b'+d]=t
            }
            this.draw('develop',xyz,f,inputs)
        }
        if(f<91)return xyz;
        let a=this.draw('aurore',this.target('cast',1,8),f,{dawn:xyz,salt:'salt',words:'words'});
        return this.draw('portraits',a,f,{faces:'faces',palette:'palette',directions:'!sweep',lens:1595,first:84,count:16},16)
    }
    desk(f){
        if(f<=225)return this.first(f);
        const prev=f<233?this.first(f):'salt';
        return this.draw('desk',this.target('deskbase',1,8),f,{prev,typebeat:'!typebeat',salt:'salt',faces:'faces',desktop:'desktop',icons:'icons'})
    }
    pulse(f){
        if(f<=417)return this.desk(f);
        const form=f<442?this.desk(f):'salt';
        return this.draw('pulse',this.target('shine',1,8),f,{form,salt:'salt'})
    }
    paint(f){
        const image=this.pulse(f);
        this.draw('display',{w:canvas.width,h:canvas.height},f,{src:image})
    }
}
function paint(f,force=false){
    if(!loaded)return;
    const k=Math.max(0,Math.min(count-1,Math.round(f)));
    frame=k;if(!force&&k===renderKey)return;renderKey=k;
    pipe.paint(k);
    track.value=k;
    track.style.setProperty('--pct',(100*k/(count-1))+'%');
    clock.textContent=pos(k/60)+' / '+pos(dur)+' s';
    track.setAttribute('aria-valuetext','Bild '+(k+1));
}
function pause(){
    cancelAnimationFrame(raf);playing=false;
    if(node){node.onended=null;try{node.stop()}catch(e){}node.disconnect();node=null}
    playbtn.classList.remove('on');playbtn.setAttribute('aria-label','Abspielen');
    main.classList.remove('idle');
}
function jump(f){pause();paint(f)}
function step(){
    if(!playing)return;
    const offset=Math.max(0,(ear.currentTime-first)*rate+current);
    if(!repeat&&offset>=dur-.0005){pause();paint(count-1);return}
    paint(Math.min(count-1,Math.floor((offset%dur)*60)));
    raf=requestAnimationFrame(step);
}
async function start(f=frame){
    if(!loaded)return;
    pause();
    await ear.resume();
    current=(f>=count-1?0:f/60);first=ear.currentTime+.013;
    node=ear.createBufferSource();
    node.buffer=clip;node.loop=repeat;node.loopStart=0;node.loopEnd=dur;
    node.playbackRate.value=rate;
    node.connect(masterGain);
    node.onended=()=>{if(!repeat&&playing){pause();paint(count-1)}};
    playing=true;node.start(first,current);
    playbtn.classList.add('on');playbtn.setAttribute('aria-label','Pause');
    live=true;step()
}
function toggle(){if(!loaded)return;if(playing)pause();else start(live?frame:0).catch(err)}
screenbox.onclick=playbtn.onclick=toggle;
track.oninput=()=>{live=true;jump(+track.value)};
$('#pace').onclick=e=>{
    rate=rate===1?.5:rate===.5?.25:1;
    e.currentTarget.textContent=String(rate).replace('.',',')+'×';if(playing)start(frame).catch(err);
};
$('#mute').onclick=e=>{
    quiet=!quiet;e.currentTarget.classList.toggle('on',quiet);
    e.currentTarget.setAttribute('aria-label',quiet?'Ton an':'Ton aus');
    if(masterGain)masterGain.gain.setTargetAtTime(quiet?0:1,ear.currentTime,.009)
};
$('#loop').onclick=e=>{
    repeat=!repeat;e.currentTarget.classList.toggle('on',repeat);e.currentTarget.setAttribute('aria-pressed',String(repeat));
    if(playing)start(frame).catch(err)
};
function fit(){if(document.fullscreenElement)document.exitFullscreen();else main.requestFullscreen().catch(()=>{})}
$('#fit').onclick=fit;
function activity(){clearTimeout(timer);main.classList.remove('idle');if(playing)timer=setTimeout(()=>{if(playing)main.classList.add('idle')},1550)}
document.addEventListener('pointermove',activity);
document.addEventListener('fullscreenchange',activity);
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
document.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||!loaded)return;
    if(e.code==='Space'){e.preventDefault();toggle()}
    else if(e.code==='ArrowRight'||e.code==='ArrowLeft'){e.preventDefault();live=true;jump(frame+(e.code==='ArrowRight'?1:-1)*(e.shiftKey?6:1))}
    else if(e.code==='Home'){e.preventDefault();live=true;jump(0)}
    else if(e.code==='KeyF')fit();
    else if(e.code==='KeyM')$('#mute').click()
});
canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();pause();loaded=false;show('Grafikkontext unterbrochen. Bitte neu laden.')});
async function init(){
    gl=canvas.getContext('webgl2',{alpha:false,antialias:false,depth:false,stencil:false,powerPreference:'low-power',preserveDrawingBuffer:false});
    if(!gl)throw Error('Für diese Live-Vorschau wird WebGL 2 benötigt.');
    bright=!!gl.getExtension('EXT_color_buffer_float');
    gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);
    gl.disable(gl.DITHER);gl.disable(gl.DEPTH_TEST);
    const gt=gl.getExtension('WEBGL_debug_renderer_info');
    let sw=gt&&/swiftshader|llvmpipe|basic render/i.test(gl.getParameter(gt.UNMASKED_RENDERER_WEBGL));
    let wide=sw?640:1280;
    canvas.width=wide;canvas.height=wide*9/16;
    pipe=new Stage();
    ear=new AudioContext({sampleRate:48000,latencyHint:'interactive'});
    masterGain=ear.createGain();masterGain.connect(ear.destination);masterGain.gain.value=quiet?0:1;
    [clip]=await Promise.all([decode(DATA.sound).then(b=>ear.decodeAudioData(b)),pipe.prepare()]);
    delete DATA.sound;
    track.max=count-1;
    loaded=true;
    for(const k of [433,225,171,8,24]){pipe.paint(k);gl.finish()}
    if(gl.getError()!==gl.NO_ERROR)throw new Error('Grafikausgabe nicht verfügbar');
    show('');track.disabled=false;playbtn.disabled=false;
    const loc=Number(location.hash.replace('#',''));
    live=location.hash.length>1&&Number.isFinite(loc);
    paint(live?loc:0,true);
}
init().catch(err);
