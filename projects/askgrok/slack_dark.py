"""Dark Slack typography. All in-thread coordinates use two units per CSS px."""
from opening import *
from exposure import *

@dataclass(frozen=True)
class Inline:
    words:object
    name:object
    stamp:object
    badge:float|None
    @property
    def author_box(self):
        return (-2.,-30.,self.words.left-6.,10.)
    @property
    def body_box(self):
        return (self.words.left-9.,-31.,self.words.ink[2]+5.,11.)
    @property
    def combined_box(self):
        return (-3.,-31.,self.words.ink[2]+6.,11.)

@lru_cache(maxsize=32)
def workspace(msg):
    s,n,body=compact_parts(msg)
    badge=None
    if msg.user.app:
        badge=n.ink[2]+11.
        body=left(msg.body,badge+51.+13.,0.,30.)
    return Inline(body,n,s,badge)

def label_dark(pg,block):
    tag=block.select(MENTION_TEXT)
    l,u,r,d=tag.ink
    pg.area(l-4.5,block.baseline-26.2,r-l+9.,36.5,HIGHLIGHT,rad=5.1)
    pg.text(tag,ICE)
    return tag

def who(pg,msg):
    line=workspace(msg)
    pg.text(line.stamp,MEDIUM)
    pg.text(line.name,CHAT)
    if line.badge is not None:
        pg.area(line.badge,-24.3,51.,27.5,0x353639,rad=4.8)
        pg.center('APP',19.7,line.badge+25.5,-10.65,'sender',0xb7b9ba)

def say(pg,msg):
    block=workspace(msg).words
    if msg.body.startswith(MENTION_TEXT):
        label_dark(pg,block)
        sub=msg.body[len(MENTION_TEXT):].lstrip()
        if sub:pg.text(block.select(sub),WHITE)
    else:pg.text(block,WHITE)

def speak(pg,msg):
    who(pg,msg)
    say(pg,msg)

def passage(pg,t,msg,location,draw='both',exposure=.32):
    entry=workspace(msg)
    fn,box={'both':(speak,entry.combined_box),
            'label':(who,entry.author_box),
            'body':(say,entry.body_box)}[draw]
    return travel(pg,t,location,lambda g:fn(g,msg),box,exposure)

def dark_send(pg,width):
    pg.area(0.,0.,width,84.,OUTLINE_DARK,rad=8.,stroke=1.36)
    send_glyph(pg,width-46.,42.,True)
    pg.area(2.,106.,23.4,23.4,0xa0a0a4,rad=5.8,stroke=2.3)
    info=pg.label('Also send to',36.,123.7,20.,'message',0xb7b7ba)
    pg.label('#launch',info.ink[2]+6.,123.7,20.,'sender',0xcfcfd1)

def rule_caret(pg,x,y,amount):
    pg.rule(x,y-26.,x,y+6.,WHITE,1.71,amount,square=True)

def reply_size(item):
    return workspace(item).words.advance+140.

def native_position(item,size):
    """Align the whole working reply to the screen once its UI has fully opened."""
    unit=size/30.
    row=workspace(item)
    width=reply_size(item)
    run=row.words
    center_y=run.anchor()[1]
    return Motion.pinned(960.-.5*width*unit+24.*unit,540.,unit,run.left,center_y)

def reply_start(item):
    row=workspace(item).words
    return row.left-24.,-53.

def in_reply(pg,t,item,pose,caret=1.,exposure=.31):
    # Draw once when all fragments are fully formed and move together.
    run=workspace(item).words
    width=reply_size(item)
    x,y=reply_start(item)
    def draw(plate):
        with plate.group(x,y):dark_send(plate,width)
        say(plate,item)
        rule_caret(plate,run.left+run.advance+2.7,0.,caret)
    travel(pg,t,pose,draw,(x-3.,y-3.,x+width+4.,y+132.),exposure)

def body_pose(item,size):
    row=workspace(item).words
    return Motion.pinned(960.,540.,size/30.,*row.anchor())

def layout_positions():
    for item,size in [(QUERY,79.),(ANSWER,76.),(TASK,70.),(RECEIPT,82.)]:
        b=workspace(item)
        p=native_position(item,size)
        print(item.body,b.words.ink,tuple(np.round(p.map(*reply_start(item)),2)),reply_size(item))
        print('  center line',np.round(p.box(b.words.ink),1),'inline',np.round(b.combined_box,1))
if __name__=='__main__':layout_positions()
