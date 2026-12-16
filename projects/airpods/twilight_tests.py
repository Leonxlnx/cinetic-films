from render import *
film=Film(768,4)
beats=[58.,60.,61.7,62.2,62.8,63.41,63.85,64.22,64.57,64.84,65.27,66.18,68.55,69.96,70.42,70.84,
       71.11,71.34,71.55,71.76,71.99,72.,72.24,73.14,74.55,75.44,75.93,77.82]
contact(film,beats,'twilight.jpg')
for f in [392,621,665,964,1037,1386,1454,1501,2189,2394]:
    budget(HERE)
    a=film.frame(f/FPS)
    b=film.frame(f/FPS,7)
    image=Image.fromarray(np.ascontiguousarray(np.vstack([a,b])))
    image.save(CHECK/f'shutter{f}.png')
    print(f,round(np.abs(a.astype('f4')-b).mean(),2),flush=True)
