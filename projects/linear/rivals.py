"""Two still treatments of the terminal handoff and question setting."""
from projection import *
def question_comparison():
    from PIL import Image
    output=[]
    for j in range(2):
        s=sk.Surface(750,208)
        c=s.getCanvas();c.translate(-585,-428)
        O.opening(c,128)
        output.append(s.makeImageSnapshot().toarray(colorType=sk.ColorType.kBGRA_8888_ColorType))
        O.QW=O.width(O.BEFORE+' '+O.HERE+O.AFTER)
        O.Q0=960-O.QW*.5
        O.H0=O.Q0+O.width(O.BEFORE+' ')+O.LETTER*O.SIZE
        O.H1=O.H0+O.width(O.HERE+O.AFTER)-O.width(O.AFTER)
        O.QX=O.H1+O.width(O.AFTER)*.515
    writepng('question-choice',np.vstack(output))
def route_comparison():
    rows=[]
    for f in (1119,1127,1136,1146):
        for state in (False,True):rows.append((f,lambda c,f,state=state:T.transition(c,f,state)))
    contact(rows,'rail-choice',512,2)
if __name__=='__main__':
    question_comparison();route_comparison()

