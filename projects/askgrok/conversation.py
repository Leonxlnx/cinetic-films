"""The Slack thread in the launch story.

Layout units are two times Slack CSS points, as in Slack's official thread artwork.
All names, avatars, times, message bodies and examples belong to this fictional team.
"""
from page import *

MEET='Meet Grok Bot,'
TEAM='your AI teammate in Slack.'
QUESTION='When are we launching?'
DATE='Friday at 10 AM ET.'
NEXT='Then hand off the work.'
REQUEST='Email the waitlist.'
CHECK='Ask me first.'
EMAIL='We launch Friday at 10 AM ET.'
ASK='Send to the waitlist?'
DONE='Sent to the waitlist.'
THREAD='All in one thread.'
NAME='Grok Bot'
BOT=NAME
MENTION_TEXT='@'+BOT
INVOCATION=MENTION_TEXT+' '+QUESTION
INSTRUCTION=MENTION_TEXT+' '+REQUEST+' '+CHECK

@dataclass(frozen=True)
class Member:
    name:str
    initial:str
    bg:int
    fg:int
    app:bool=False

MAYA=Member('Maya','M',0xf3ebe4,0x684528)
ELI=Member('Eli','E',0xe7edf5,0x254967)
ARI=Member('Ari','A',0xe4f0e9,0x205d44)
LAUNCH=Member(BOT,'G',0x1d1c1d,WHITE,True)

@dataclass(frozen=True)
class Message:
    user:Member
    time:str
    body:str

HISTORY=(
    Message(MAYA,'9:05 AM','Thursday?'),
    Message(ELI,'9:06 AM','Friday works better.'),
    Message(MAYA,'9:07 AM','10 AM ET?'),
    Message(ELI,'9:08 AM','Perfect.'),
)
QUERY=Message(ARI,'9:14 AM',INVOCATION)
ANSWER=Message(LAUNCH,'9:14 AM',DATE)
TASK=Message(ARI,'9:15 AM',INSTRUCTION)
PERMISSION=Message(LAUNCH,'9:15 AM',ASK)
RECEIPT=Message(LAUNCH,'9:16 AM',DONE)

def monogram(pg,user,x=0.,y=0.,size=72.):
    if user.app:
        from avatar import mentions_profile
        mentions_profile(pg,x,y,size)
        return
    # The people choose simple initial tiles as their workspace avatars.
    pg.area(x,y,size,size,user.bg,rad=size*.143)
    pg.center(user.initial,size*.55,x+.5*size,y+.5*size,'name',user.fg)

def titlebar(pg,width,channel='launch'):
    pg.area(0,0,width,126,WHITE)
    pg.label('Thread',44,56,31.9,'sender')
    pg.label('#'+channel,44,94,20.,'message',NOTE)
    for s in (-1,1):
        pg.rule(width-72,60+s*11.7,width-48,60-s*11.7,NOTE,3.54)
    pg.rule(0,125,width,125,DIVIDER,2.,square=True)

def reply_count(pg,width,amount,x=23.,y=0.):
    a=pg.label(f'{amount} replies',x,y+8.1,20.,'message',NOTE)
    pg.rule(a.ink[2]+18.,y+1.6,width-6,y+1.6,DIVIDER,2.,square=True)

def heading(pg,msg,x=0.,baseline=0.,show_avatar=True):
    # Message text starts 90 units to the right of a user's image.
    if show_avatar:monogram(pg,msg.user,x-90.,baseline-26.)
    actor=pg.label(msg.user.name,x,baseline,30.7,'sender')
    end=actor.ink[2]
    if msg.user.app:
        at=end+13.
        pg.area(at,baseline-25.,51.,28.,TAG,rad=4.8)
        pg.center('APP',19.7,at+25.5,baseline-11.2,'sender',NOTE)
        end=at+51.
    return pg.label(msg.time,end+11.,baseline,20.,'message',NOTE)

def body(pg,text,x,y,size=30.,tone=INK):
    run=left(text,x,y,size)
    if not text.startswith(MENTION_TEXT):return pg.text(run,tone)
    tag=run.select(MENTION_TEXT)
    l,t,r,d=tag.ink
    pg.area(l-.15*size,y-size*.868,r-l+.30*size,size*1.164,USER,rad=size*.19)
    pg.text(tag,MENTION)
    other=text[len(MENTION_TEXT):].lstrip()
    if other:pg.text(run.select(other),tone)
    return run

