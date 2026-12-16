from pathlib import Path
import sys,subprocess,re,html,json
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from PIL import Image,ImageDraw
BASE=ROOT/'research'
def get(url,path):
 if path.exists():return True
 cmd=['curl.exe','--fail','-sSL','--max-time','20','-A','AlpineLight/1.0 (Wikimedia Commons attribution study)','-o',str(path),url]
 return subprocess.run(cmd).returncode==0
def run(urls,tag='a'):
 data={}
 image=Image.new('RGB',(1260,260*((len(urls)+2)//3)),(13,16,19));p=ImageDraw.Draw(image)
 for j,url in enumerate(urls):
    i=tag+'%02d'%j
    dest=BASE/(i+'.html')
    if not get(url,dest):continue
    s=dest.read_text('utf8')
    match=re.search(r'<meta property="og:image" content="([^"]+)',s)
    orig=re.search(r'class="fullImageLink".*?<a href="([^"]+)',s,re.S)
    print(i,match[1][:78] if match else 'unknown',flush=True)
    if not match:continue
    pic=html.unescape(match[1])
    data[i]=dict(source=url,image=pic,original=html.unescape(orig[1]) if orig else None)
    if not get(pic,BASE/(i+'.jpg')): continue
    budget(ROOT)
    try:
        with Image.open(BASE/(i+'.jpg')) as a:
            a.thumbnail((416,230),Image.Resampling.LANCZOS)
            x=420*(j%3);y=260*(j//3)
            image.paste(a,(x+(420-a.width)//2,y+(230-a.height)//2))
            p.text((x+3,y+233),i+'    '+url.split('%3A')[-1][:50],fill=(229,232,235))
    except Exception as e: print(e)
    (BASE/(tag+'.json')).write_text(json.dumps(data,indent=2),'utf8')
    image.save(BASE/(tag+'.jpg'),quality=94)
if __name__=='__main__':run(["https://commons.wikimedia.org/wiki/File%3AFitz_Roy%2C_El_Chalten%2C_Patagonia.jpg","https://commons.wikimedia.org/wiki/File%3ARiffelsee.JPG","https://commons.wikimedia.org/wiki/File%3AFitz_Roy_Peak_Fitz_Roy_Trail_Parque_Nacional_Los_Glaciares_El_Chalten_Argentina.jpg","https://commons.wikimedia.org/wiki/File%3AMatterhorn_2026-07-13.jpg","https://commons.wikimedia.org/wiki/File%3AReflection_Pond_is_a_popular_spot_to_capture_a_mirror_image_of_Denali_%282d26d223-1dd8-b71c-07c9-23f9b774bbb9%29.jpg","https://commons.wikimedia.org/wiki/File%3AMoraine_Lake%2C_Banff_-_Flickr_-_Jaykhuang.jpg","https://commons.wikimedia.org/wiki/File%3ACanada_-_Alberta_-_Banff_National_Park_-_Moraine_Lake.jpg","https://commons.wikimedia.org/wiki/File%3AMoraine_Lake_Canada.jpg","https://commons.wikimedia.org/wiki/File%3AMoraine_Lake_%283866528154%29.jpg","https://commons.wikimedia.org/wiki/File%3AMoraine_Lake_near_lake_Louise%2C_Alberta_%2820030080612%29.jpg","https://commons.wikimedia.org/wiki/File%3AView_of_Wonder_Lake_and_its_surrounding_mountains_in_Denali_National_Park_in_late_June%2C_2017._%28bd44780c-93e9-42a6-bc92-905b78868472%29.JPG","https://commons.wikimedia.org/wiki/File%3AMount_Bowlen_from_Moraine_Lake_at_dusk_in_late_fall.jpg"])
