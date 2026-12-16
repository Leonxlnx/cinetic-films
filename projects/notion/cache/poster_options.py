"""Small picture choices for the exhibition grid and the held cover."""
from pathlib import Path
import sys,subprocess
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageStat
import json
from master import hash_file
film=D/'final.mp4'
def extract(n,width):
    height=width*9//16
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','1','-filter_threads','1',
         '-ss',str((n-.1)/60),'-i',str(film),'-an','-frames:v','1','-threads','1','-vf',
         f'scale={width}:{height}:in_color_matrix=bt709:out_range=full:flags=lanczos,format=rgb24',
         '-f','rawvideo','-']
    return Image.frombytes('RGB',(width,height),subprocess.check_output(cmd))
if __name__=='__main__':
    options=[1467,1679,1701,1719,1757,2201]
    sheet=Image.new('RGB',(902,628),'#292929')
    draw=ImageDraw.Draw(sheet)
    face=ImageFont.truetype(str(D.parent/'assets/Book.ttf'),13)
    for i,n in enumerate(options):
        guard.budget(D)
        x=14+(i%2)*445;y=12+(i//2)*207
        selected=n==1701
        if selected:draw.rectangle([x-3,y-3,x+424,y+196],fill='#ffd553')
        im=extract(n,304)
        sheet.paste(im,(x,y))
        # A plain square center crop at very small size.
        square=im.crop((67,0,238,171)).resize((104,104),Image.Resampling.LANCZOS)
        sheet.paste(square,(x+317,y+32))
        text=f'{n:,}    {n/60:.2f} s'+('     Chosen cover' if selected else '')
        draw.text((x+4,y+174),text,font=face,fill='#131313' if selected else '#f7f7f4')
    sheet.save(D/'prev'/'cover-options.png')
    cover=Image.open(D/'poster.jpg').convert('RGB')
    ref=extract(1701,1920)
    error=ImageStat.Stat(ImageChops.difference(cover,ref))
    data=dict(frame=1701,size=cover.size,source='final.mp4',rgb_mae=error.mean,rgb_rms=error.rms,
              source_sha256=hash_file(film),cover_sha256=hash_file(D/'poster.jpg'))
    (D/'out'/'cover.json').write_text(json.dumps(data,indent=2),'utf8')
    print(data)

