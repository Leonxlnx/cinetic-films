"""Intake, Triage Intelligence, the issue's linked route replay, and the properties panel."""
from inkline import *
from icons import *
import bay
KEY='MAP-418'
TITLE='Harbor stop missing'
W=584
PROJECT='Route replay'

def tabs(c,x,y,width=1335,sel='Triage'):
    with save(c,x,y):
        box(c,0,0,width,42,'131418',12)
        box(c,.25,0,width-.5,42,grad(0,0,width,42,['63656F','34373D']),12,.8,.69)
        for i,colr in enumerate(['F16F65','F1C05D','76BF64']):
            circ(c,21+i*16.85,19,5.51,colr)
            circ(c,21+i*16.85,19,5.49,'000000',.2,.46)
        control(c,'sidebar',81,19,15,'A4A7B2')
        chevron(c,109,19,11,180,'9597A2');chevron(c,131,19,11,0,'4B4D57')
        box(c,151,5,186,27,'24252A',6.5)
        if sel=='Triage':
            triage_symbol(c,168,18.6)
            txt(c,'Maps',182,18,12.4,INK,490)
            chevron(c,221,18,9,0,GREY)
            txt(c,'Triage',230,18,12.4,INK,490)
        else:
            status(c,168,18.6,'In Progress')
            txt(c,KEY,182,18,12.4,INK,490)
        plus(c,354,18,4.55,'90939D')
def issue_list(c,amount=1,selected=1,show_header=True,width=358,active=1):
    if show_header:tabs(c,0,-38)
    box(c,0,0,width,731,'18191C',10)
    box(c,0,0,width,731,grad(0,0,0,711,['35373E','212329']),10,1,.75)
    team(c,26,24)
    txt(c,'Triage',40,23.5,14.2,WHITE,565,k=-.023)
    star(c,92,24,5.92)
    person(c,width-105,24,'Zoe',7.9,online=1)
    box(c,width-87,13.2,28,21.6,'3C3D46',4,.94,.88,d=(2,2))
    control(c,'filter',width-73,24,13.8)
    caret_button(c,width-52,24)
    separator(c,.4,48,width-.76)
    # First incoming row has independent contact and hover states.
    titles=[(TITLE,418,'Mia','Just now'),('Station search on mobile',416,'Eli','6m ago'),('Missing bike routes',414,'Pia','17m ago'),('Update district labels',413,'Tom','30m ago'),('Map scale on tablets',409,'Leo','1h ago'),('Sync saved routes',405,'Ian','2h ago'),('Follow the night bus',398,'Tom','4h ago'),('Accessible exits',389,'Kai','7h ago'),('Ferry icons',384,'Zoe','1d ago'),('Size of stop markers',369,'Mia','2d ago'),('Route history',365,'Ian','3d ago')]
    with save(c):
        clip(c,1,48,width-2,663)
        for i,(name,ident,author,time) in reversed(list(enumerate(titles))):
            y=48+63*i-(1-amount)*63
            m=amount if i==0 else 1
            focus=selected*m if i==0 else 0
            bright=1 if not i else 1-active*.49
            if focus:
                box(c,4.4,y+2.6,width-8.8,58.4,grad(4,y,width,y+20,['2D2F39','292B33']),6.75,focus)
                box(c,4.4,y+2.6,width-8.8,58.4,'4D505F',6.75,focus*.39,.79)
            txt(c,name,19,y+20.4,13.25,WHITE,522,m*bright,k=-.008)
            txt(c,'MAP-'+str(ident),width-19,y+20.4,12.4,'9699A4',435,m*bright,1)
            person(c,25.9,y+44.5,author,6.52,m*bright)
            txt(c,author.lower(),38,y+44,12.6,'AAAEB8',470,m*bright)
            txt(c,time,width-19,y+44,12.16,'9396A0',410,m*bright,1)
            separator(c,1.1,y+63,width-2.2,'2A2B31',m*bright*(1-focus*.6))
def issue_header(c,state='Triage',amplitude=1,branch_over=0):
    box(c,-52,-68,W+104,48,'111114')
    separator(c,-52,-20,W+104,'25262B')
    team(c,-28,-44)
    txt(c,'Maps',-14,-44,13,INK,492)
    chevron(c,28,-44,10)
    status(c,48,-44,state,15)
    txt(c,KEY,61,-44,13.2,'DDDEE3',500)
    star(c,140,-44,6.6)
    dots(c,166,-44,'90929B')
    control(c,'link',W-38,-44)
    if branch_over:box(c,W-20,-56,24,24,'28292F',5,branch_over)
    branch(c,W-8,-44,blend(GREY,WHITE,branch_over))
    control(c,'sidebar',W+25,-44,16,'A5A9B2')
