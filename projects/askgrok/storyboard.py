"""Static editorial proposals. No moving image is produced by these drawings."""
from conversation import *

def caption(pg,text,*,dark=True,size=86.,face='reader'):
    pg.clear(BLACK if dark else WHITE)
    return pg.center(text,size,960.,534.,face,WHITE if dark else BLACK)

def reply(pg,text,unit=2.42,also=True,caret=1.):
    w=min(742.,max(588.,reply_width(text)))
    with pg.group(960.-w*unit*.5,540.-42.*unit,unit):
        composer(pg,text,w,also=also,caret=caret)

def reply_closeup(pg,msg,unit=2.72):
    run=left(msg.body,0.,70.,30.)
    center,cy=run.anchor()
    u=960.-unit*center
    with pg.group(u,540.-unit*cy,unit):
        row(pg,msg,0.,0.)

def thread(pg,advance=0.):
    w=635.
    unit=1.627
    offset=(1920.-unit*w)*.5
    with pg.group(offset,32.,unit):
        titlebar(pg,w)
        with pg.clip(0.,126.,w,532.):
            for i,msg in enumerate(HISTORY):
                y=158.+106.*i+(38. if i else 0.)-advance
                row(pg,msg,113.,y)
            reply_count(pg,w,3,y=268.-advance)
            with pg.group(24.,631.-advance):composer(pg,'',w-50.,caret=0.)
        pg.rule(0.,0.,0.,640.,DIVIDER,1.3,square=True)
        pg.rule(w,0.,w,640.,DIVIDER,1.3,square=True)

def board_image(pg,k):
    if k==0:caption(pg,MEET,size=90.)
    if k==1:caption(pg,TEAM,size=85.)
    if k==2:thread(pg)
    if k==3:reply_closeup(pg,HISTORY[1],unit=2.95)
    if k==4:reply(pg,INVOCATION,2.38)
    if k==5:
        scale=2.27
        with pg.group(397.,263.,scale):
            row(pg,QUERY,0.,0.)
            row(pg,ANSWER,0.,125.)
    if k==6:caption(pg,DATE,size=88.,face='message')
    if k==7:caption(pg,NEXT)
    if k==8:reply(pg,INSTRUCTION,2.11)
    if k==9:
        # Preserve the optical position of the final time as launch copy enters.
        caption(pg,EMAIL,dark=False,size=88.,face='message')
    if k==10:
        scale=2.29
        w=actions_size()
        with pg.group(960.-(w-83.)*scale*.5,540.-125.*scale,scale):
            approval(pg,0.,0.)
    if k==11:
        scale=3.35
        with pg.group(960.-actions_size()*scale*.5,540.-28.*scale,scale):
            actions(pg,hover=1.)
            pointer(pg,choice_width('Allow once')-32.,38.,1.40)
    if k==12:reply_closeup(pg,RECEIPT)
    if k==13:caption(pg,THREAD)
    if k==14:caption(pg,NAME,size=107.,face='name')

TIMES=['00.8','03.0','04.7','06.2','10.9','14.2','16.7','19.8','23.3','26.2','30.1','33.3','36.7','40.2','44.0']
def sheet(path='proof/opening-draft.png',fn=board_image,codes=TIMES,cols=3,logical=528):
    gap=9
    meter=28
    w=logical
    h=round(logical*9./16.)
    rows=math.ceil(len(codes)/cols)
    size=logical/1920.
    board=Page(gap+cols*(w+gap),gap+rows*(h+meter+gap),back=0x303134)
    for k,t in enumerate(codes):
        x=gap+(w+gap)*(k%cols)
        y=gap+(h+gap+meter)*(k//cols)
        with board.clip(x,y,w,h):
            board.area(x,y,w,h,WHITE)
            mini=Page(rate=size*2.,back=WHITE)
            fn(mini,k)
            rgb=cv2.resize(mini.ready(),(w,h),interpolation=cv2.INTER_AREA)
            board.paste(np.ascontiguousarray(rgb),x,y)
        board.label(str(t)+'s',x+2.,y+h+18.5,13.2,'name',0xd6d8d9)
    keep(path,board)
if __name__=='__main__':
    guard.budget(P,10)
    sheet()
