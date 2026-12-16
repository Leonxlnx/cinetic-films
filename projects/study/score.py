"""The cut starts with a question. The complete triad waits for the 5."""
from tones import *
from conversation import AT,CHOOSE,INPUTS,SEND,GUIDE1,GUIDE2
from order import DROP,RULING,SLIT
from mint import FORM,SPIN_A,SPIN_B
from squares import FOLD
from recall import K0,K1,K2,K3,ENTER,BOARD
from edge import KEYS,CONFIRM
from openbook import SEND as SUBMIT
class Studio(Desk):
    def key(self,t,which,level,rate,pan,name):
        take={'click_001':(.096,.00093),'click_004':(.0099,.00032),
              'select_002':(.0429,.0022),'switch_002':(.215,.00143),'tick_002':(.0231,.00059)}
        end,accent=take[which]
        self.place(t,name,'ui/'+which,0.,end,accent,level,rate,pan,passband=(114.,10991.),taper=(.00014,min(.019,end*.27)))
    def tap(self,t,level,rate,pan,name):
        self.place(t,name,'chalk',.011,.133,.031,level,rate,pan,passband=(141.,13500.),taper=(.004,.021))
    def write(self,marks,title,level,where=(-.23,.37),emphasis=(),bed=0.):
        for j,(f,key) in enumerate(marks):
            if key==' ' and key not in emphasis:continue
            u=j/max(1.,len(marks)-1)
            part=key in emphasis
            if (not part) and len(marks)>17 and j%5 in (1,3):continue
            rate=(.892,.771,1.116,1.042,.903,1.229,.956)[j%7]
            rel=(0.,-2.,1.4,-1.7,-.9,.45,-2.2)[j%7]
            self.key(f/FPS,'click_001' if part or j%3==0 else 'click_004',
                     level+rel+(4.5 if part else bed),rate,where[0]+u*(where[1]-where[0]),
                     title+' '+repr(key.rstrip() or 'space'))
    def release(self,t,name,level,rate,pan):
        self.place(t,name,'block',.129,.358,.162,level,rate,pan,taper=(.01,.108))
    def swipe(self,t,name,level,rate,pan,back=False):
        self.place(t,name,'tilt',2.722,3.396,3.048,level,rate,pan,taper=(.151,.13),reverse=back)
    def ask(self):
        self.place(.166,'Read the engraving','glide',.669,1.543,1.117,-32.65,1.456,.06,passband=(127.,8600.),taper=(.119,.197),reverse=True)
        self.tap(.446,-31.5,1.074,-.25,'First word')
        self.note(.698,3,'Three units across',-29.72,.19)
        self.note(.707,3,'Three across, octave',-36.5,.117,2)
        self.tap(.801,-31.1,1.185,-.27,'Second word')
        self.note(.959,4,'Four units up',-28.76,.35)
        self.note(.969,4,'Four up, octave',-37.1,.29,2)
        self.place(2.824,'Along the empty side','chalk',.426,1.918,1.478,-35.8,1.73,.11,taper=(.27,.094))
        self.swipe(3.012,'Through the counter',-35.23,1.448,-.027,True)
        self.release(3.,'The dot inverts',-29.5,1.211,.0)
        self.key(3.39,'select_002',-33.,1.09,-.09,'Vertical stroke')
        self.write(list(zip(AT,'@study')),'Enter',-32.5,(-.13,-.023),('@','y'))
        self.tap(4.086,-33.4,1.62,-.18,'Suggestion')
        self.key(CHOOSE/FPS,'select_002',-26.55,.781,.216,'Choose Study')
        self.release(CHOOSE/FPS,'Press',-33.5,1.83,.21)
        self.swipe(5.356,'Into the composer',-37.3,1.949,.03)
        self.note(5.519,4,'Study is active',-33.,-.21,2)
        self.write(INPUTS,'Prompt',-37.6,(.032,.43),('3','4','?'),-.65)
        self.swipe(8.164,'Pull back',-38.,1.46,.17,True)
        self.key(SEND/FPS,'click_001',-28.25,1.31,.543,'Send question')
        self.release(SEND/FPS,'Send arrow',-32.4,1.47,.5)
        self.place(9.017,'First turn','chalk',.637,1.7,1.471,-36.8,1.54,.21,taper=(.18,.05),reverse=True)
        self.tap(GUIDE1[0][0]/FPS,-31.,.842,-.38,'Fit')
        self.tap(GUIDE2[0][0]/FPS,-33.,1.027,-.38,'How much')
        self.place(10.285,'Left','chalk',2.12,2.426,2.277,-33.3,1.349,.17,taper=(.037,.08))
        self.swipe(12.273,'Move into the dimensions',-33.8,1.1,.051,True)
        self.release(12.503,'Set the frame',-29.6,.849,.09)
    def copies(self):
        self.release(DROP,'Tip the sevens',-29.4,.631,.19)
        self.tap(SLIT+.055,-30.,.794,.0,'Cross turns')
        for j,clock in enumerate(RULING):
            self.key(clock,'tick_002',-37.+.37*j,.82+.045*j,.071*(j-3),'Ruling '+str(j+1))
        self.place(13.396,'Draw the grid','glide',1.112,1.977,1.472,-34.9,1.284,.093,passband=(202.,5571.),taper=(.24,.207))
        self.release(13.659,'Seventh mark',-33.,1.473,-.13)
        self.place(14.019,'Open the face','chalk',.352,1.474,.921,-31.2,1.917,-.19,taper=(.126,.187))
        self.note(14.191,3,'Foot',-30.5,-.17)
        self.note(14.329,4,'Upright',-30.,.24)
        self.tap(14.503,-32.8,1.434,-.03,'Question returns')
        self.place(15.45,'Lift one copy','glide',.741,1.742,1.316,-33.4,1.175,-.27,taper=(.14,.28),reverse=True)
        self.swipe(15.612,'Half turn',-32.8,1.055,-.171)
        self.release(SPIN_A[1],'First pair lands',-27.51,.79,-.245)
        self.note(SPIN_A[1]+.005,3,'Third harmonic at rest',-28.,-.193)
        self.place(16.644,'Lift a pair','glide',3.3,4.646,3.882,-33.43,1.246,.065,taper=(.169,.264))
        self.swipe(16.918,'Quarter turn',-34.,.927,.198,True)
        self.release(SPIN_B[1],'Second pair lands',-26.26,.692,.26)
        self.note(SPIN_B[1]+.005,4,'Fourth harmonic at rest',-27.,.203)
        self.tap(17.484,-31.3,.954,-.192,'Three by three')
        self.tap(17.597,-32.,1.317,.183,'Four by four')
        for k,(start,duration,lag) in enumerate(FOLD):
            turns=5+2*k
            pan=(-.287,.218)[k]
            for j in range(turns):
                time=start+.5*duration+lag*j+.013*j*.5
                self.key(time,'click_001',-35.3-(j%2),(.892,.979,1.103,.943,1.173,.852,.91)[j],pan,'Half-turn '+str(k+3)+' row '+str(j+1))
            self.note(start+duration+lag*(turns-1)+.013*(k+2),k+3,('Nine','Sixteen')[k],-31.,pan,2)
        self.place(19.412,'Unthread the corners','glide',.59,1.77,1.192,-33.2,1.62,-.192,passband=(76.,6273.),taper=(.134,.197),reverse=True)
        self.swipe(19.473,'Change type weight',-34.,1.35,.17)
        self.tap(19.812,-30.7,.825,.0,'Addition')
        self.write(K0,'Reply',-32.5,(.409,.34),('=',))
        self.release(ENTER/FPS,'Return',-29.5,1.12,-.14)
        self.swipe(21.398,'Answer leaves',-38.,1.667,.234,True)
        self.tap(K1[0][0]/FPS,-32.7,.873,-.163,'Can you')
        self.place(K2[0][0]/FPS,'One square','chalk',1.795,2.046,1.928,-31.,1.065,-.14,taper=(.031,.066))
        self.key(K3[0][0]/FPS,'click_004',-31.,1.233,.25,'Instead')
        self.swipe(23.392,'Keep the thought',-34.5,1.437,.25)
        self.place(23.666,'One last square','glide',1.173,1.912,1.66,-35.3,1.423,.38,taper=(.18,.094))
        self.release(23.812,'Register',-30.4,.931,.18)
    def central(self):
        super().central()
        for j in range(5):
            axle=ASSEMBLY+INK_TURN+j*INK_LAG+.5*INK_LENGTH
            self.key(axle,'tick_002',-37.84+.51*j,.813+.114*j,-.226,'Axle '+str(j+1))
    def response(self):
        self.place(36.643,'Separate the edge','glide',.654,1.348,.908,-32.5,1.073,.08,taper=(.14,.115))
        self.note(36.663,3,'Base leaves',-32.2,-.282)
        self.note(36.788,4,'Upright leaves',-31.4,.327)
        self.swipe(36.91,'The weight of a sentence',-36.43,.915,-.086)
        self.tap(37.317,-33.9,1.064,-.05,'Back at the keyboard')
        self.write(KEYS[:-2],'Answer',-34.5,(.13,.37),('T',))
        self.place(38.211,'Ink rolls off','chalk',1.347,1.754,1.54,-31.5,1.356,.38,taper=(.066,.058),reverse=True)
        self.release(CONFIRM,'Length becomes text',-29.74,.789,.326)
        self.note(CONFIRM+.006,5,'Found',-26.4,.04)
        self.note(CONFIRM+.014,5,'Overtone',-34.,-.21,2)
        self.key(KEYS[-1][0]/FPS,'click_004',-29.9,.821,.451,'Period')
        self.release(SUBMIT,'Last return',-32.,1.134,.211)
        # Pin the first audible grain of the reversed stroke to the key
        # release. The wood lands first. The same breath lifts the words.
        self.place(SUBMIT+493/RATE,'Sent','chalk',.541,1.803,1.54138,-38.5,1.932,.31,taper=(.18,.11),reverse=True)
        self.swipe(40.248,'The leaf opens',-34.32,.81,-.19,True)
        self.note(40.596,3,'Book',-34.34,-.21,2)
        self.note(40.804,4,'Page',-34.9,.15,2)
        self.place(41.075,'Turn a page','glide',.47,1.811,1.02,-40.,1.413,.134,passband=(235.,4856.),taper=(.213,.344))
        self.note(41.281,5,'ChatGPT',-34.55,.03,2)
        self.place(41.283,'Low fifth','bar',0.,.142,.0011,-34.6,5*ROOT/HIT,-.057,
                   passband=(72.,9000.),taper=(.00082,.17))
    def run(self):
        self.ask()
        self.copies()
        self.central()
        self.response()
        self.rows.sort(key=lambda v:v['attack_sample'])
        return self
def complete(length=DURATION,start=0.):return Studio(length,start).run()
