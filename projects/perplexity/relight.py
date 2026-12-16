from machine import *
src=Path('bubble.frag')
if not Path('ref/light-a.frag').exists():Path('ref/light-a.frag').write_bytes(src.read_bytes())
def rep(before,after):
    global s
    assert before in s,before
    s=s.replace(before,after)
s=Path('ref/light-a.frag').read_text(encoding="utf-8-sig")
rep('float movement=time;', '''float movement=time;
    vec2 change=vec2(.258,.834)*float(mode);
    float dir=(mode==3 || mode==5)?-1.:1.;''')
rep('vec2 v=flowA(p+(.42-f)*bend);','vec2 v=flowA(p+change+(.42-f)*bend);')
rep('vec2 b=flowB(p-.187+(.72-f)*bend.yx);','vec2 b=flowB(p-.187-change+(.72-f)*bend.yx);')
rep('vec2 d=v*.087+b*.027;', '''vec2 d=(v*.093+b*.024)*dir;
        vec2 halfStep=p-.5*dt*d;
        v=flowA(halfStep+change+(.42-f)*bend);
        b=flowB(halfStep-.187-change+(.72-f)*bend.yx);
        d=(v*.093+b*.024)*dir;''')
rep('.00125*flowB(p*9.);','.00125*flowB(p*9.+change);')
rep('thick=base+u.y*194.+p.y*171.+(p.x-u.x)*61.;','thick=base+u.y*164.+p.y*181.+(p.x-u.x)*87.;')
rep('return thick;', '''return thick;''')
rep('vec3 c=vec3(.145,.16,.17)+vec3(.85,.96,1.)*key+vec3(.58,.68,.74)*second+vec3(.17,.18,.26)*third;', '''vec3 c=vec3(.071,.113,.155)+vec3(.85,.96,1.)*key+vec3(.73,.97,1.14)*second+vec3(.14,.28,.46)*third;
    // Black flags give the rim a gap. Two broad silk sources light the lower film.
    float softbox=pow(sat(dot(r,normalize(vec3(-.25,.84,-.35)))),2.);
    c+=softbox*vec3(.89,.84,.83)+vec3(.55,.64,.77)*pow(sat(dot(r,normalize(vec3(.48,-.81,.1)))),5.);
    float v1=box(r,vec3(-.42,.84,.28),vec2(.65,.105),-.03,.055);
    c+=v1*vec3(.014,.019,.1);''')
rep('vec2(.042,.91),.26,.012','vec2(.024,.68),.26,.007')
rep('vec2(.013,.74),.26,.007','vec2(.013,.46),.26,.005')
rep('vec2(.46,.22),-.37,.018','vec2(.36,.162),-.32,.023')
rep('vec2(.016,.23),-.37,.002','vec2(.007,.23),-.32,.002')
rep('vec2(.105,.74),-.34,.038','vec2(.069,.69),-.34,.026')
rep('float thick=layer(u,time,464.);', 'float thick=layer(u,time,514.);')
rep('result+=.24*back*(.44+(.68+.25*u.x)*sq(1.-c));','''result+=.12*back*(.23+(.8+.25*u.x)*sq(1.-c));
    result+=.028*lighting;
    result*=vec3(1.,.992,1.04);''')
rep('result=mix(grey,result,1.08);', '''result=mix(grey,result,.99);
    float rim=1.-c;
    result*=1.-.42*exp(-sq((rim-.74)*13.));
    result+=vec3(.32,.44,.51)*exp(-sq((rim-.943)*41.));''')
rep('result*=1.-.7*graze;', 'result*=1.-.89*graze;')
rep('return mix(transfer(bg*5.),transfer(result*1.43),alpha);','return mix(transfer(bg*5.),transfer(result*1.32),alpha);')
src.write_text(s,encoding='utf-8')
