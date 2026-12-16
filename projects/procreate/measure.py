from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
sys.path.insert(0,str(D.parents[1]/'cinetic-studio/scripts'))
import rhythm,csv
guard.budget(D,10)
src=D/'src/last.mp3'
z=rhythm.analyze(src,0,None,None,None,60.)
print({k:v for k,v in z.items() if k!='rows'})
rows=z['rows']
with (D/'review/score.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
for r in rows[::4]:print(f"{r['beat']:>3}   {r['edit_s']:>6.2f} {r['attack']:>4.1f} {r['rms_db']:>5.1f} {r['bass_db_rel']:>6.1f}")

