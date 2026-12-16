"""Add the optical type matte and screen-space aperture control."""
from pathlib import Path
p=Path("studio.py")
s=p.read_text(encoding="utf-8-sig")
s=s.replace("    def begin(self,name='orb',**kw):",'''    def register(self,name,a):
        # Optional coverage mask, oriented identically to the optical world.
        if name in [n for n,_ in self.textures]:return
        t=self.ctx.texture((a.shape[1],a.shape[0]),1,np.ascontiguousarray(a).tobytes())
        t.repeat_x=False;t.repeat_y=False
        t.filter=(gl.LINEAR,gl.LINEAR)
        self.textures.append((name,t))
    def begin(self,name='orb',**kw):''')
p.write_text(s,encoding="utf-8")
p=Path("orb.glsl")
s=p.read_text(encoding="utf-8-sig")
s=s.replace("struct Illum",'''uniform sampler2D negative;
struct Illum''',1)
s=s.replace("    float present=sat",'''    if(style==2){
        // A registered type matte on the dry side is visible only where
        // reflected light has vanished. Foreground return flows across it.
        vec2 pType=xy-extra.xy;
        float gate=1.-stepSoft(7.5,31.,depth);
        float release=extra.w;
        vec2 warp=flowA(u*1.93+vec2(.02*time,0.))*6.;
        pType+=warp*(1.-gate)*(1.-release);
        vec2 uv=pType/vec2(288.,144.)+.5;
        float glyph=textureLod(negative,uv,0.).x;
        rgb=mix(rgb,ivory,glyph*mix(gate,1.,release)*extra.z);
    }
    float present=sat''',1)
p.write_text(s,encoding="utf-8")
