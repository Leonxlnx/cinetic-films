from source import R,get,REF,soup,re,requests,BeautifulSoup
from concurrent.futures import ThreadPoolExecutor
urls={
 'claudeart':'https://claude.com/features/artifacts',
 'visuals':'https://claude.com/resources/articles/claude-builds-visuals',
 'howart':'https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them',
 'upload':'https://support.claude.com/en/articles/8241126-upload-files-to-claude',
 'howvisual':'https://support.claude.com/en/articles/13979539-custom-visuals-in-chat-and-cowork',
 'anthro':'https://www.anthropic.com/legal',
 'caldera':'https://www.usgs.gov/volcanoes/kilauea/science/eruption-information',
 'heights':'https://www.usgs.gov/observatories/hvo/news/new-usgs-data-release-kilauea-lava-fountain-heights',
 'science':'https://doi.org/10.5066/P14MLKCX',
 'emblem':'https://www.anthropic.com/newsroom',
}
def grab(k):
 try:
  file=get(urls[k],'ref/'+k+'.html')
  s=soup(k)
  print(k,file.stat().st_size,s.title.get_text(strip=True)[:110] if s.title else '-',len(s.select('svg')),len(s.select('img')),flush=True)
  for t in s.select('a[href]'):
   text=t.get_text(strip=True)
   if re.search('sciencebase|trademark|brand (?:assets|guidelines)|press kit|media kit',text+t['href'],re.I):print(text[:75],t['href'][:220],flush=True)
  if k=='caldera':
   for tab in s.find_all('table'):print('Table:',tab.get_text(' ',strip=True)[:340],flush=True)
  if k=='science':print(s.get_text(' ',strip=True)[:350],flush=True)
 except Exception as e:print(k,str(e),flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(grab,urls.keys()))

