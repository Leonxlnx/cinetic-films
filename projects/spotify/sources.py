"""Refresh the isolated press references. No Spotify catalog data is requested or stored."""
import sys
import hashlib, json
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent))
import guard
guard.gentle()
import requests
from PIL import Image
BASE='https://storage.googleapis.com/pr-newsroom-wp/1/'
SOURCE={
    'reference/add.png':BASE+'2023/02/Static-Asset.png',
    'reference/now.png':BASE+'2020/11/Newsroom-Press-image-1920x1080-3-phones-NPV-2023.png',
    'reference/music.png':BASE+'2020/11/Newsroom-Press-image-1920x1080-3-phones-only-music-2023.png',
    'media/DMSans.ttf':'https://raw.githubusercontent.com/google/fonts/main/ofl/dmsans/DMSans%5Bopsz,wght%5D.ttf',
    'media/OFL.txt':'https://raw.githubusercontent.com/google/fonts/main/ofl/dmsans/OFL.txt',
    'reference/mix.jpg':BASE+'2025/08/Enabling-mixing-scaled.jpg',
    'reference/mix-controls.png':BASE+'2025/08/FTR_header_2-1440x733.png',
    'reference/smart.jpg':BASE+'2026/02/How-To_-Smart-Reorder-scaled.jpg',
    'media/logo.png':BASE+'2023/05/Spotify_Full_Logo_RGB_Green.png',
    'media/mark.png':BASE+'2023/05/Spotify_Primary_Logo_RGB_Green.png',
}
if __name__=='__main__':
    r=requests.Session()
    rec={}
    for path,url in SOURCE.items():
        p=H/path
        if not p.exists():
            a=r.get(url,timeout=12)
            if a.status_code!=200:
                print(a.status_code,url)
                continue
            p.write_bytes(a.content)
        rec[path]=dict(url=url,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        if p.suffix in ('.jpg','.png','.webp','.avif'):
            im=Image.open(p)
            print(p.name,im.size,im.mode)
    (H/'reference/files.json').write_text(json.dumps(rec,indent=2))
