from opening import *

def compare():
    c=Canvas(1920)
    a=Spectrum(c)
    picks=(301,309,327,330,333,338)
    made=[]
    # Shared favorite and two aperture studies only, not a continuous sequence.
    for recipe in (5,6,7):
        row=[]
        for t in picks:
            c.start(t)
            request(c,a,t,recipe)
            row.append(c.image())
        guard.budget(ROOT,10)
        made.extend(row)
    board(made,'dock-choice.jpg',6,326)
    c.gpu()
    c.release()
    size()
if __name__=='__main__':compare()

