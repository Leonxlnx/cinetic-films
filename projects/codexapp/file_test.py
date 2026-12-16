from revision import *
def compare(scene,f):
    index=int(f//1000.)
    frame=f%1000.
    scene.unit=index
    into_code(scene,frame)
if __name__=='__main__':
    posebook(compare,'crease',[[1000*i+k for k in (728,746,761,786,805,818)]for i in range(3)],width=432)
