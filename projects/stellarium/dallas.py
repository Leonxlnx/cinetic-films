"""Source plates for the mirrored glass of the departure board."""
from inputs import *
from PIL import Image
BASE='https://commons.wikimedia.org/wiki/File:'
NAMES={'downtown':'Downtown_Dallas_at_dusk.jpg','day130':'View_of_the_Dallas,_Texas,_skyline,_taken_from_Reunion_Tower_LCCN2014632130.tif',
'day132':'View_of_the_Dallas,_Texas,_skyline,_taken_from_Reunion_Tower_LCCN2014632132.tif'}
def plate(key):
    u=BASE+NAMES[key]
    s=html('skyline' if key=='downtown' else key,u)
    urls=[a.get('href').split('?')[0] for a in s.select('.fullImageLink a')]
    url=urls[0] if key=='downtown' else urls[-1]
    about=' '.join(s.stripped_strings)
    print(key,url[:260],ascii(about[about.rfind('Public domain'):][:230]))
    if 'Public domain' not in about and 'no known copyright restrictions' not in about:raise ValueError('PD status needed')
    p=get(A/(key+'.jpg'),url,u,'Library of Congress / Carol M. Highsmith')
    with Image.open(p)as im:
        print(im.size)
        im.thumbnail((640,430));im.save(V/(key+'.jpg'),quality=94)
if __name__=='__main__':
    for key in sys.argv[1:] or NAMES:
        try:plate(key)
        except Exception as e:print(e)
