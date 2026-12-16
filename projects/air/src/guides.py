from get import *
pages={'spot':'https://support.apple.com/guide/mac-help/narrow-search-results-in-spotlight-mchl4d69efd3/26/mac/26',
'quick':'https://support.apple.com/guide/mac-help/mh14119/26/mac/26',
'news2':'https://www.apple.com/newsroom/2025/06/macos-tahoe-26-makes-the-mac-more-capable-productive-and-intelligent-than-ever/',
'finder':'https://support.apple.com/guide/mac-help/mchle9f0a1b2/26/mac/26',
'icon':'https://support.apple.com/guide/mac-help/mchldaafb302/26/mac/26',
'fullspot':'https://support.apple.com/guide/mac-help/mchlp1008/26/mac/26',
'finderbar':'https://support.apple.com/guide/mac-help/mchlp3011/26/mac/26',
'fcwheel':'https://support.apple.com/guide/final-cut-pro/verd5e1fdffd/12.4/mac/26.6',
'fctimeline':'https://support.apple.com/guide/final-cut-pro/ver4e30143/12.4/mac/26.6',
'fcplay':'https://support.apple.com/guide/final-cut-pro/ver90ba4ef0/12.4/mac/26.6',
'fcintro':'https://support.apple.com/guide/final-cut-pro/verb8fcfc133/12.4/mac/26.6',
'fccolor':'https://support.apple.com/guide/final-cut-pro/verca9e937d/12.4/mac/26.6',
'fcimport':'https://support.apple.com/guide/final-cut-pro/ver418155a4/12.4/mac/26.6',
'fcconnect':'https://support.apple.com/guide/final-cut-pro/ver7a77ef9e/12.4/mac/26.6',
'fcmain':'https://support.apple.com/guide/final-cut-pro/ver2a27194eb/12.4/mac/26.6',
'fcworkspace':'https://support.apple.com/guide/final-cut-pro/ver6b3626147/12.4/mac/26.6',
'fcadd':'https://support.apple.com/guide/final-cut-pro/ver9f5631358/12.4/mac/26.6',
'tahoe':'https://www.apple.com/os/macos/',
}
def doc(name):
 return page(name,pages[name])
def still(name,i=1):
 return fetch(f'{name}{i}.png',doc(name).select('img[src][alt]')[i]['src'])
if __name__=='__main__':
 for name in sys.argv[1:] or pages:
  if ':' in name:
   name,no=name.split(':');still(name,int(no));continue
  p=doc(name)
  if not p:continue
  print(p.title.text,flush=True)
  for i,node in enumerate(p.select('img[alt][src]')):
   if len(node['alt'])>38: print(i,node['alt'][:111].encode('ascii','ignore').decode())
  if not name.startswith('fc') and name not in ['tahoe','news2']:
   for i,node in enumerate(p.select('img[alt][src]')):
    if len(node['alt'])>57:
     still(name,i);break