def row(pg,msg,x=113.,y=0.,limit=None,show_avatar=True):
    heading(pg,msg,x,y+26.,show_avatar)
    lines=paragraph(msg.body,limit,30.) if limit else [msg.body]
    last=None
    for i,chunk in enumerate(lines):
        last=body(pg,chunk,x,y+70.+i*44.)
    return last

def send_glyph(pg,x,y,active=True):
    path=sk.Path()
    path.moveTo(-11.25,-9.38)
    path.cubicTo(-11.25,-11.7,-9.48,-12.67,-7.59,-11.65)
    path.lineTo(10.47,-2.14)
    path.cubicTo(12.32,-1.15,12.32,1.15,10.47,2.14)
    path.lineTo(-7.59,11.65)
    path.cubicTo(-9.48,12.67,-11.25,11.7,-11.25,9.38)
    path.lineTo(-11.25,3.15)
    path.quadTo(-11.25,2.,-9.47,1.95)
    path.lineTo(1.71,.7)
    path.quadTo(3.1,0.,1.71,-.7)
    path.lineTo(-9.47,-1.95)
    path.quadTo(-11.25,-2.,-11.25,-3.15)
    path.close()
    with pg.group(x,y):pg.path(path,SLACK if active else OUTLINE)

def composer(pg,text,width,*,focus=1.,caret=1.,also=True):
    pg.area(0.,0.,width,84.,WHITE,rad=8.)
    pg.area(0.,0.,width,84.,blend(TAG,OUTLINE,focus),rad=8.,stroke=2.)
    if text:
        run=body(pg,text,24.,53.,30.)
        cursor=run.left+run.advance+2.6
    else:
        pg.label('Reply…',24.,53.,30.,'message',0x909090)
        cursor=24.
    if caret>0.:
        pg.rule(cursor,27.,cursor,59.,INK,2.08,caret,square=True)
    send_glyph(pg,width-46.,42.,bool(text))
    if also:
        pg.area(2.,106.,23.4,23.4,INK,rad=5.8,stroke=2.3)
        info=pg.label('Also send to',36.,123.7,20.,'message',INK)
        pg.label('#launch',info.ink[2]+6.,123.7,20.,'sender',INK)
    return cursor

def reply_width(text,pad=132.):
    return line(text,'message').width(30.)+pad

def choice_width(label):
    return max(84.,line(label,'sender').width(28.)+38.)

CHOICES=('Allow once','Deny','View details')
def actions_size():
    return sum(map(choice_width,CHOICES))+32.
def action(pg,label,x,y,hover=0.,down=0.):
    fill,stroke,hover_color={
        'Allow once':(SLACK,CONFIRM_EDGE,0xf2fbf8),
        'Deny':(DECLINE,DECLINE_EDGE,0xfff6f9),
        'View details':(INK,OUTLINE,0xf6f6f6),
    }[label]
    w=choice_width(label)
    top=blend(blend(WHITE,hover_color,hover),fill,.14*down)
    edge=blend(stroke,fill,.72*hover+.28*down)
    pg.area(x,y,w,56.,top,rad=8.)
    pg.area(x,y,w,56.,edge,rad=8.,stroke=2.06)
    pg.center(label,28.,x+w*.5,y+28.6,'sender',fill)
    return w

def actions(pg,x=0.,y=0.,hover=0.,down=0.):
    u=x
    for i,label in enumerate(CHOICES):
        u+=action(pg,label,u,y,hover if i==0 else 0.,down if i==0 else 0.)+16.
    return u-16.

def approval(pg,x,y,hover=0.,down=0.,full=True):
    heading(pg,PERMISSION,x,y+26.)
    body(pg,ASK,x,y+70.)
    if full:
        pg.rule(x+3.,y+97.,x+3.,y+169.,DIVIDER,6.)
        pg.label('Launch update',x+26.,y+123.,28.,'sender')
        pg.label(EMAIL,x+26.,y+163.,28.,'message')
    return actions(pg,x,y+(201. if full else 97.),hover,down)

def pointer(pg,x,y,size,pressed=0.):
    # The arrow's hot spot is its upper left corner. It belongs to the user.
    arrow=contour([(0.,0.),(0.,28.),(7.5,21.),(13.45,34.87),(19.21,32.43),
                   (13.48,19.09),(23.16,19.09)])
    with pg.group(x,y,size*(1.-.06*pressed)):
        pg.path(arrow,WHITE,stroke=3.5,square=True)
        pg.path(arrow,BLACK)
