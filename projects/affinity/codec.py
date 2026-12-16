"""Short AAC print comparison. Assess transient fidelity and headroom."""
import bench as b
from mastering import *
options=[[],['-aac_pns','0'],['-aac_tns','0'],['-aac_tns','0','-aac_pns','0'],['-cutoff','18800'],['-cutoff','18800','-aac_pns','0']]
def trial(j,opts,input_file):
 f=b.path('private/aac-trial.m4a')
 b.pipe(['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-threads','1',
         '-filter_threads','1','-i',input_file,'-c:a','aac','-b:a','256k',*opts,
         '-ar',R,'-ac',2,'-t','4',f])
 ref=b.decode(input_file,limit=4)
 dbs=b.decode(f)[:len(ref)]
 delta=dbs[2048:-2048]-ref[2048:-2048]
 envelope=detect(dbs)
 i=int(envelope.argmax())
 result=dict(settings=opts,tp=round(db(envelope[i]),3),at=round(i/SPF,3),
             diff=round(db(peak(delta)),3),rms=round(db(np.sqrt(np.mean(delta**2))),3),
             diff_99=round(db(np.percentile(np.abs(delta),99.99)),3),
             error_107=round(db(peak(delta[round(106*SPF)-2048:round(108*SPF)-2048])),3))
 print(j,*result.values(),flush=True)
 return result
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 b.write('tests/codecs.json',[trial(i,opts,path('score'))for i,opts in enumerate(options)])
 if 'sheet' in sys.argv:
  import sheet
  b.budget()
  info=sheet.render()
  print('Written',info,flush=True)
  b.write('tests/proof-layout.json',info)
  sheet.verify()
