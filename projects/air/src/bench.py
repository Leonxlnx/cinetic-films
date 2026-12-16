from render import *
def bench(width=960):
 guard.budget(proj)
 rt=First(width,quality=1)
 for f in [4,31,53,87,134,167,191,234,254,304,339,346,363,426,438,454,489]:
  a=time.monotonic()
  im=rt.sample(f)
  b=time.monotonic()
  for i in range(3):rt.sample(f+.039*i)
  c=time.monotonic()
  print(f,round(b-a,3),round((c-b)/3,3),guard.report(proj),flush=True)
if __name__=='__main__':bench()
