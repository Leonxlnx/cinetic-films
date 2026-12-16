from enigma import make
from screen import proof
from record import *
from render import paint_frame
def map_test(c,t):
    with local(c):
        mount(c,(640,360,1.502,0,0,0,960,540))
        x,y,w,h=window(c,'notes',0,48,1,0,split='matched',translated=True)
        with region(c,x,y,w,h):journal_page(c,w,h,t)
def run():
    make(alt=True)
    proof('compare:map_test',[0,.4,.7,1],656,2,'note-A',1280,True)
    proof('pair',[1829,1830,1937,2050],544,2,'register-B',1920,True)
    proof('lookup',[1056,1126,1263,1290,1298,1354],560,2,'reading-A',1440,True)
    proof('lift',[318,323,328,333,337,341,345,351,365,376,380,383]+list(range(385,409))+[410,413,420,436,437,438,439,447],324,4,'air-A',608)
    proof('opening',[81,88,91,93,95,98,105,109,110,197,211,217,218,241,266,297],332,4,'opening-B',640)
if __name__=='__main__':run()

