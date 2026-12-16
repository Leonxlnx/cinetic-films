"""Reference material for the official, tagged 26.3 desktop interface."""
from inputs import *
BASE='https://raw.githubusercontent.com/Stellarium/stellarium/v26.3/'
REFERENCE='https://github.com/Stellarium/stellarium/blob/v26.3/'
def app(path,rel=None):
    if rel is None:rel='cache/vendor/'+path.split('/')[-1]
    return get(rel,BASE+path,REFERENCE+path,'interface reference')
if __name__=='__main__':
    get('assets/brand.png','https://stellarium.org/img/nd/bg-header.png','https://stellarium.org/en_GB/','brand reference')
    get('assets/mark.png','https://stellarium.org/img/favicon/128x128/stellarium.png','https://stellarium.org/en_GB/','official icon')
    for path in sys.argv[1:] or ['data/gui/guiRes.qrc','data/gui/normalStyle.css','data/gui/icons.svg',
                          'src/ui/dateTimeDialog.ui','src/gui/DateTimeDialog.cpp','src/gui/StelGui.cpp',
                          'src/gui/StelGuiItems.cpp','src/core/StelCore.cpp','COPYING']:
        try:app(path)
        except Exception as e:print(e)

