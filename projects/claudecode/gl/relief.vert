#version 330
// Instanced signed bars cut directly from the decoded stereo passage. Each has
// two semicircular ends, a narrow stepped chamfer and a variable depth.
/*params*/
uniform vec3 uOrigin,uRight,uDown,uDepth;
in vec4 aPoint;        // endpoint mix, radius normal xy, depth weight
in vec2 aRoll;         // inward bevel, downward roll
in vec3 aNormal;
out vec3 vNormal;
out vec3 vAt;
out vec4 vState;
out vec4 vShape;
out vec2 vCore;
void main(){
    Column bar=columnAt(gl_InstanceID);
    float roll=bar.rad*.34*uMotion.y;
    float r=bar.rad-roll*aRoll.x;
    float x=bar.center+aPoint.y*r;
    float y=uPrint.x+mix(-bar.h.x+bar.rad,bar.h.y-bar.rad,aPoint.x)+aPoint.z*r;
    float height=max(0.,aPoint.w*bar.depth-min(bar.depth*.75,roll*aRoll.y));
    vec3 anchor=uOrigin+uRight*x+uDown*y-uDepth*height;
    // Near clipping at approximately 1/7 of the camera distance.
    gl_Position=vec4(anchor.xy/vec2(960.,540.)-anchor.zz,.48*anchor.z-.21,anchor.z);
    vNormal=aNormal;
    vAt=vec3(x,y,height);
    vState=vec4(bar.distance,bar.prominence,height/max(.001,bar.depth),bar.detail);
    float yAt=y-uPrint.x+bar.h.x;
    float lengthY=bar.h.x+bar.h.y;
    vShape=vec4(x-bar.center,yAt,yAt/lengthY,lengthY);
    vCore=vec2(y-uPrint.x,bar.energy);
}

