from render import *
from motion_sheet import sheet
film=Film(640,2)
contact(film,[42.,43.,43.59,43.7,44.,44.34,44.68,44.94,45.14,45.35,45.53,45.7,
              45.94,46.12,46.34,46.58,46.82,47.1,47.42,47.79,48.04,48.57,49.34,50.83],'tide-d.jpg')
for beat in [44.89,45.44,45.96,46.97,47.75]:
    budget(HERE)
    Image.fromarray(np.ascontiguousarray(film.frame(beat*BEAT))).save(CHECK/f'tideD{beat:g}.png')
sheet(film,1435,1480,'approach-d.png',width=250)
