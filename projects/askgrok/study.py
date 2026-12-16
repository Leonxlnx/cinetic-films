"""Independent still comparisons for private art direction, never a sequence export."""
from storyboard import sheet
from invocation import *

def compare(title,fn,stamps,w=550,columns=3,*,stretch=1.):
    def proof(pg,k):
        pg.clear(BLACK)
        fn(pg,float(stamps[k]))
    sheet('proof/'+title+'.jpg',proof,['%.2f'%(z/60.) for z in stamps],columns,w)

def crossing():
    compare('mention-shutter',opening_master,[424,449,462,469,473,477,489,510,559,599,651,696],470)

def first_line():
    compare('overture',opening_master,[0,39,83,84,108,146,209,230,241,277,327,379],436)

def safety():
    compare('mention-safety',opening_master,[411,430,440,458,466,471,475,481,500,518,574,662],465)

def answer():
    from resolution import first_turn,check
    check()
    compare('answer-merge',first_turn,[664,718,742,753,770,782,807,849,873,923,973,994],488)

def task():
    from handoff import second_turn,check_handoff
    check_handoff()
    compare('new-action',second_turn,[1039,1129,1183,1244,1282,1342,1406,1466,1480,1498,1543,1641],474)

def permit():
    from approval_scene import approved_turn,approval_check
    approval_check()
    compare('permission',approved_turn,[1670,1687.5,1693,1723,1799,1862,1881,1928,1962,1997,2034,2045],497)

def conclude():
    from close import frame,close_checks
    close_checks()
    compare('conclusion',frame,[2122,2183,2212,2249,2289,2325,2393,2446,2477,2502,2531,2592],489)

def small():
    from close import frame
    compare('phone-open',frame,[0,43,76,108,149,208,244,298,335,392,455,474,486,552,631],390)
    compare('phone-proof',frame,[704,751,783,816,853,888,1006,1125,1397,1535,1756,2001,2118,2262,2650],390)

def still(fn,stamp,path=None,w=1920):
    page=Page(rate=w/1920.,back=BLACK)
    fn(page,float(stamp))
    keep(path or 'proof/f%d.jpg'%int(stamp),page)

if __name__=='__main__':
    guard.budget(P,10)
    for act in sys.argv[1:]:globals()[act]()
