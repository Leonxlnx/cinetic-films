"""Cadence and dimensional accents shared by the animation and score."""
FPS=60
TEMPO=150
BEAT=60./TEMPO
DURATION=44.8
COUNT=round(FPS*DURATION)
EXPOSURE=.467
ASSEMBLY=24.
SHORT=3.12
LONG=3.477
SLIDE=4.8
INK_TURN=6.9
INK_LAG=.031
INK_LENGTH=.6
MID_TURN=INK_TURN+2*INK_LAG+.5*INK_LENGTH
PRODUCT=7.632

# Local time for the reversal along the solved edge, in units of one
# square. Its short sound is compared with the instant at which the
# travelling edge cuts the centre of 5.
INK_BEGIN=10.056
INK_END=10.989
INK_POWER=1.93
INK_START=8.05
INK_SPAN=13.72
INK_LEAN=.62
INK_RUN=16.
INK_FIVE=1.75
def ink_time(x=INK_FIVE,y=0.):
    p=(INK_START-x-y*INK_LEAN/INK_RUN)/INK_SPAN
    if not 0.<p<1.:raise ValueError((x,y))
    return INK_BEGIN+(INK_END-INK_BEGIN)/(1.+((1.-p)/p)**(1./INK_POWER))
INK_CENTER=ink_time()
