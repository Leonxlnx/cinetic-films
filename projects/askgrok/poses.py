from live import *
from storyboard import sheet
from page import guard,keep,P
def stages(name,stamps,w=460):
    def proof(pg,k):
        draw(pg.canvas,stamps[k])
    sheet('proof/'+name+'.jpg',proof,['%.2f'%(z/60.) for z in stamps],3,w)
def keyset():
    stages('opening-c',[23.,109.,187.,251.,295.,343.,397.,422.,445.,463.,481.,499.,527.,566.,608.])
def cautions():
    stages('opening-d',[77.,216.,231.,408.,417.,433.,468.,470.,487.,504.,518.,556.,578.,601.,659.])
if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
