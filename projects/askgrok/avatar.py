"""An original workspace picture for the team's named Bot.

Grok Bot supports an uploaded picture. The mark is the same licensed @ as the
mention. Match the size and corner radius of the Bot profiles in Grok's Slack demo.
This is never presented as the official product logo.
"""
from page import *

BLUE=0x3c82f6
TINT=blend(WHITE,BLUE,.14)

def mentions_profile(g,x,y,w,choice=1):
    face,fore,back,ratio,radius=[
        ('sender',BLUE,TINT,.695,.25),
        ('message',WHITE,0x151515,.677,.25),
        ('weight',0x1d1c1d,0xe9ebee,.666,.25),
        ('sender',WHITE,BLUE,.696,.25),
        ('name',WHITE,0x141416,.686,.25),
        ('sender',0x1264a3,0xe7eff6,.716,.25),
    ][choice]
    q=words('@',100.,0.,0.,face)
    scale=w*ratio/(q.ink[3]-q.ink[1])
    g.area(x,y,w,w,back,rad=radius*w)
    g.center('@',100.*scale,x+w*.5,y+w*.5,face,fore)

def render(pg,k):
    from conversation import heading,approval
    from approval_scene import CARD
    pg.clear(WHITE)
    with pg.group(CARD.x,CARD.y,CARD.k):
        approval(pg,0.,0.)
        pg.area(-92.,-1.,76.,74.,WHITE)
        mentions_profile(pg,-90.,0.,72.,k)

def test():
    from storyboard import sheet
    sheet('proof/avatars.jpg',render,[str(i) for i in range(6)],2,547)
if __name__=='__main__':test()
