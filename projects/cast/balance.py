"""Small-speaker check for the music. One envelope per musical phrase.
The performed notes and the separate wood/paper image stay on their original
clock. The width curve reins in the diffuse synth while the melody is exposed.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import numpy as np
from scipy import signal


def glides(points,frames,rate=48000):
    """Amplitude and stereo width move in gently curved, bar-sized phrases."""
    table=np.array(points,np.float32)
    y=np.empty((frames,table.shape[1]-1),np.float32)
    breaks=np.rint(table[:,0]*(rate/60)).astype(np.int32)
    for k,(i,j) in enumerate(zip(breaks,breaks[1:])):
        q=np.linspace(0,1,j-i,endpoint=False,dtype=np.float32)[:,None]
        p=.5-.5*np.cos(q*np.pi)
        a,b=table[k,1:],table[k+1,1:]
        y[i:j]=a+(b-a)*p
    return y


def quarter(x):
    # A band-limited quadrature component for the separate G comparison.
    # Odd taps keep the impulse antisymmetric around the observed contact.
    n=np.arange(-176,177)
    t=n%2!=0
    kernel=np.zeros_like(n,dtype=np.float32)
    kernel[t]=2/(np.pi*n[t])
    kernel*=np.kaiser(len(kernel),6.2)
    return signal.fftconvolve(x,kernel,mode="same").astype(np.float32)


def width(music,variant):
    if variant not in ("F","G","H"):return music
    if music.shape!=(2160000,2):raise ValueError(music.shape)
    m=music.mean(axis=1)
    s=(music[:,0]-music[:,1])*.5
    master=glides([
        (0,.94,.04,.0),(79,.93,.12,.02),(185,.629,1.31,.185),
        (254,.591,1.62,.224),(616,.594,1.62,.22),
        (740,.669,1.25,.182),(950,.72,.95,.132),
        (1043,.871,.34,.058),(1295,.924,.17,.036),
        (1347,.664,1.05,.142),(1630,.64,1.18,.16),
        (1844,.658,1.16,.19),(1902,.922,.11,.015),
        (1943,.962,.02,.0),(2226,.94,.13,.017),
        (2312,.717,.79,.144),(2438,.779,.72,.12),
        (2590,.901,.23,.041),(2700,.96,.0,.0),
    ],len(m))
    gain=np.power(10.,master[:,1]*.05).astype(np.float32)
    width0=master[:,0]
    if variant=="H":gain=np.power(10.,master[:,1]*.039).astype(np.float32)
    # The upper percussion remains open. The diffuse mid frequencies can
    # occupy a smaller arc without eating the room at the top of the spectrum.
    high=signal.butter(2,5750,fs=48000,btype="high",output="sos")
    air=signal.sosfiltfilt(high,s).astype(np.float32)
    core=s-air
    if variant in ("G","H"):
        m+=master[:,2]*quarter(core)
        gain*=1-.117*master[:,2]
    altered=core*width0+air*(.56+.44*width0)
    out=np.empty_like(music)
    out[:,0]=gain*(m+altered)
    out[:,1]=gain*(m-altered)
    return out
