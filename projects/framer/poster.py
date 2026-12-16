"""Jacket for RIFT. The I shares an axis with the canyon photograph."""
from workspace import mark
from journal import *
from PIL import Image

def woodcut(c,ink,theme):
    mark(c,85,103,101,'Wordmark',theme,0)
    label(c,'Publish',1732,72,64,ink,1.,'Semibold',-.044)
    arrow(c,1804,104,80,ink,-45,.098)
    line(c,85,199,1835,199,3,ink)
    title(c,85,238,1750,642,ink)
    line(c,85,920,1835,920,3,ink)
    label(c,'Water in stone',85,962,59,ink,0,'Italic')
    label(c,'Issue No. 1',1835,971,45,ink,1.,'Book',-.027)

def jacket(c,detail):
    c.clear(color(0xFFEAC1))
    woodcut(c,0xA81508,'Black')
    crop_x=85+1750*626/1600-235
    c.save()
    box(c,crop_x,0,470,1080)
    crop(c,plate('walls','slate',detail),crop_x,0,470,1080,z=1.04,cx=.48,cy=.53)
    woodcut(c,CHALK,'White')
    c.restore()

def print_cover(out):
    guard.budget(PROJECT)
    surface,c=sheet(3840)
    jacket(c,2304)
    cover=Image.fromarray(pixels(surface))
    cover.resize((1920,1080),Image.Resampling.LANCZOS).save(out,quality=98,subsampling=0)
    with Image.open(out) as image:
        if image.size!=(1920,1080) or image.mode!='RGB':raise ValueError(out)
        image.verify()

if __name__=='__main__':
    print_cover(PROJECT/'poster.jpg')
