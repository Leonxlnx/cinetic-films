from pathlib import Path
import sys
from urllib.request import urlopen
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
import guard
guard.gentle();guard.budget(D,10)
for family,filename in [('instrumentsans','InstrumentSans[wdth,wght].ttf'),('dmsans','DMSans[opsz,wght].ttf')]:
 base=f'https://raw.githubusercontent.com/google/fonts/main/ofl/{family}/'
 for part in ['OFL.txt',filename]:
  dst=D/(family+('.ttf' if part.endswith('.ttf') else '-OFL.txt'))
  if dst.exists():continue
  try:
   data=urlopen(base+part.replace('[','%5B').replace(']','%5D'),timeout=12).read()
   print(dst,len(data),data[:64])
   if len(data)>2000:dst.write_bytes(data)
  except Exception as e:print(e)
