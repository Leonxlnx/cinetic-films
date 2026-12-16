"""Queue-friendly proof of the assembled still designs, using fixed layout witnesses."""
from draw import *
from boards import board
def plates():
    import enamel
    for name in ['cap','ball','rod']:
        enamel.plate(name,3 if name=='ball' else 2)
def concepts():
    import brand
    show(brand.board,'marks.png')
    board('instrument.sample_proof',[175,190,230,301,340,394],'sketch-ui',640,2,1280)
if __name__=='__main__':
    for job in sys.argv[1:]:globals()[job]()
