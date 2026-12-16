from morph import *
def sheet():
    b=Board(1450,ratio=.67,bg=0x171710)
    c=b.c
    for i in range(12):
        t=i/11.
        x=85.+480.*(i%4)
        y=300.+420.*(i//4)
        letters.open_bowl(c,t,x,y,combine(0x9CC8E2,PAPER,t),1.,319.,412.)
        k=WORD.index('l')
        letters.shoulders(c,'l',A.glyph[k],B.glyph[k],t,x+215.,y,combine(0x9CC8E2,PAPER,t),1.,319.,412.)
        label(c,'%.2f'%t,27,x,y+115.,0x949591)
    b.save('proofs/swatches.png')
if __name__=="__main__":sheet()
