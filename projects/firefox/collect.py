from source import *
def music(name):
    if (ROOT/'refs'/(name+'.html')).exists():
        pg=entries(name)
    else:
        pg=page(pages.get(name,fma+'drum-bass-instrumentals/'+name+'/'),name)
    if not any('/licenses/by/4.0' in e.get('href','') or '/publicdomain/zero/' in e.get('href','') for e in pg.find_all('a')):
        print('License unknown',name)
        return
    matches=re.findall(r'https://files.freemusicarchive.org/[^\"\'\s]+.mp3',str(pg).replace('\\/','/'))
    if matches: grab(matches[0],'music/'+name+'.mp3')
def movie(name):
    pg=entries(name)
    url=[a['href'] for a in pg.find_all('a',href=True) if '.mp4' in a['href']][-1]
    grab(url,'files/'+name+'.mp4',timeout=40)
def moz(k):
    root='https://www.firefox.com/en-US/'
    slug={'design':'blog/new-firefox-design-is-here/', 'compare':'blog/split-view/','fresh':'blog/new-firefox-design/','sidebar':'features/sidebar-browser/','release':'firefox/157.0/releasenotes/','later':'firefox/160.0/releasenotes/'}[k]
    pg=page(root+slug,k)
    for i,elm in enumerate(pg.find_all('img')):
        if elm.get('src'): print(i,elm.get('alt','-')[:80],elm['src'][:130])
if __name__=='__main__':
    for key in sys.argv[1:]:
        fn,k=key.split(':')
        try:globals()[fn](k)
        except Exception as e: print(k,repr(e),flush=True)

