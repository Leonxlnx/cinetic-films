"""Static material comparisons, clipping registration and optical contact."""
from machine import *
import boards,opening,answer,wetprint,computer,study,return_to_subject,finale
def choose(n):
    def light(s):
        last=finale.REAR
        finale.REAR=n
        finale.draw(s)
        finale.REAR=last
    return light
if __name__=="__main__":
    ed=boards.Edit(1536,2)
    try:
        cases=[(choose(v),t) for t in (2454.,2486.,2519.) for v in (0.,1.,2.)]
        boards.page(ed,'tear-material',cases,width=522,cols=3)
        print(heartbeat(),flush=True)
        cases=[(opening.draw,149.5),(answer.draw,501.),(wetprint.draw,674.25),(computer.draw,1114.5),(return_to_subject.draw,1906.5),(return_to_subject.draw,2069.)]
        boards.page(ed,'register-b',cases,width=603,cols=2)
    finally:
        ed.close()
