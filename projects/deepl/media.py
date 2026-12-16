from resources import *
s.headers.update({'Accept':'*/*','User-Agent':'CineticStudy/1.0'})
def fixtures():
 for slug,file in [('inter','Inter[opsz,wght].ttf'),('roboto','Roboto[wdth,wght].ttf')]:
  u=f'https://raw.githubusercontent.com/google/fonts/main/ofl/{slug}/'
  try:
   print(slug,len(get(u+file,f'ref/{slug}.ttf')))
   print(get(u+'OFL.txt',f'ref/{slug}-OFL.txt').decode('utf-8-sig').splitlines()[0])
  except Exception as e:print(e)
 urls=[('heavy','https://freesound.org/people/xkeril/sounds/856497/'),('flick','https://freesound.org/people/BananaBread_V2/sounds/810016/')]
 for k,u in urls:
  try:
   p=page(u,k)
   q=re.findall(r'https?://[^ "]*-hq\.(?:mp3|ogg)',str(p))
   print(k,q[:2])
   if q:
    link=q[0]; print(k,len(get(link,'sound/'+k+link[-4:])))
  except Exception as e:print(e)
 try:
  k='typewriter-sounds'
  u='https://opengameart.org/content/'+k
  p=page(u,k)
  l=[a['href'] for a in p.select('a[href$=".wav"]') if 'typewriter' in a['href']]
  print(l[:2])
  for ln in l:
   name=ln.split('/')[-1]
   if re.fullmatch(r'typewriter[1-8](?:_\d+)?\.wav',name):print(name,len(get(ln,'sound/'+name)))
 except Exception as e:print(e)
def ui():
 h=(R/'ref'/'translate.html').read_text('utf-8')
 p=BeautifulSoup(h,'html.parser')
 for k in ('Formality','Language','ChevronDown','SwitchHorizontal','Quote'):
  icon=p.select_one('[data-dui-component="Icon.'+k+'"]')
  if icon:(R/'ref'/('Icon.'+k+'.svg')).write_text(str(icon).replace('viewbox=','viewBox='),encoding='utf-8')
 for k,url in [('alternatives','https://www.deepl.com/en/features/alternatives'),
               ('for-recipients','https://www.deepl.com/en/features/formality')]:
  try:
   pp=page(url,k)
   print(k,pp.title.get_text())
   for g in pp.select('img'):
    if g.get('alt') and g.get('src') and 'ctfassets' in g.get('src'):
     print(g.get('alt')[:95],g.get('src')[:175])
   print([str(g)[:250] for g in pp.select('video')][:6])
   print([(a['href'],a.get_text()[:28]) for a in pp.select('a[href]') if 'ormality' in a.get_text()][:4])
  except Exception as e:print(e)
if __name__=='__main__':fixtures();ui()


