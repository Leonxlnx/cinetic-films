"""Cover for the launch film, made with the film's own lens, type and Earth shader."""
import argparse
from pathlib import Path
import render, design
from art import txt, W


def cover(c, beat):
    state = design.frame(c, 69.)
    state.update(globe=(960, 2380, 1810, 1.63), axis=(125, 10, -8), sun=(109, 131, .92, .99))
    txt(c, 'Persistent mode', 960, 275, 167, W, 'Medium', -.042)
    txt(c, 'Codex with GPT-6.3 Astra', 960, 416, 56, 0xc0c9d8, 'Regular', -.017)
    return state


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('-w',default=3840,type=int)
    p.add_argument('-o',default=Path('delivery/Poster.jpg'),type=Path)
    a = p.parse_args()
    a.o.parent.mkdir(exist_ok=True,parents=True)
    render.frame = cover
    render.Studio(a.w,2).still(0,a.o,1)
