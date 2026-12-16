from art import *
def elapsed(c,b,x,y,z):
 # Fast-forward. Significant digits latch when the camera pushes through.
 t=round(13737*e(round(b*360/13)*13/360,29.56,33.12,2.46))
 time=f'{t//3600}:{t//60%60:02}'
 s=1+u(b,30,33)*.13
 xf(c,x,y,z)
 for j,word in enumerate(time):
    txt(c,word,[-111,-47,16,103][j],0,143,INK,'Regular',-.038)
 c.restore()
def chronos(c,b,st):
 # The send button is now the centrepin. Camera passes through the escapement.
 if b<35.8:
    pop=e(b,26.87,29.25,1.77);grow=e(b,32.63,36.8,2.38)
    advance=e(b,27.72,34.65,1.62)
    rise1=out(b,28.11,29.57)
    sweep=5.1*advance+16.9*advance**2+3.1*grow
    scale=expmix(176,406,pop)*(1.+.018*(b-29.4))*expmix(1,7.6,grow)
    st.update(dial=(scale,pop,sweep,grow),wheel=(smooth(b,27.01,27.68),.47*bell(b,28.49,.62)+.47*grow,e(b,29.68,34.8)))
    v=1.-e(b,29.81,31.12)
    # Working shimmer follows the baseline.
    if b<31.03 and v>.002:
        r=21+5*bell(b,28,.2)
        xf(c,960,540-155*(1-v),v*(.47+.53*rise1))
        xx=-156*rise1
        if b>=27.78:disk(c,xx,0,r/(.47+.53*rise1),BLUE)
        rx=xx+46
        c.save();c.clipRect(rect(rx-8,-74,332*rise1,168))
        for j,g in enumerate('Working'):
            x=rx+width('Working'[:j],78,'Medium',-.041)
            txt(c,g,x,0,78,tint(0x151619,0x366bbe,bell(b,28.53+j*.16,.324)),'Medium',-.041,0)
        c.restore();c.restore()
    a=e(b,29.97,30.98)
    end=e(b,32.79,33.29)
    if a>.002 and end<.998:
        xf(c,960,540+132*(1-a),a*(1-end))
        icon(c,'infinity',0,-120,84,BLUE,smooth(b,30.73,31.1),1.65)
        elapsed(c,b,0,0,1.18)
        txt(c,'hours worked',0,120,42,GREY,'Regular',-.022)
        c.restore()
 if b>33.18:
    reveal=e(b,33.12,35.02,1.87)
    radius=expmix(12.,388.,reveal)+31*smooth(b,35.,37.62)
    g=e(b,37.68,40.35,1.95)
    pane=expmix(32,1570,e(b,33.26,34.98,1.39))
    x=mix(960,1360,g)
    y=mix(540,521,g)
    radius=mix(radius,362,g)
    st.update(globe=(x,y,radius,3.8),axis=(147-120*e(b,33.12,38.94,1.76)-6*(b-37),34-6*sin((b-35)*.41),23-32*e(b,34,41,1.45)),sun=(34,74,1.,0),build=(smooth(b,35.91,38.91),1.,1.,1),crop=(x,y,pane,pane),corner=pane)
    if b>37.68:
        # Settle the projection on the right pane of a preview.
        st.update(crop=(mix(960,1360,g),mix(540,554,g),mix(1240,485,g),mix(830,419,g)),corner=32)

