"""Use one ticket for native exposure, phone optics and the signed score."""
from pilot import *
import retina, revision, holds, page, backlight, exposure as exposure_study
def diagnostic(short):
    start=time.monotonic()
    def elapsed():return time.monotonic()-start
    revision.collect(C/'master')
    if (C/'preview.mp4').is_file():
        import arrivals
        arrivals.check(C/'master',True)
    import bars
    bars.check(C/'master',True)
    print('Score in',round(elapsed(),2),'seconds',flush=True)
    for name in ('firstcut_1.mp4','prism-D.mp4','preview.mp4'):
        file=C/name
        if file.is_file():
            guard.budget(C,10)
            retina.collect(file,file.stem)
    print('Optics in',round(elapsed(),2),'seconds',flush=True)
    holds.compare()
    import prompt
    prompt.run(C/'read')
    print('Phone checks in',round(elapsed(),2),'seconds',flush=True)
    out=C/'pilot';out.mkdir(exist_ok=True)
    report=stage_check(out,short)
    compare(out,report)
    if elapsed()<172.:
        box=C/'read';box.mkdir(exist_ok=True)
        backlight.study(box,elapsed()>135.)
    if elapsed()<149. and '--alternate-page' in sys.argv:page.screen_variants(C/'release',elapsed)
    if elapsed()<179.:
        study=C/'exposure'
        study.mkdir(exist_ok=True)
        exposure_study.test(study,elapsed()>135.,max(13.,211.-elapsed()))
    print('All checks in',round(elapsed(),1),'seconds',flush=True)
if __name__=='__main__':diagnostic('--short' in sys.argv)
