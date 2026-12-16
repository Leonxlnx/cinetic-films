"""Assemble the historical data extract and licensed graphic material from public primary sources."""
from source import R,get,REF,soup,re,requests
from research import urls
import csv,datetime as dt
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote
def add_font(pair):
 family,name=pair
 base='https://raw.githubusercontent.com/google/fonts/main/ofl/'+family+'/'
 try:
  file=get(base+quote(name+'[wght].ttf'),'ref/'+name+'.ttf')
  license=get(base+'OFL.txt','ref/'+name+'-OFL.txt')
  print(file.name,file.stat().st_size,license.read_text('utf-8-sig').splitlines()[0])
 except Exception as e:print(e)
def data():
 get(urls['caldera'],'ref/caldera.html')
 rows=[[a.get_text(" ",strip=True) for a in r.select('th,td')] for r in soup('caldera').select('table')[0].select('tr')]
 assert 'Approximate Maximum Fountain Height' in rows[0][5]
 rows=[[int(r[0]),dt.datetime.strptime(r[1].split(' -')[0],'%B %d, %Y').date().isoformat(),
        dt.datetime.strptime(r[2].split(' -')[0]+(', 2025' if '2025' not in r[2] else ''),'%B %d, %Y').date().isoformat(),int(r[5])]
       for r in rows[1:] if len(r)>=6 and r[0].isdigit() and 4<=int(r[0])<=39]
 assert len(rows)==36 and all(i==j+4 and t.startswith('2025-') for j,(i,t,u,m) in enumerate(rows))
 assert max(rows,key=lambda a:a[-1])[-1]==479 and rows[1][-1]==41
 assert rows[31][0]==35 and rows[31][-1]==479
 with (R/'Kilauea-2025.csv').open('w',encoding='utf-8',newline='') as fp:
  w=csv.writer(fp)
  w.writerow(['episode','start_date_HST','end_date_HST','approx_max_lava_fountain_height_m'])
  w.writerows(rows)
 print('Complete source table',len(rows),rows[1],rows[31])
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:list(pool.map(add_font,[('figtree','Figtree'),('hankengrotesk','HankenGrotesk')]))
 data()
 get('https://claude.com/icon.svg','ref/claude.svg')


