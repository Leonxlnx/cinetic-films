from onsets import analyze
from reel import board_frames, render, stills
import cinema
from optics import ROOT
if __name__=='__main__':
    analyze()
    frames=[309,336,368,378,390,405,435,484,501,532,548,558,576,616,630,649,667,695,740,802,823,841,873,892,908,918,923]
    board_frames(cinema,frames,'selected',448,3)
    stills(cinema,[451,528,629,818,882],'selected',1920,False)
    render(cinema,'selected',1024,330,928,ROOT/'proof'/'score-first.wav',16.5,'veryfast','motion')

