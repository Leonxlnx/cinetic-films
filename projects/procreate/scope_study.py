"""One-off comparison record of the completed release reel before the bristle revision."""
from export import *
def prior():
 f=TESTS/'proof/5-tern.mp4'
 proof=json.loads(f.with_suffix('.json').read_text('utf-8'))
 assert proof['sha256']==sha(f)
 assert proof['start']==2126 and proof['stop']==2396
 out=R/'proof-tern-scope.json'
 obj=dict(prior_signature=proof['signature'],prior_movie_sha256=proof['sha256'],tern_scope=snapshot(True))
 if out.exists() and proof['signature']!=snapshot():
  assert obj==json.loads(out.read_text('utf-8'))
 else:
  assert proof['signature']==snapshot()
  note(out,obj)
 print(obj,flush=True)
 if 'tips' in MODULES:
  import tips
  print('Native outer primary at 2413',tips.quills(2413)[0,0],flush=True)
  print('Full composition',snapshot(),flush=True)
if __name__=='__main__':prior()
