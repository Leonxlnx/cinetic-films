"""Production shutter comparisons for the switch and its registered handoff."""
from render import *
from dailies import selector,Strip,decoded
import argparse

def main(args):
    folder=HERE/args.name;folder.mkdir(exist_ok=True,parents=True)
    master=Film(1920,4)
    master.phone.optics=args.optics
    master.withdraw=args.withdraw
    options=argparse.Namespace(out=str(folder/'switch.mp4'),first=597,stop=748,
        crf=14,temporal=7,sound='monitor.wav',stride=1)
    render(master,options)
    selector(options.out,folder,597)
    indexes=[610,614,617,621,624,628,634,642]
    compare=Strip('contact-ab',list(range(16)),416,4,(1300,256,1716,603))
    action=Strip('silence-ab',list(range(16)),408,4)
    changes=[677,680,684,688,693,697,702,707]
    for j,path in enumerate([HERE/'meter-d/switch.mp4',options.out]):
        for i,a in decoded(path,0,111):
            k=i+597
            if k in indexes:compare.add((indexes.index(k)//4)*8+4*j+indexes.index(k)%4,a)
            if k in changes:action.add((changes.index(k)//4)*8+4*j+changes.index(k)%4,a)
    for check,marks in [(compare,indexes),(action,changes)]:
        for i in range(16):
            x=6+i%4*(check.width+6)
            y=6+i//4*(check.h+24)+check.h
            check.pen.rectangle((x,y,x+check.width,y+22),(12,13,16))
            index=i//8*4+i%4
            mode='Original' if (i//4)%2==0 else 'Inset'
            check.pen.text((x,y+3),f'{mode}     f{marks[index]}',(205,207,212))
        check.save(folder)
    passage=Strip('extinguish',range(677,743,3),304,5)
    for i,a in decoded(options.out,80):
        passage.add(597+i,a)
    passage.save(folder)
    print(folder,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='inset-e')
    p.add_argument('--optics',type=int,default=1)
    p.add_argument('--withdraw',type=int,default=1)
    main(p.parse_args())
