"""Tie the disappearance to the ink itself and clean the source-to-film release."""
from pathlib import Path
p=Path("membrane.glsl")
s=p.read_text(encoding="utf-8-sig")
def rep(x,y):
    global s
    if x not in s:raise RuntimeError('missing '+x[:70])
    s=s.replace(x,y)
rep('''    return src*exposure;''','''    float lamp=card(v,vec3(-.06,.049,.95),vec2(.88,.52),-.31,.46);
    float side=card(v,vec3(.11,.23,.7),vec2(.7,.058),-.34,.048);
    float ground=card(v,vec3(.38,-.068,.64),vec2(.96,.43),-.27,.16);
    vec3 fill=vec3(.71,.95,1.05)*lamp*2.15+vec3(.95,.99,1.)*side*1.41;
    fill+=vec3(.92,.97,.99)*ground*1.17;
    return src+fill;''')
rep('''    float colorFilm=depthNm(uv,p);
    float around=bell(x/.51)*bell(f.coord.y/.26);
    float centerTone=104.+24.*wav;
    float thick=mix(colorFilm,centerTone,around*.84);''','''    float colorFilm=depthNm(uv,p);
    // Reflected colors narrow to the first three hundred nanometres
    // around the draining region. Broad white centers, cyan overtone.
    float broad=bell((f.coord.y+.047*local.x+.017*wav)/.31);
    float localCalm=bell(x/.56);
    float around=broad*(.32+.68*localCalm);
    float centerTone=94.+9.*wav+2.*local.y;
    float layer=172.+.251*(colorFilm-438.)+v*67.+42.*wav+18.*shear.x;
    layer=16.+281.*stepSoft(-91.,388.,layer);
    float thick=mix(layer,centerTone,around);''')
rA=s.index('    float curl=')
rB=s.index('    float velvet=',rA)
s=s[:rA]+'''    float contact=bell((letter-4.1)/3.12);
    float bleed=stepSoft(42.,3.,letter);
    thick=mix(thick,99.+4.*wav,control.z*bleed*.87);
    // Once the letters are read, their Newton-black domains grow. The
    // distance field of each glyph continues into the free surrounding film.
    // The local stream contributes distortion only beyond the letter stroke.
    float k=max(0.,control.w)*1310.;
    vec2 delta=xy-vec2(960.,535.);
    float outDist=length(max(abs(delta)-vec2(100.,15.),vec2(.0)));
    float bodyGap=max(27.,outDist);
    float dist=mix(letter,bodyGap,stepSoft(18.,31.,letter));
    float churn=.41*wav+.34*local.x+.24*shear.y;
    float along=.29*local.y+.36*shear.x+.18*vort.y;
    float jitter=stepSoft(5.,54.,dist)*min(93.,.23*dist);
    float blackPath=dist+jitter*(churn+.61*along);
    float smear=1.2+min(57.,.164*k);
    float flood=stepSoft(k+smear,k-smear,blackPath)*stepSoft(-.002,.0008,control.w);
    float centerline=.094*sin(2.8*x+.74*time)+.029*local.y;
    float dome=abs(v-centerline)+.142*churn+.046*along;
    float basin=stepSoft(.944,.69,dome);
    float cap=flood*basin;
    float etchedBlack=stepSoft(.51*pixel,-.51*pixel,letter)*control.z;
    thick=mix(thick,3.54+.7*wav,max(cap,etchedBlack));
''' +s[rB:]
rep('''    vec3 response=(R+vec3(.014,.019,.023)*(1.-velvet))*softbox;''','''    softbox+=vec3(.93,.975,.98)*around*4.;
    vec3 response=(R+vec3(.012,.017,.024)*(1.-velvet))*softbox;''')
