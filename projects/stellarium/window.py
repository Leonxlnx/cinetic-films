"""First-party desktop controls for a local screen reconstruction."""
from product import *
BARS=(('ConstellationLines','ConstellationLabels','ConstellationArt'),('EquatorialGrid','AzimuthalGrid'),
      ('Ground','CardinalPoints','Atmosphere'),('Nebula','Planets'),('EquatorialMount','GotoSelectedObject','NightView','FullScreen'),
      ('TimeRewind','TimeRealtime','TimeNow','TimeForward'),('Quit',))
ACTIVE={'Ground','CardinalPoints','Atmosphere','FullScreen','GotoSelectedObject'}
SIDEBAR=('Location','Time','Sky','Search','Settings','AstroCalc','Help')
def names():
    for group in BARS:
        for name in group:
            if name=='Quit':yield 'btQuit'
            elif name.startswith('Time'):yield from ['bt'+name+'-'+v for v in ('off','on')]
            else:yield 'bt'+name+('-on' if name in ACTIVE else '-off')
    yield 'btTimePause-on'
    for name in SIDEBAR:yield 'bbt'+name+'-off'
    yield 'bbtTime-on'
    for name in ['Left','Middle','Right','Single']:yield 'btbg'+name
    yield 'miscGlow32x32'
def collect():
    for p in names():
        try:app('data/gui/'+p+'.png','assets/icons/'+p+'.png')
        except Exception as exc:print(exc)
if __name__=='__main__':collect()
