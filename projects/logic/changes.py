"""Paired design alternatives for the three handoffs. Queue before running."""
from boards import board
from draw import *
def lettering(c,t):
    from finish import trials
    aim(c,960,540,2.1,960,540)
    trials(c,t)
    c.restore()
def latch():
    import onsets
    onsets.latch()
def turns():
    views=[438,446,452,456,460,466,471,483]
    board('pulse.test',[n+i for n in (3000,0)for i in views],'rotations',432,4)
def flatten():
    views=[748,754,760,763,766,770,774,783]
    board('pulse.test',[n+i for n in (6000,0)for i in views],'stamps',432,4)
def finaltype():
    views=[2568,2572,2576,2579,2582,2585,2589,2598]
    board('changes.lettering',[n+i for n in (9000,12000)for i in views],'weight',432,4)
def strike():
    from contacts import cropgrid
    from finish import trials
    def versions(c,t):
        if t<2600:
            from finish import film
            return film(c,t)
        return trials(c,t)
    cropgrid('striker',[(98,957,514),(100,957,514),(103,957,514),(104,957,514),
        (105,957,514),(106,957,514),(107,957,514),(109,957,514),
        (14577,836,543),(14580,836,543),(14584,836,543),(14590,836,543)],func=versions)
def illumination():
    views=[1999,2011,2023,2037,2050,2069,2093,2141]
    board('arcade.illumination',[n+i for n in (0,3000,6000)for i in views],'light',448,4)
if __name__=='__main__':
    for job in sys.argv[1:]:globals()[job]()
