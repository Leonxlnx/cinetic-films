from machine import *
def patch(path,changes):
    p=P/path
    x=p.read_text(encoding="utf-8-sig")
    for a,b in changes:
        if a not in x:raise ValueError((path,a))
        x=x.replace(a,b)
    p.write_text(x,encoding="utf-8")
notes=Path('spot_experiment.py').read_text(encoding='utf-8-sig')
reframing=notes[notes.index('EYE='):notes.index('def beam_visible()')]
reframing=reframing.replace('def fwd(f):','def opening_world(f):').replace('subject.opening_world(f)','macro_source(f)')
patch("return_to_subject.py",[
    ("import opening","import opening,finale"),
    ("def opening_world(f):","def macro_source(f):"),
    ("def draw(s):",reframing+"\ndef draw(s):")])
patch('spot_experiment.py',[("subject.opening_world","subject.macro_source")])
patch('build.py',[("1862:('return_to_subject.py','study.py','computer.py','opening.py','orb.glsl')","1862:('return_to_subject.py','study.py','computer.py','opening.py','finale.py','spray.py','orb.glsl')")])
patch('ui.py',[
 ("-22.3*v,14.2,MUTE,461,'r',1.)","-22.3*v,14.2,MUTE,461,'r',smooth(v,.445,.11))"),
 ("icon(c,'high',w-143,22.3*(1.-v),MUTE,1.)","icon(c,'high',w-143,22.3*(1.-v),MUTE,smooth(v,.53,.90))"),
 ("txt(c,'High',w-106,22.3*(1.-v),14.2,MUTE,461,'r',1.)","txt(c,'High',w-106,22.3*(1.-v),14.2,MUTE,461,'r',smooth(v,.53,.90))")])
patch("film.py",[
 ("Exposure(137,154,.202,7,'','typed aperture'),","""Exposure(137,142,.157,7,'','typed aperture'),
 Exposure(142,151,.111,9,'','the wet edge meets the words'),
 Exposure(151,154,.171,7,'','complete the question'),"""),
 ("Exposure(261,275,.139,6","Exposure(261,275,.076,6")])
