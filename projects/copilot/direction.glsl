// The last camera sees precisely the arrow-down Codicon's 16-unit square.
// With R = 2.5 icon units, the arms run (+5,-5) and (-5,-5) relative
// to their common tip. A center pair becomes the long stem of the arrow.
vec2 arm=vec2(1.-2.*y,side*2.*y);
arm+=vec2(1.,side)*((width-.5)*.4*.70710678);
vec2 stem=vec2(.905-4.305*y,(width-.5)*.4);
float spine=float(id==4||id==5)*smoothstep(.65,1.09,converge.x);
vec2 dir=mix(arm,stem,spine);
