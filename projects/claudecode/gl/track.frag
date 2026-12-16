#version 330
/*reflectance*/
/*params*/
uniform sampler2D uWave;
uniform vec4 uBody;     // width, height, x overflow, y overflow
uniform vec4 uValues;   // position, magnification near caret, drag, coverage
uniform vec4 uStroke;   // n columns, bar width, roundness, amplitude
uniform vec4 uPhase;    // phase, span, frequency level, energy
uniform vec4 uMarker;   // ruler alpha, head alpha, pin width, ruler height
uniform vec4 uLight;    // lit bar width, depth polish, extra shoulder, display ratio
uniform vec4 uMotion;   // x and y shutter width, arrow width, marker only
uniform vec4 uPinMotion; // marker advance, top and bottom change, flag span
uniform vec2 uHover;     // normalized cursor sample and its visibility
uniform float uHandle;  // edge reflection on the raised centre line
uniform vec4 uGrow;
uniform float uGrowShift; // offset of exposed sound from the moving caret
uniform vec4 uDash;      // offset, period, length and height of a terminal dash
uniform vec2 uExpansion; // spacing change and initial y offset
uniform vec3 uDone,uNext,uPin,uRule;
in vec2 vCoord;
out vec4 fragColor;
float sdBox(vec2 p,vec2 h,float r){
    vec2 q=abs(p)-(h-r);
    return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
float soft(float d,float w){return clamp(.5-.5*d/max(w,.001),0.,1.);}
float headSDF(float x,float y,float width,float height,float flag){
    float pd=sdBox(vec2(x,y-.5*height),vec2(width,height)*.5,.1);
    float tab=max(abs(x)-flag,max(-y,y-2.166667*flag+abs(x)*.916));
    return min(pd,tab);
}
float area(float x,float edge){
    // Integral of the linear antialias across a pixel or shutter interval.
    float v=max(.0,min(x+edge,edge*2.));
    return v*v/(4.*edge)+max(.0,x-edge);
}
float passThrough(float x,float radius,float span,float aa){
    float f=span*.5;
    float left=area(x+radius+f,aa)-area(x+radius-f,aa);
    float right=area(x-radius+f,aa)-area(x-radius-f,aa);
    return clamp((left-right)/max(.001,span),.0,1.);
}
float markerCoverage(float dx,float y,float h,vec2 aa){
    float edge=.64*max(aa.x,aa.y);
    float f=uMotion.z;
    float w=uMarker.z;
    float spread=abs(uPinMotion.x);
    if(abs(dx)>f+w+edge+spread+abs(uPinMotion.w))return .0;
    if(length(uPinMotion.yzw)>.21){
        // Only the playhead collapses. Keep the exposed sound behind it sharp.
        const int steps=13;
        float total=.0;
        for(int i=0;i<steps;i++){
            float t=(float(i)+.5)/float(steps)-.5;
            vec4 del=uPinMotion*t;
            total+=soft(headSDF(dx-del.x,y-del.y,w,max(.08,h+del.z-del.y),max(.0,f+del.w)),edge);
        }
        return total/float(steps);
    }
    if(spread<.22)return soft(headSDF(dx,y,w,h,f),edge);
    float tab=clamp((2.166667*f-y)/.916,.0,f);
    float radius=max(.5*w,tab);
    return soft(max(-y,y-h),edge)*passThrough(dx,radius,spread,edge);
}
vec4 draw(vec2 p,vec2 aa){
    float width=uBody.x;
    float h=uBody.y;
    float col=width/uStroke.x;
    vec2 loc=p+.5*vec2(width,h);
    float marker=uValues.x*width;
    float dx=loc.x-marker;
    float k=exp2(-pow(abs(dx/uLight.x),2.));
    float expanded=loc.x-uValues.y*dx*k;
    float ix=floor(expanded/col);
    float indexMask=1.;
    float gather=uExpansion.x;
    float splitX=.0;
    float localWidth=.0;
    float dashCover=.0;
    bool test=uDash.w>.001;
    if(test){
        // Six signed waveform samples occupy each dash at the beginning.
        float u0=uDash.x*(1.-gather);
        float pitch=mix(uDash.y,col*6.,gather);
        float stepWidth=mix(uDash.z/6.,col,gather);
        float group=floor((expanded-u0)/pitch);
        float at=expanded-u0-group*pitch;
        float cell=clamp(floor(at/stepWidth),.0,5.);
        ix=group*6.+cell;
        indexMask=step(.0,ix)*step(ix,uStroke.x-.9999);
        splitX=at-(cell+.5)*stepWidth;
        localWidth=mix(stepWidth+.26,col*uStroke.y,smoothstep(.03,.61,gather));
        float halfDash=3.*stepWidth;
        vec2 line=vec2(at-halfDash,loc.y-h*.532258-uExpansion.y*(1.-gather));
        dashCover=soft(sdBox(line,vec2(halfDash,.5*uDash.w),.0),.61*max(aa.x,aa.y));
    }
    float centre=(ix+.5)*col;
    float pos=centre/width;
    vec4 data=textureLod(uWave,vec2(uPhase.x+pos*uPhase.y,uPhase.z),0.);
    float w=col*uStroke.y;
    float energy=1.+uValues.z*uLight.z*k;
    float toward=abs(centre-marker-uGrowShift);
    float live=1.-smoothstep(uGrow.x-uGrow.y,uGrow.x,toward);
    float kick=sin(live*3.14159265359);
    vec2 levels=uStroke.w*energy*data.rg*(live+kick*uGrow.z);
    if(test){
        w=localWidth;
        levels+=vec2(.5*uDash.w*(1.-live));
    }
    float stretch=mix(1.,.64+.72*data.w,uPhase.w);
    levels*=stretch;
    float height=levels.x+levels.y;
    float place=h*.532258+.5*(levels.y-levels.x);
    vec2 r=vec2(expanded-centre,loc.y-place);
    if(test)r=vec2(splitX,loc.y-place-uExpansion.y*(1.-gather));
    float d=sdBox(r,vec2(w,height)*.5,min(w,height)*.5*uStroke.z);
    // At the cut from the terminal a few complete dash groups still extend
    // outside the narrower track. Keep those until their own cells come home.
    float reachWidth=test?1.:soft(abs(expanded-width*.5)-width*.5,aa.x*.5);
    float mask=soft(d,max(aa.x,aa.y)*.65)*reachWidth;
    float caught=soft(dx,.5*(aa.x+abs(uPinMotion.x)));
    vec3 ink=mix(uNext,uDone,caught);
#ifdef INK_STUDIES
    float protect=uLight.w;
    if(protect>.5&&protect<6.5){
        // A 320-column signal drawn on a small display can put the first
        // spatial harmonic almost exactly at the pixel sampling frequency.
        // Test a few different treatments at actual projected pixel pitch.
        float weight=1.-smoothstep(5.1,8.1,col/max(.001,aa.x));
        float wall=smoothstep(.35,2.4,.5*height-abs(r.y));
        weight*=test?smoothstep(.58,.98,gather):1.;
        float q=col*.5;
        if(protect<1.5){
            float thicker=col*.851;
            float d1=sdBox(r,vec2(thicker,height)*.5,min(thicker,height)*.5*uStroke.z);
            mask=mix(mask,soft(d1,max(aa.x,aa.y)*.65)*reachWidth,weight);
        }else if(protect<2.5){
            mask=mix(mask,max(mask,.745*reachWidth),wall*weight);
        }else if(protect<3.5){
            float aperture=3.76;
            float edge=max(.55*aa.x,.11);
            float x=abs(r.x);
            float covered=passThrough(x,w*.5,aperture,edge)+passThrough(col-x,w*.5,aperture,edge);
            mask=mix(mask,covered*reachWidth,wall*weight);
        }else if(protect<4.5){
            vec2 adjacent=textureLod(uWave,vec2(uPhase.x+(pos+sign(r.x)/uStroke.x)*uPhase.y,uPhase.z),0.).rg;
            adjacent*=uStroke.w*energy*live;
            float inside=loc.y-h*.532258;
            float other=smoothstep(.5,3.8,min(inside+adjacent.r,adjacent.g-inside));
            mask=mix(mask,max(mask,.746*reachWidth),other*wall*weight);
        }else if(protect<5.5){
            mask=mix(mask,uStroke.y*reachWidth,wall*weight*.71);
        }else{
            float core=1.-smoothstep(.15,.83,abs(loc.y-h*.532258)/max(1.,uStroke.w));
            mask=mix(mask,.832*reachWidth,wall*weight*(.58+.21*core));
        }
    }
    if(protect>6.5){
        float exposure=1.-smoothstep(5.1,8.1,col/max(.001,aa.x));
        float wall=smoothstep(.35,2.4,.5*height-abs(r.y));
        float from=loc.y-h*.532258;
        float mean=data.b*uStroke.w*live;
        float body=soft(abs(from)-mean*.54,.76*max(aa.x,aa.y));
        exposure*=test?smoothstep(.58,.98,gather):1.;
        vec2 adjacent=textureLod(uWave,vec2(uPhase.x+(pos+sign(r.x)/uStroke.x)*uPhase.y,uPhase.z),0.).rg;
        adjacent*=uStroke.w*energy*live;
        float sharedInk=smoothstep(.39,2.38,min(from+adjacent.r,adjacent.g-from));
        float reserve=wall*exposure*reachWidth;
        if(protect<7.5){
            float core=1.-smoothstep(.15,.83,abs(from)/max(1.,uStroke.w));
            float target=max(mask,.746+.089*core);
            mask=mix(mask,target,sharedInk*reserve);
        }else if(protect<8.5){
            mask=mix(mask,mix(.723,.91,body),reserve*.76);
            ink*=1.-.224*body*exposure;
        }else if(protect<9.5){
            mask=mix(mask,.798+.145*body,reserve*(.58+.22*sharedInk));
            ink=mix(ink,ink*.68,body*exposure);
        }else if(protect<10.5){
            float fade=smoothstep(.036,.58,abs(from)/max(1.,uStroke.w));
            mask=mix(mask,.887+.09*body-.182*fade,reserve*(.65+.14*sharedInk));
        }else if(protect<11.5){
            mask=mix(mask,.728+.181*body,reserve*sharedInk*.71);
            ink=mix(ink,mix(ink*.68,ink*.86,caught),body*exposure);
        }else{
            float bloom=soft(abs(from)-mean*.39,4.6*max(aa.x,aa.y));
            mask=mix(mask,.814+.117*bloom,reserve*sharedInk*.70);
            ink=mix(ink,ink*.82,bloom*exposure);
        }
    }
#else
    // The energy trace is measured independently of the signed peaks. The
    // inside of the stroke uses the actual RMS of this audio interval.
    // Dampen the spatial carrier only where there is ink on both sides.
    if(uMotion.w<.5&&height>1.){
        float projected=col/max(.001,aa.x*uLight.w);
        float wide=1.-smoothstep(5.1,8.15,projected);
        float respond=(1.-uGrow.w)*(test?smoothstep(.57,.98,gather):1.);
        float local=loc.y-h*.532258-uExpansion.y*(1.-gather);
        float mean=.54*data.b*uStroke.w*energy*live;
        float body=soft(abs(local)-mean,.76*max(aa.x,aa.y));
        if(wide>.001&&respond>.001){
            float nearIndex=clamp(ix+sign(r.x),0.,uStroke.x-1.);
            vec2 adjacent=textureLod(uWave,vec2(uPhase.x+(nearIndex+.5)/uStroke.x*uPhase.y,uPhase.z),0.).rg;
            adjacent*=uStroke.w*energy*live;
            float other=smoothstep(.39,2.38,min(local+adjacent.r,adjacent.g-local));
            float inner=smoothstep(.35,2.4,.5*height-abs(r.y));
            float weight=inner*wide*other*respond*reachWidth;
            mask=mix(mask,.728+.181*body,weight*.71);
        }
        float deep=mix(.68,.86,caught);
        float positive=mix(1.245,1.085,caught);
        deep=mix(deep,positive,smoothstep(.25,.39,uLight.y));
        ink*=mix(1.,deep,body*respond*(1.-smoothstep(9.,19.,projected)));
    }
#endif
    float shade=clamp(r.x/w+.5,0.,1.);
    vec3 spec=mix(ink*.72,ink*1.13,smoothstep(.16,.71,shade));
    spec+=vec3(.11,.074,.04)*exp2(-pow(abs((shade-.66)*7.),2.));
    spec+=.12*k*vec3(1.,.53,.28);
    ink=mix(ink,spec,uLight.y);
    if(test)ink=mix(vec3(.32549,.32549,.31765),ink,max(.6*gather,live));
    if(uGrow.w>.001){
        // The freshly exposed ends catch the key while they are lifting.
        // Follow the signed tips separately, including the first short stroke.
        float side=abs(r.y)-height*.5;
        float edge=exp2(-abs(side)*.113);
        float away=abs(dx);
        float low=exp2(-away*.0025);
        float travel=toward-uGrow.x+uGrow.y*.65;
        float moving=exp2(-abs(travel)/max(72.,uGrow.y*.61));
        float view=max(low*.64+.52*k,.56*moving);
        float amount=mix(.81,1.08,smoothstep(.15,.95,low+.3*data.b));
        vec3 base=ink*amount*(.77+.23*mix(.45,1.1,smoothstep(.0,.91,loc.y/h)));
        base+=vec3(.29,.18,.1)*moving+view*edge*vec3(.47,.37,.31);
        base+=vec3(.081,.012,.0)*sin(3.14159265*shade)*low;
        ink=mix(ink,base,uGrow.w);
    }
    if(test)mask=mix(dashCover,mask,smoothstep(.0,.22,max(gather,live)))*indexMask;
    else mask*=smoothstep(.0,.32,live);
    mask*=1.-uMotion.w;
    vec4 outc=vec4(ink*mask,mask);
    float work=mod(loc.x+5.,10.)-5.;
    float tick=mod(round(loc.x/10.),10.);
    float rulerH=tick<.1?18.:(abs(tick-5.)<.1?12.:7.);
    float ry=loc.y-18.+rulerH*.5;
    float tr=sdBox(vec2(work,ry),vec2(.92,.5*rulerH),.1);
    float ta=soft(tr,.62*max(aa.x,aa.y))*uMarker.x*step(.0,loc.x)*step(loc.x,width);
    outc=mix(outc,vec4(uRule,1.),ta);
    if(uHover.y>.001){
        // The hairline belongs immediately below the moving playhead. At a
        // coincidence the marker itself covers it, even at subpixel spacing.
        vec2 at=loc-vec2(width*uHover.x,.5*(h+19.));
        float bar=sdBox(at,vec2(1.4,.5*(h-19.)),.0);
        float exposed=soft(bar,.58*max(aa.x,aa.y))*uHover.y*(80./255.);
        outc=mix(outc,vec4(vec3(32.,31.,30.)/255.,1.),exposed);
    }
    vec2 pin=vec2(dx,loc.y-.5*h);
    float pa=.0;
    if(uMarker.y>.001)pa=markerCoverage(dx,loc.y,h,aa)*uMarker.y;
    float reach=exp2(-abs(pin.x-3.)*.124);
    float within=soft(abs(pin.y)-h*.5,2.);
    outc.rgb*=1.-within*reach*uMarker.y*(.15+.28*uValues.z);
    outc.rgb*=1.-within*exp2(-abs(pin.x-1.)*.113)*.72*uGrow.w;
    if(uGrow.w>.001&&outc.a>.01){
        // Retain the warm reflected light within the pen's shadow before
        // taking that light through the photographic shoulder.
        outc.rgb=mix(outc.rgb,reflectance(outc.rgb/outc.a)*outc.a,uGrow.w);
    }
    vec3 pen=mix(uPin,uDone,.22*uValues.z);
    if(uHandle>.001&&pa>.002){
        float shaft=smoothstep(23.,31.,loc.y);
        float halfW=.5*uMarker.z;
        float strip=min(.48,halfW*.20);
        float aaMark=.58*max(aa.x,aa.y);
        float sweep=max(.15,abs(uPinMotion.x));
        float left=passThrough(dx+halfW-strip,strip,sweep,aaMark);
        float right=passThrough(dx-halfW+strip,strip,sweep,aaMark);
        float rim=uHandle*shaft;
        pen*=1.-rim*.37*clamp(right/max(.01,pa),.0,1.);
        pen=mix(pen,vec3(1.,.844,.652),rim*clamp(left/max(.01,pa),.0,1.));
    }
    outc=mix(outc,vec4(pen,1.),pa);
    return outc;
}
void main(){
    vec2 aa=fwidth(vCoord);
    vec2 trail=uMotion.xy;
    float move=length(trail);
    vec4 outc=vec4(0.);
    if(move<.5)outc=draw(vCoord,aa);
    else{
        const int steps=9;
        for(int i=0;i<steps;i++){
            float q=(float(i)+.5)/float(steps)-.5;
            outc+=draw(vCoord+trail*q,aa)/float(steps);
        }
    }
    fragColor=outc*uValues.w;
}

