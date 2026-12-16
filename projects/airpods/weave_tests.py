from scorestage import *
from boulevard import Boulevard
a=Lens(640,2)
city=Boulevard(a)
p=Pods(a)
score=Score(a,city,p)
for i,b in enumerate((32.,32.6,33.2,33.94,34.39,34.6,34.92,35.24,35.52,35.84,36.14,36.48,37.5,38.35,39.,39.84,40.42,41.2,42.,43.,44.,45.,46.,46.8,47.5,48.24,49.8,51.7,52.34,53.,54.,55.,55.92)):
    budget(HERE)
    t=b*60./117.
    image=score.proof(b,t,exp(-((b%1.)/.27)**2),.51,.7)
    Image.fromarray(np.ascontiguousarray(image)).save(CHECK/f'weave{i}.png')
    print(i,b,flush=True)
