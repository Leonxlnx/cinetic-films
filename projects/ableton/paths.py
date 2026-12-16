"""Shared environment and conservative limits for the render host."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
PROJECTS=ROOT.parent
sys.path.insert(0,str(PROJECTS))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(2)
import numpy as np
A=ROOT/'assets'
F=ROOT/'frames'
C=ROOT/'cache'
S=ROOT/'source'
for d in [A,C,F]:d.mkdir(exist_ok=True)
def source(name):return (S/name).read_text(encoding='utf-8')

