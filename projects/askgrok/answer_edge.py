"""Directional alternatives for carrying the actual reply to an editorial white field."""
from handoff import *

def answer_rectangle(t,which=0):
    if which==0:
        lead=curve(t,(829.,2048.),(840.,1746.,-55.),(851.,937.,-87.),
                   (861.,99.,-68.),(873.,-267.))
        upper=curve(t,(838.,482.),(855.,426.,-5.),(872.,221.,-17.),(890.,-43.))
        lower=curve(t,(832.,635.),(849.,651.,2.),(862.,744.,14.),(878.,1073.,17.),(888.,1183.))
        return lead,upper,2100.,lower
    if which==1:
        lead=curve(t,(826.,1931.),(834.,1623.,-47.),(847.,938.,-24.),
                     (861.,629.,-39.),(875.,-152.,-22.))
        upper=curve(t,(834.,488.),(847.,477.),(870.,367.,-7.),(885.,104.,-28.),(894.,-90.))
        lower=curve(t,(834.,609.),(846.,628.,1.),(867.,833.,17.),(885.,1117.,12.),(897.,1273.))
        return lead,upper,2100.,lower
    if which==2:
        x=curve(t,(826.,1618.),(842.,950.,-39.),(855.,538.,-36.),(872.,-172.))
        right=curve(t,(833.,1663.),(859.,1766.,8.),(876.,2134.))
        above=curve(t,(842.,485.),(851.,462.,-5.),(868.,178.,-20.),(882.,-106.))
        below=curve(t,(842.,613.),(850.,641.,6.),(869.,884.,16.),(884.,1200.))
        return x,above,right,below
    if which==3:
        return -140.,curve(t,(819.,1126.),(830.,793.,-37.),(847.,533.,-6.),
                         (868.,227.,-24.),(887.,-89.)),2100.,1300.
    raise ValueError(which)

def join_covered(pg,plate,t,which=0):
    a=answer_rectangle(t-.173,which)
    b=answer_rectangle(t+.173,which)
    def edge(c,m,n):
        return np.clip(.5+(c-.5*(m+n))/max(1.,abs(m-n)),0.,1.)
    x=(np.arange(pg.w)+.5)/pg.rate
    y=(np.arange(pg.h)+.5)/pg.rate
    hor=edge(x,a[0],b[0])*(1.-edge(x,a[2],b[2]))
    ver=edge(y,a[1],b[1])*(1.-edge(y,a[3],b[3]))
    alpha=np.rint(255.*hor[None,:]*ver[:,None]).astype('uint8')
    cover(pg,plate,alpha)

def pale_label(g):
    g.text(PRIOR.stamp,NOTE)
    g.text(PRIOR.name,INK)
    x=PRIOR.badge
    g.area(x,-24.3,51.,27.5,TAG,rad=4.8)
    g.center('APP',19.7,x+25.5,-10.65,'sender',NOTE)
def sheet_positive(pg,t):
    pg.clear(WHITE)
    if t<875.:
        travel(pg,t,result_label,pale_label,PRIOR.author_box,.30)
    moving_words(pg,t,WORDS,INK,result_track,.29)

def native_empty(pg,t):
    def at(u):
        alpha=smooth(u,695.,733.)*.58*(1.-smooth(u,839.,878.))
        return Motion(123.,825.+155.*(1.-smooth(u,693.,730.))+340.*smooth(u,828.,880.),2.21,alpha)
    def draw(g):
        v=749.
        g.area(0.,0.,v,84.,OUTLINE_DARK,rad=8.,stroke=1.5)
        g.label('Reply…',24.,53.,30.,'message',0xaaaaaf)
        with g.group(v-46.,42.,1.):
            g.rule(-9.,-10.,10.,0.,MEDIUM,3.8)
            g.rule(-9.,10.,10.,0.,MEDIUM,3.8)
            g.rule(-9.,-10.,-9.,10.,MEDIUM,3.8)
        g.area(2.,106.,23.4,23.4,MEDIUM,rad=5.8,stroke=2.3)
        info=g.label('Also send to',36.,123.7,20.,'message',MEDIUM)
        g.label('#launch',info.ink[2]+6.,123.7,20.,'sender',MEDIUM)
    travel(pg,t,at,draw,(-3.,-3.,754.,133.),.34)

def sweep(pg,t,which):
    if t<899.:
        pg.clear(BLACK)
        extract(pg,t)
        if which in (1,3) and t>775.:native_empty(pg,t)
        if t>=827.:
            pale=Page(pg.width,pg.height,pg.rate,back=WHITE)
            sheet_positive(pale,t)
            join_covered(pg,pale,t,which)
    else:sheet_positive(pg,t)

def variations():
    from storyboard import sheet
    def draw(g,k):sweep(g,[844,854,871][k%3],k//3)
    sheet('proof/answer-fields.jpg',draw,[str(i) for i in range(12)],3,466)
if __name__=='__main__':variations()