rep('''    response=mix(response,silver,.145);''','''    response=mix(response,silver,.085);''')
rep('''    response+=vec3(.82,.91,.98)*(.02+.14*a)*contact*control.z*(1.-cap);''','''    response+=vec3(.82,.91,.98)*(.01+.05*a)*contact*control.z*(1.-cap);''')
p.write_text(s,encoding="utf-8")
p=Path("wetprint.py")
s=p.read_text(encoding="utf-8-sig")
a=s.index("def source_elements(");b=s.index("def wet_params(",a)
s=s[:a]+'''def source_elements(c,f,p):
    q=curve(f,608.,636.,(.33,.004,.23,1.))
    if q<1.:
        with alpha(c,1.-q):
            with local(c,0.,p.y-an.Q_BASE-27.*q):
                an.response(c,590.)
                an.header(c,590.,0.)
                an.source(c,590.,0.,False)
    if f<665:
        release=smooth(f,639.,657.)
        h=p.sz*1.173
        base=tint('#d7e6e5','#dce9e7',p.lift)
        rect(c,p.x-2.,p.y-p.sz*.566,p.w+4.,h,base,1.+6.*p.lift,1.-release)
        ink=tint(an.EVIDENCE,INK,p.lift)
        if f<=639:
            txt(c,an.QUOTE,p.x,p.y,p.sz,ink,an.Q_WT,ls=p.ls)
        else:
            qL=curve(f,639.,657.,(.54,.0,.42,1.))
            qR=curve(f,641.,659.,(.48,.0,.47,1.))
            before,after=an.QUOTE.split(NEAR)
            xR=p.x+letter_x(an.QUOTE,after,p.sz,an.Q_WT,p.ls)
            # The other clauses move behind the body of the selected word.
            left=p.dark_x-.5*p.dark_w
            right=p.dark_x+.5*p.dark_w
            with crop(c,p.x-18.,p.y-h,left-p.x+11.,2.*h):
                txt(c,before,p.x+127.*qL,p.y,p.sz,ink,an.Q_WT,a=smooth(qL,.88,.0),ls=p.ls)
            with crop(c,right+7.,p.y-h,1940.-right,2.*h):
                txt(c,after,xR-156.*qR,p.y,p.sz,ink,an.Q_WT,a=smooth(qR,.83,.0),ls=p.ls)
            txt(c,NEAR,p.dark_x,p.y,p.sz,ink,an.Q_WT,'c',smooth(f,659.,650.),p.ls)
''' + s[b:]
rep('''    half=keys(f,[(642.,.5,(.41,.06,.12,1.)),(657.,45.,(.42,.01,.23,1.)),(699.,501.,(.3,.17,.34,1.)),(731.,555.,(.41,.0,.31,1.)),(766.,188.,(.42,.03,.19,1.)),(800.,1.4),(816.,.63)])
    left=curve(f,642,679,(.45,.0,.28,1.))
    x=mix(p.dark_x,960.,left)
    w=mix(4.,1184.,left)
    y=mix(p.y,540.,left)''','''    half=keys(f,[(642.,.5,(.32,.08,.28,1.)),(654.,41.,(.41,.02,.22,1.)),(696.,531.,(.3,.17,.34,1.)),(731.,593.,(.41,.0,.31,1.)),(766.,188.,(.42,.03,.19,1.)),(800.,1.4),(816.,.63)])
    left=curve(f,651,680,(.41,.0,.22,1.))
    x=mix(p.dark_x,960.,left)
    w=mix(p.dark_w*.5+16.,1184.,left)
    y=mix(p.y,540.,left)''')
rep('''    depth=keys(f,[(647.,-.43),(686.,-.22,(.3,.02,.32,1.)),(736.,.774),(778.,.89),(809.,1.08)])
    printed=smooth(f,646.,659.)*smooth(f,732.,710.)''','''    depth=keys(f,[(638.,-.16),(691.,-.019,(.35,.02,.34,1.)),(705.,-.003,(.49,.0,.59,.19)),(715.,.027,(.49,.21,.23,1.)),(746.,1.007),(775.,1.08)])
    printed=smooth(f,640.,642.)*smooth(f,727.,716.)''')
rep('''    visible=0.
    if f>=730.:''','''    visible=0.
    if f>=729.:''')
rep('''        time=1.41+t*.72,seed=5,light=-.0215*t,shift=.017,
        exposure=.985,''','''        time=1.21+t*.61,seed=5,light=-.0215*t,shift=.017,
        exposure=1.07,''')
rep('''    return mix(1061.,960.,a),535.-87.*q,1.,smooth(f,725.,746.)''','''    return mix(1061.,960.,a),535.-87.*q,1.,smooth(f,729.,746.)''')
p.write_text(s,encoding="utf-8")
p=Path("answer.py");s=p.read_text(encoding="utf-8-sig")
rep('''    wt=515 if stage>=.995 else C_WT''','''    wt=int(round(mix(C_WT,515,stage)))''')
rep('''    with local(c,base,LABEL_Y+36.*(1.-q)-46.*collapse,z):
        txt(c,SUPPORT,0.,0.,14.52,MUTE,432,a=a)''','''    lift=curve(f,507.,527.,(.24,.49,.21,1.))
    with local(c,base,LABEL_Y+23.*(1.-lift)-46.*collapse,z):
        txt(c,SUPPORT,0.,0.,14.52,MUTE,432,a=a*smooth(f,507.,521.))''')
rep('''        q=curve(f,488,509,(.38,.0,.22,1.))''','''        q=curve(f,485,500,(.38,.0,.23,1.))''')
p.write_text(s,encoding="utf-8")
p=Path("boards.py");s=p.read_text(encoding="utf-8-sig")
rep('''if __name__=="__main__":''','''def paper_film_b(ed):
    page(ed,'release-b',series('wetprint',[626,650,661,677,699,718,729,751,775,789]),width=554,native=[4,5])
if __name__=="__main__":''')
p.write_text(s,encoding="utf-8")
