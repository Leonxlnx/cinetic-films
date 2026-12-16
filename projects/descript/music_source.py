from gather import *
WANTED=['funk-trunk','turning-up','new-starts-beat','soul-sync','ease-back']

def selected(handles):
    for track in soup('cc-by.html').select('.play-item'):
        info=json.loads(track['data-track-info'])
        if info['handle'] not in handles:continue
        slug=info['handle']
        try:
            p=page(info['url'],slug)
            tags=[a['href'] for a in p.select('a[href]') if 'creativecommons.org/licenses/' in a['href']]
            print(info['title'],tags)
            if not any(t.rstrip('/')=='https://creativecommons.org/licenses/by/4.0' for t in tags):continue
            fetch(info['fileUrl'],S/(slug+'.mp3'))
        except Exception as e:print(e)
if __name__=='__main__':selected(sys.argv[1:] or WANTED)

