from fetch import *
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
(D/'cache').mkdir(exist_ok=True)
(D/'proof').mkdir(exist_ok=True)
for w in (420,490,560,610):
    font=instantiateVariableFont(TTFont(SOUND/'Figtree.ttf'),{'wght':w},inplace=True)
    font.save(D/'cache'/f'F{w}.ttf')

