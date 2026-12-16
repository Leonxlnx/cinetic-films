from machine import *
def patch(path,changes):
    p=P/path
    x=p.read_text(encoding="utf-8-sig")
    for a,b in changes:
        if a not in x:raise ValueError((path,a))
        x=x.replace(a,b)
    p.write_text(x,encoding="utf-8")
patch("answer.py",[
    ("RELEASE=608","RELEASE=608\n# The source moves only after the claim has risen above its first edge.\nCLEAR_CLAIM=495."),
    ("curve(f,488,524,(.28,.01,.18,1.))","curve(f,CLEAR_CLAIM,524,(.28,.01,.18,1.))"),
    ("label=curve(f,488,527,(.31,.062,.61,.981))","label=curve(f,CLEAR_CLAIM,527,(.31,.062,.61,.981))"),
    ("come=smooth(f,502,519)","come=smooth(f,516,526)"),
    ("show=smooth(f,508,524)","show=smooth(f,518,529)")])
patch("math_fit.py",[
    ("curve(f,488,524,(.28,.01,.18,1.))","curve(f,an.CLEAR_CLAIM,524,(.28,.01,.18,1.))"),
    ("label=curve(f,488,527,(.31,.062,.61,.981))","label=curve(f,an.CLEAR_CLAIM,527,(.31,.062,.61,.981))")])
patch("wetprint.py",[
    ("def thin_params(f,p):",'''def opening_amount(f):
    return curve(f,800.,837.,(.4,.014,.19,1.))
def thin_params(f,p):'''),
    ("    return mix(1061.,960.,a),535.-87.*q,1.,smooth(f,729.,746.)",'''    # The ink is reversed exactly once by the moving film. The rising
    # input carries the whole word above its edge while the ink clears.
    lift=111.39*opening_amount(f)
    leave=smooth(f,827.,810.)
    return mix(1061.,960.,a),535.-87.*q-lift,1.,smooth(f,729.,746.)*leave''')])
patch("computer.py",[("v=curve(f,800.,837.,(.4,.014,.19,1.))","v=wetprint.opening_amount(f)")])
patch("membrane.glsl",[
    ("        rgb=mix(rgb,ivory,glyph);",'''        // A bright meniscus can run through the word for a few frames.
        // Transfer ink to the light side, ivory to the dark side. There
        // is only one type mask and one physical inversion.
        vec3 paperInk=vec3(40.,38.,32.)/255.;
        vec3 letterColor=mix(ivory,paperInk,stepSoft(.415,.525,luma(rgb)));
        rgb=mix(rgb,letterColor,glyph);''')])
patch('source_motion.py',[('start=496.', 'start=CLEAR_CLAIM'),('gap(f,496.)','gap(f,CLEAR_CLAIM)'),('float(g.y-y+.845*(g.h-2.34)*.5-.342*wet.TYPE*z-e[3])','float(g.y-bottom-wet.opening_amount(f)*111.39)'),('lifted %6.1f','original %6.1f')])