def assignee(c,x,y,selected=0,a=1,name='Kai',dashed=1,accepted=0):
    width=tw(name.lower(),13.2,465)+31.5+accepted*12
    if selected:box(c,x,y-12.65,width,25.3,'333744',4.5,a*selected)
    if dashed:box(c,x,y-12.65,width,25.3,'545D72',4.5,a*dashed,.9,d=(3.,1.97))
    person(c,x+12.4,y,name,7.53,a)
    txt(c,name.lower(),x+24.5,y,13.2,INK,465,a)
    if accepted:tick(c,x+width-7.5,y,11.44,GREY,a,1.52,accepted)
    return width
def icontext(c,x,y,title,icon='train',color=CORAL,accepted=1,a=1,dash=0):
    w=tw(title,13.2,470)+46.3
    if dash:box(c,x,y-12.65,w-14,25.3,'50596C',4.5,dash*a,.94,d=(3.,2.))
    if icon=='dot':circ(c,x+11,y,5.05,color,a)
    else:control(c,icon,x+11,y,15,color,a)
    txt(c,title,x+23,y,13.2,blend(INK,'A5A7B0',accepted),470,a)
    if accepted>0:tick(c,x+w-9,y,11.4,GREY,a,1.56,accepted)
    return w
def intelligence(c,progress=1,hover=0,accepted=0,spin=0,show_agent=True,project=1,bug=1):
    with save(c,0,49):
        box(c,0,0,W,113,'18191D',5.38)
        box(c,0,0,W,113,'31333C',5.38,1,.85)
        if spin:
            glow(c,22,22,32,'B4BCFF',.17*(1-progress))
        with save(c,22,22,1,spin):
            control(c,'intelligence',0,0,15.7,'ECEEF5')
        txt(c,'Triage Intelligence',37.5,21.7,13.2,'D4D5DC',527)
        dots(c,W-24,22)
        p=sm(progress,.0,.38);q=sm(progress,.23,.7);r=sm(progress,.51,1)
        txt(c,'Suggestions',14,56,13.13,'AAACB4',441,p)
        if show_agent:assignee(c,105,56+5*(1-p),hover,p,dashed=1-accepted,accepted=accepted)
        icontext(c,176+accepted*7,56+6*(1-q),PROJECT,'train','F49889',project,q,1-project)
        icontext(c,319+accepted*7,56+6*(1-r),'Bug','dot','EE6667',bug,r,1-bug)
        txt(c,'Related to',14,87,13.13,'AAACB4',441,q)
        status(c,117,87,'Done',16,r)
        txt(c,'MAP-397',132,87,13.25,'A6A9B3',445,r)
        txt(c,'New stops on Line 2',198,87,13.25,INK,462,r)
def suggestion(c,p=1,hover=0,press=0):
    """Assignee explanation and confirmation. Origin is the top left of the popover."""
    if p<=0:return
    with save(c,0,-5*(1-p),.968+.032*p):
        with layer(c,p):
            elevated(c,0,0,316,233,6.9,'1E1F22',lift=.87)
            person(c,25,24,'Kai',9.28)
            txt(c,'kai',40,24,13.4,WHITE,525)
            separator(c,15,46,286,'373941')
            txt(c,'Why this assignee was suggested',15,66,13.06,'EEEFF4',532)
            circ(c,20,91,1.9,'8C8E97')
            txt(c,'Built the Line 2 replay.',30,91,13.45,'B3B5BF',450)
            circ(c,20,112,1.9,'8C8E97')
            txt(c,'Maintains the stop list.',30,112,13.45,'B3B5BF',450)
            separator(c,15,132,286,'373941')
            txt(c,'Alternatives',15,151,13.08,INK,510)
            assignee(c,15,176,name='Eli',a=.88)
            with save(c,141,209,1-press*.025):
                box(c,-126,-14,252,28,blend('2C3038','414859',hover),4.6)
                box(c,-126,-14,252,28,blend('474C57','6C7893',hover),4.6,.93,.7)
                tick(c,-57.5,0,11.95,blend(GREY,WHITE,hover),w=1.6)
                txt(c,'Accept suggestion',13,0,13.05,INK,500,align=.5)
            control(c,'dislike',286,209,15)
