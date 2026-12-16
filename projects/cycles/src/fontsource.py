"""Retrieve the unmodified monospaced face used for the example pull request body, including its license."""
from obtain import *
src='https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/'
if __name__=='__main__':
 for name,filename in [('PlexMono-Regular.ttf','IBMPlexMono-Regular.ttf'),('Plex-OFL.txt','OFL.txt')]:
  data=get(name,src+filename,assets)
  assert data[:4]==b'\x00\x01\x00\x00' if name.endswith('.ttf') else b'IBM Corp.' in data
