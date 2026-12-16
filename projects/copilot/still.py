"""Expose one frame from an editable copy using the production camera."""
from film import *
from masterplan import SETTINGS,valid
import argparse

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('frame',type=int)
    parser.add_argument('--width',type=int,choices=(384,640,960,1280,1920),default=960)
    parser.add_argument('--name')
    args=parser.parse_args()
    if not 0<=args.frame<END:parser.error(f'Use a frame from 0 to {END-1}.')
    name=valid(args.name or f'print-{args.frame:04d}-{args.width}')
    out=OUT/(name+'.png')
    if out.exists():raise FileExistsError(out)
    budget(ROOT)
    native=args.width==SETTINGS['width']
    scene=Film(args.width,SETTINGS['spatial'] if native else 1.5,SETTINGS['edition'])
    image=scene.frame(args.frame,SETTINGS['temporal'] if native else 3)
    Image.fromarray(image).save(out,compress_level=3)
    print(out,flush=True)
if __name__=='__main__':main()