def media(c,x,y,w,height,t,distance,stops=0,framing=1,alpha=1,arrive=0,halo=0):
    if alpha<=0:return
    with save(c,x,y):
        with layer(c,alpha):
            clip(c,0,0,w,height,7)
            c.translate(w*.5,height*.5+4)
            c.scale(w/671*framing,w/671*framing)
            bay.mapview(c,t,stops,distance,arrive,halo,0)
    box(c,x,y,w,height,'A9BAE2',7,alpha*.19,.75)
def issue(c,ti=0,explain=0,hover=0,press=0,accepted=0,btn=0,state='Triage',train=-180,t=0,show_media=True,branchover=0,
          spin=0,agent=True,propbug=1,propprj=1,poster=False,desc=True,header=True):
    box(c,-52,-68,W+104,850,BG)
    if header:issue_header(c,state,branch_over=branchover)
    txt(c,TITLE,0,14,24.4,'FAFAFC',582,k=-.035)
    if ti:
        with save(c,0,6*(1-ti)):
            with layer(c,sm(ti,0,.4)):
                intelligence(c,ti,hover,accepted,spin,agent,propprj,propbug)
    y=61+131*out(ti,0,.55)
    if desc:
        txt(c,'Line 2 goes straight from West End to Pier 8.',0,y,15.5,'DCDFE6',434,k=-.007)
    if show_media:
        media(c,0,y+29,W,292,t,train,0)
    separator(c,0,y+355,W,'25262B')
    txt(c,'Activity',0,y+381,14.15,'D4D7DC',525)
    person(c,9,y+416,'Mia',9)
    txt(c,'mia',26,y+416,13.1,'C4C6CA',524)
    txt(c,'created the issue',55,y+416,13,'92939D',442)
    if explain:
        with save(c,105,128):
            suggestion(c,explain,btn,press)
def props(c,state='Triage',agent=1,bug=1,project=1,assgncycle=0,hover=0,startpriority=0):
    box(c,0,-68,298,882,'121315')
    line(c,0,-68,0,814,'292A2E',.78)
    txt(c,'Properties',19,-42,13.35,'D9DAE1',530)
    plus(c,247,-42,4.7);dots(c,272,-42)
    for i,(ystep,n) in enumerate([(0,state),(32,'High' if startpriority else 'No priority'),(64,'kai' if agent else 'Unassigned')]):
        if not i:status(c,28,ystep,state,16)
        elif i==1:priority(c,28,ystep,3 if startpriority else 0,GREY)
        else:
            if agent:person(c,28,ystep,'Kai',8,agent)
            else:control(c,'user',28,ystep,16,SUB)
        txt(c,n,44,ystep,13.2,'D4D5DD' if i!=1 or startpriority else SUB,455)
    separator(c,20,92,258,'292A2F')
    txt(c,'Labels',20,116,12.6,'A3A6B0',485)
    plus(c,266,116,4.5)
    chip(c,20,147,a=bug)
    separator(c,20,176,258,'292A2F')
    txt(c,'Project',20,202,12.6,'A3A6B0',485)
    control(c,'train',28,232,15.5,'F49889',project)
    txt(c,PROJECT,44,232,13.2,'E1E3EA',479,project)
    separator(c,20,260,258,'292A2F')
    txt(c,'Cycle',20,286,12.6,'A3A6B0',485)
    box(c,12,302,229,28,'292A31',5,hover)
    cycle(c,28,316,16,blend(SUB,VIOLET,assgncycle))
    txt(c,'Add to cycle' if not assgncycle else 'Cycle 19',44,316,13.2,blend(GREY,INK,assgncycle),463)
    separator(c,20,344,258,'292A2F')
    txt(c,'Subscribers',20,370,12.6,'A3A6B0',485)
    person(c,29,400,'Mia',9);person(c,54,400,'Kai',9,agent)
    circ(c,79,400,9,'383A43',1,.84);plus(c,79,400,4)

def workspace(c,pstate='Triage',cursorpos=None,click=0,show_list=True,selected=1,amount=1,active=1,show_props=True,**kw):
    if show_list:
        with save(c,-410,-68):issue_list(c,amount,selected,active=active)
    issue(c,state=pstate,**kw)
    if show_props:
        with save(c,W+52,0):props(c,state=pstate,agent=kw.get('accepted',0),bug=kw.get('propbug',0),project=kw.get('propprj',0))
    if cursorpos:cursor(c,*cursorpos,21.3,click)

