"""Confirm that unchanged handles differ only at compression scale."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
sys.path.insert(0,str(ROOT))
import guard
guard.gentle()
import json,subprocess
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
import replay_earlier
def span(path,first,length):
 argv=['ffmpeg','-hide_banner','-v','error','-threads','2','-filter_threads','1','-xerror',
       '-ss',f'{first/60:.9f}','-i',str(path),'-map','0:v:0','-an','-sn',
       '-frames:v',str(length),'-fps_mode:v','passthrough',
       '-c:v','rawvideo','-pix_fmt','yuv420p','-threads:v','1','-f','rawvideo','pipe:1']
 raw=subprocess.check_output(argv,creationflags=subprocess.CREATE_NO_WINDOW)
 return np.frombuffer(raw,np.uint8).reshape((length,1620,1920))
def compare(first,stop):
 n=stop-first
 a=span(ROOT/'earlier/final.mp4',first,n)
 b=span(ROOT/'final.mp4',first,n)
 results=[]
 for k in range(n):
  d=cv.absdiff(a[k,:1080],b[k,:1080])
  r=dict(frame=first+k,mad=cv.mean(d)[0],peak=int(d.max()),PSNR=cv.PSNR(a[k],b[k]))
  results.append(r)
 return results
if __name__=='__main__':
 replay_earlier.check()
 checks=compare(753,793)+compare(986,993)
 summary={'count':len(checks),'maximum_luma_abs_mean':max(d['mad'] for d in checks),
          'maximum_luma_difference':max(d['peak'] for d in checks),
          'minimum_YUV_PSNR':min(d['PSNR'] for d in checks)}
 print('Unchanged handles',summary,flush=True)
 result={'scope':'Frames in the two new closed groups, outside the new shot itself.',
         'summary':summary,'frames':checks}
 (ROOT/'work/adjacent.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 assert summary['maximum_luma_abs_mean']<.1 and summary['minimum_YUV_PSNR']>48

