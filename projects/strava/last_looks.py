"""Short serial pass for the second cut's remaining open details."""
from preview import run
if __name__=='__main__':
    run('sequence','--width',768,'--beats',.88,2.4,3.4,41.4,44.7,46.6,47.9,48.5,49.45,50.,79.6,81.97,82.25,85.6)
    run('passages','wheel','--key','v2d','--width',768,'--samples',2,'--proof')
    run('trace')
