from obtain import *
BANK='https://bigsoundbank.com/'
FOLIO={
 '2240':'glass-ball-bounce-1',
 '2842':'typewriter-key',
 '0362':'great-page-that-turns-1',
 '0025':'electronic-switch',
 '3063':'industrial-switch-3',
 '2650':'finger-on-smartphone',
 '0164':'turned-page'}
def effect(code):
 u=BANK+FOLIO[code]+'-s'+code+'.html'
 d=page('fx'+code,u)
 desc=raw('fx'+code)
 if 'CC0 (public domain)' not in desc or 'Free and royalty-free' not in desc:raise ValueError(('Not a CC0 item',code))
 p=re.search(r'"contentUrl":"(https://bigsoundbank\.com/UPLOAD/bwf-en/'+code+r'\.wav)"',d)
 if not p:raise ValueError(('No licensed master',code))
 data=get('fx'+code+'.wav',p[1],private,20000000)
 if data[:4] not in [b'RIFF',b'RF64']:raise ValueError('Not a wave')
 print(code,desc[1:48].encode('ascii','replace').decode(),'CC0',len(data),flush=True)
if __name__=='__main__':
 page('fxlicenses',BANK+'licenses.html')
 for c in sys.argv[1:] or list(FOLIO):
  try:effect(c)
  except Exception as e:print(e)
