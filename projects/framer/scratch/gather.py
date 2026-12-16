"""Private local copies of reference material for design and attribution."""
from pathlib import Path
import sys,hashlib,subprocess as sp,html,re,json
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base.parent))
import guard
guard.gentle()
D=base/'private';D.mkdir(exist_ok=True)
def get(name,url):
    path=D/name
    if not path.is_file():
        sp.run(['curl.exe','-fsSL','--max-time','50','--retry','1',url,'-o',str(path)],check=True)
    print(path.name,path.stat().st_size,hashlib.sha256(path.read_bytes()).hexdigest()[:10],flush=True)
    return path
def photo(name,stem):
    uri='https://commons.wikimedia.org/wiki/File:'+stem
    page=get(name+'.html',uri).read_text(encoding='utf-8')
    href=html.unescape(re.search(r'<a href="([^"]+)"[^>]*>Original file',page).group(1))
    print(name,href,flush=True)
    if 'creativecommons.org/publicdomain/zero/' not in page:raise ValueError('Check license.')
    pic=get(name+'.jpg',href)
    return pic
if __name__=='__main__':
    records={'publish1':'MgEz0Wr2D76kDz5zU8zENZ31i0.png','publish2':'U78Rh59N3uQ6EB8xy7B2xNUF9o.jpg','layers':'S9zounRUePKHNPN2kI93ExzXk.png','agent':'Jv6jhAHcolzN4FiRS77QLdkTs.png'}
    for k,v in records.items():
        try:get(k+Path(v).suffix,'https://framerusercontent.com/images/'+v)
        except Exception as e:print(e)
    for k,v in [('light','Antelope_canyon_(Unsplash).jpg'),('walls','Sandstone_Antelope_Canyon_(Unsplash).jpg')]:
        try:photo(k,v)
        except Exception as e:print(e)
