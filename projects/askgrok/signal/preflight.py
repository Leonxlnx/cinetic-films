"""Offline checks for a local WebGL stage, independent of any system browser."""
from studio import *
import subprocess,moderngl,base64,zlib,soundfile
import io
def compile_es(allPrograms):
    ctx=moderngl.create_standalone_context(require=330)
    pre="#version 300 es\nprecision highp float;\nprecision highp int;\nprecision highp sampler2D;\n"
    try:
        for name,shader in allPrograms.items():
            if name in ('tri','cast','library'):continue
            v=allPrograms['cast' if name in ('portraits','placement') else 'tri']
            program=ctx.program(vertex_shader=pre+v,fragment_shader=pre+allPrograms['library']+'\n'+shader)
            print(name,len(list(program)))
            program.release()
        print(ctx.info["GL_RENDERER"],ctx.error)
    finally:ctx.release()
def check(html):
    subprocess.run(["node","--check",str(P/"stage.js")],check=True)
    text=html.read_text("utf8")
    assert not any(token in text.lower() for token in ('@people','slack','imagegen','127.0.0.1','localhost','</script><script'))
    stage=json.loads(text.split("const DATA=",1)[1].split(';\n"use strict";',1)[0])
    compile_es(stage['programs'])
    def bytesof(name):return zlib.decompress(base64.b64decode(name))
    for name,p in stage['textures'].items():
        tex=bytesof(p)
        w,h,n=struct.unpack('<III',tex[:12])
        assert w*h*n*(4 if name.startswith('!') else 1)==len(tex)-12,name
        print(name,w,h,n)
    wave=soundfile.info(io.BytesIO(bytesof(stage['sound'])))
    assert wave.samplerate==48000 and wave.channels==2 and wave.frames>=stage['frames']*800
    print(wave.frames,stage['frames'],hashlib.sha256(html.read_bytes()).hexdigest()[:15])
if __name__=='__main__':check(ROOT/'Vorschau'/sys.argv[1])
