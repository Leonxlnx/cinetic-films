"""Follow the three Key Points marks through the encoded, moving click.

Use the actual lens and local luminance to separate a colored mark from a moving
gray. Read the film's 4:2:0 result, including motion blur. Each image covers a
single native 120-pixel box, centered on the same tiny object as it accelerates.
"""
from contacts import M,project_flat,lens,V,np,budget,ROOT,jsonread,digest,save
from verify import display_pixels
from punctuation import title,INK
from PIL import Image,ImageDraw
import argparse

def study(key):
    source=V/(key+'.mp4')
    begin=jsonread(source.with_suffix('.json')).get('begin',0)
    cues=jsonread(V/(key+'-cues.json' if not begin else 'a3-cues.json'))
    voice=next(row for row in cues if row['source']=='triplet.wav')
    tones=['Eb4','Bb4','Db5']
    board=Image.new('RGB',(888,654),(246,247,249))
    d=ImageDraw.Draw(board)
    d.text((12,8),'Key Points',font=title(21,True),fill=INK)
    d.text((875,13),'60 fps   /   120 px per crop   /   48 kHz score',font=title(14),fill=INK,anchor='ra')
    frames={}
    rows=[]
    for i in range(3):
        which=voice['timeline_sample']+round((.438+.09375*i)*48000)
        nominal=which/800.
        f=round(nominal)
        n=f-4
        budget(ROOT)
        chunk=display_pixels(source,n-begin,7)
        x,y=12,43+201*i
        d.text((x,y),f'{tones[i]}    {which} samples     F{nominal:g}',font=title(15,True),fill=INK)
        items=[]
        for j,plate in enumerate(chunk):
            frame=n+j
            view=lens(frame/60.)
            p=project_flat(view,[M.POP_X+22.94-3.47,M.POP_Y+184.76+(i-1)*2.61])
            a,b=np.floor(p+.5).astype('int32')
            crop=plate[b-60:b+60,a-60:a+60]
            assert crop.shape==(120,120,3)
            # Ignore the surrounding paper and sample inside the unexpanded mark.
            h=max(2,int(view[2]*.115))
            core=plate[b-h:b+h,a-h:a+h].mean(axis=(0,1))
            saturation=float(np.ptp(core))
            left=x+j*124
            d.rectangle((left,y+22,left+119,y+28),fill=tuple(np.round(core).astype(int)))
            board.paste(Image.fromarray(crop),(left,y+31))
            d.text((left+1,y+157),'F'+str(frame),font=title(14,j==4),fill=INK)
            d.text((left+117,y+157),str(round(saturation)),font=title(14),fill=(83,86,94),anchor='ra')
            items.append(dict(frame=frame,center=p.tolist(),rgb=core.round(1).tolist(),chroma=round(saturation,3)))
        peak=max(q['chroma']for q in items)
        first=next(q['frame']for q in items if q['chroma']>=.85*peak)
        rows.append(dict(note=tones[i],nominal_frame=nominal,near_full_color=first,offset=first-nominal,series=items))
        print(tones[i],first-nominal,[round(q['chroma'])for q in items])
        del chunk
    proof=V/(key+'-triptych')
    board.save(proof.with_suffix('.png'))
    save(proof.with_suffix('.json'),dict(video=digest(source),rows=rows,
          notes="Tracked RGB at the center of the mark in the encoded movie. Color width is the largest channel minus the smallest on an 8-bit scale. Near full marks the first frame with at least 85% of the maximum of these seven samples."))
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='master-a')
    study(p.parse_args().key)

