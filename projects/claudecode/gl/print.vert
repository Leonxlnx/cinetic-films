#version 330
in vec3 iCenter,iX,iY;
in vec4 iDim;
in vec4 iPrint;
in vec4 iTint;
in vec4 iStyle;
in vec4 iClip;
in vec4 iTrails;
in vec4 iAlt;
out vec2 vAt;
flat out vec2 vDim;
flat out vec4 vPrint, vTint, vStyle, vClip,vTrails,vAlt;
void main(){
    vec2 q=vec2(gl_VertexID & 1,gl_VertexID >> 1) - .5;
    vAt=q*(iDim.xy+2.*iDim.zw);
    vec3 p=iCenter+iX*vAt.x+iY*vAt.y;
    gl_Position=vec4(p.xy/vec2(960.,540.)-p.zz,0.,p.z);
    vDim=iDim.xy;
    vPrint=iPrint;
    vTint=iTint;
    vStyle=iStyle;
    vClip=iClip;
    vTrails=iTrails;
    vAlt=iAlt;
}

