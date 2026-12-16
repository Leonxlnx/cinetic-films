from lens import *
a=Camera()
dest=Image.new("RGB",(1760,1650))
settings=[dict(mode=j,t=1.95+(j*.13),light=.06,pose=.08*j-.15,shift=38 if j<3 else -22) for j in range(6)]
for j,opts in enumerate(settings):
    k=a.expose(**opts)
    im=Image.fromarray(k).convert("RGB")
    im.save('proofs/pearls-%d.jpg'%j,quality=97,subsampling=0)
    # A full native crop, lightly reduced for a side-by-side decision.
    dest.paste(im.crop((402,38,1518,1042)).resize((614,550),Image.Resampling.LANCZOS),(120+j%2*880,j//2*550))
    for pos in [(0,0),(735,0)]:
        dest.paste(im.crop((0,0,144,550)),(pos[0]+j%2*880,pos[1]+j//2*550))
dest.save("proofs/pearls.jpg",quality=95,subsampling=0)
