"""Resident, low-priority still review process. Single inspections only."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(D))
from project import check
import runpy, traceback, time, importlib, gc, shlex
import paint
print('STILL READY',flush=True)
for command in sys.stdin:
 cmd=command.strip()
 if cmd=='quit': break
 if not cmd: continue
 try:
  params=shlex.split(cmd)
  name=params[0].removesuffix('.py')
  assert name.isidentifier()
  check()
  t=time.monotonic()
  for mod in list(sys.modules):
   fn=getattr(sys.modules[mod],'__file__',None)
   if fn and mod not in ('project','__main__') and Path(fn).parent==D:
    del sys.modules[mod]
  importlib.invalidate_caches()
  sys.argv=[D/(name+'.py')]+params[1:]
  runpy.run_module(name,run_name='__main__')
  gc.collect()
  print(f'STILL READY {time.monotonic()-t:.4f}s',flush=True)
 except Exception:
  traceback.print_exc()
  print('STILL ERROR',flush=True)
