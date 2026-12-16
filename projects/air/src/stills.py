"""Small, frame-addressed BT.709 crops from an already-encoded edit."""
from common import *
import subprocess as sp
def contact(name,frames,width=420,columns=3,rect=None,video=proof/'flight-B.mp4',sh=540,start=0):
 sw=sh*16//9
 if not rect:rect=(0,0,sw,sh)
 x,y,w,h=rect
 hh=round(width*h/w)
 canvas=Image.new('RGB',(columns*(width+2)+2,ceil(len(frames)/columns)*(hh+18)+2),'#DFE4E8')
 dr=ImageDraw.Draw(canvas)
 for i,f in enumerate(frames):
  raw=sp.check_output(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','1','-ss',f'{(f-start)/60:.9f}','-i',str(video),'-an','-vframes','1','-filter_threads','1','-vf',f'crop={w}:{h}:{x}:{y},scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24','-f','rawvideo','-'])
  assert len(raw)==w*h*3,(f,len(raw),w,h)
  result=Image.frombytes('RGB',(w,h),raw).resize((width,hh),Image.Resampling.LANCZOS)
  xy=(2+i%columns*(width+2),2+i//columns*(hh+18))
  canvas.paste(result,xy)
  dr.text((xy[0]+4,xy[1]+hh+1),f'{f:04d}      {f/60:05.2f}',fill='#293743')
 canvas.save(proof/(name+'.jpg'),quality=95,subsampling=0)

