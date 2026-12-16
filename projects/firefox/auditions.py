from source import *
from collect import music
from references import thumb
for k in sys.argv[1:]:
    try:
        music(k)
        pg=entries(k)
        print(k,' '.join(pg.get_text(' ',strip=True).split()).split('Album ')[-1][:164],flush=True)
        thumb(k+':43')
    except Exception as e: print(k,repr(e),flush=True)

