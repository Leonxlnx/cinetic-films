from obtain import *
def icons():
 urls=links(cache('intercom'),'.svg')
 for i,slug in {1:'triage',3:'requests',7:'issues',8:'cycles',17:'intelligence',30:'github'}.items():
  try:
   u=urls[i].split('?')[0];d=get('glyph-'+slug+'.svg',u)
   print(slug,d[:310])
  except Exception as e:print(e)
 for slug,url in [('intercom-page',linear+'integrations/intercom'),('shortcuts',linear+'shortcuts'),('redesign',linear+'now/how-we-redesigned-the-linear-ui')]:
  try:
   q=page(slug,url)
   urls=links(q,'.svg')
   print(slug,len(urls),urls[:3],[u for u in links(q) if 'intercom' in u.lower() and u.endswith(('.svg','.png'))][:3])
  except Exception as e:print(e)
if __name__=='__main__':icons()
