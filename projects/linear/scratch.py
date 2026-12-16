"""Tiny private sound tests. All in seconds."""
from lab import *

def inspect_rooms():
    guard.budget(P,10)
    audition('station',[( '3043',t,3.8) for t in (8,35,69,75,97)])
    audition('beach',[('2573',t,3.45) for t in (4,31,45,68,97)])
    audition('punches',[('the',t-.04,n) for t,n in (
      (247.7525,.6),(248.65,.21),(248.97,.29),(249.2475,.76),(247.45,.29),(246.5475,.268),(242.3525,.42),(241.0825,.254),(239.37,.285))])
    audition('throws',[('3416',8,3.5),('3416',14,3.2),('3343',4.5,2.1),('0810',15.17,4.0),('0899',1.06,1.44)])
    # Determine the first decodable pulse, impact and tone frequency.
    for name,pairs in {
        'the':[(247.54,247.88),(248.53,248.81),(248.8,249.16),(249.13,249.59),(246.47,246.77),(246.98,247.67)],
        '3043':[(36,38.46),(68,72.4),(73.5,76.4),(99.1,100.21)],
        '3343':[(5.25,6.17)],
        '0899':[(1.165,1.57)],
        '0810':[(15.38,16.91),(18.27,18.86)],
        '1738':[(.035,.25)]
        }.items():
        x=samples(name,22050)
        for t,u in pairs:
            seg=x[round(t*22050):round(u*22050)]
            w=np.abs(np.fft.rfft(seg*np.hanning(len(seg)),n=65536))
            peak=round(np.argmax(w)*22050/65536,1)
            contacts=transients(x,22050,(t,u),count=5,hold=.043,hp=3500)
            print(name,t,':',peak,'Hz',contacts)
if __name__=='__main__':inspect_rooms()

