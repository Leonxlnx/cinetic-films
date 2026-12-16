from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
PROJECTS=ROOT.parent
sys.path.insert(0,str(PROJECTS))
import guard
guard.gentle()
import cv2 as cv
import numpy as np
cv.setNumThreads(1)
A=ROOT/'assets'
F=ROOT/'frames'
C=ROOT/'cache'
S=ROOT/'source'
for folder in [A,C,F]:folder.mkdir(exist_ok=True)
def source(name):return (S/name).read_text(encoding='utf-8')
FPS=60
TEMPO=112
BEAT=60/TEMPO
RATE=48000
def clip(x):return max(0.,min(float(x),1.))
def soft(x,a,b):
    v=clip((x-a)/(b-a))
    return v*v*(3.-2.*v)
def ease(x,a,b):
    v=clip((x-a)/(b-a))
    return v*v*v*(10.-v*(15.-6.*v))
def mix(a,b,x):return a+(b-a)*x

