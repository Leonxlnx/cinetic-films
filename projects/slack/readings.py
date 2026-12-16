"""Pair the two edges of each editorial read and inspect the native contacts.

Resequence existing PNG strips from review.py. This program never decodes
the movie, rescales a crop or changes a review measurement.
"""
from pathlib import Path
import sys
import json

D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from PIL import Image, ImageDraw

PROOF = D/'reports'/'master'
OUT = D/'proof'
BG = (31,21,32)
INK = (235,233,238)


def load(name):
    return json.loads(Path(name).read_text('utf-8-sig'))


def tile(name, rows):
    exemplar = rows[0][0][0]
    w,h = exemplar.size
    dx,dy = w+4,h+24
    board = Image.new('RGB',(dx*len(rows[0])-4,dy*len(rows)),BG)
    caption = ImageDraw.Draw(board)
    for r,row in enumerate(rows):
        for i,(pic,title) in enumerate(row):
            assert pic.size == exemplar.size
            top,left = dy*r,dx*i
            board.paste(pic,(left,top))
            caption.text((left+6,top+h+4),title,INK)
    board.save(OUT/(name+'.png'),compress_level=2)


class Index:
    def __init__(self):
        self.report = load(PROOF/'report.json')
        assert not self.report['errors']
        self.spreads = self.report['sheets']

    def image(self, frame, point=None):
        def available(item):
            if frame not in item['frames_in_reading_order']:
                return False
            if point is None:
                return item['file'].startswith('strip-')
            return item.get('center') == point[0] and item.get('point') == point[1:]
        candidates = [s for s in self.spreads if available(s)]
        item = min(candidates,key=lambda s:abs(s['center']-frame))
        seq = item['frames_in_reading_order']
        cols = item['cols']
        rows = (len(seq)+cols-1)//cols
        pos = seq.index(frame)
        r,i = divmod(pos,cols)
        with Image.open(PROOF/item['file']) as image:
            dx,dy = image.width//cols,image.height//rows
            left,top = i*dx+2,r*dy+2
            return image.crop((left,top,left+dx-4,top+dy-4)).copy()

    def reads(self):
        plan = load(D/'edit.json')
        cues = [e for e in plan if e.get('line')]
        for first in range(0,len(cues),10):
            cards = []
            for beat in cues[first:first+10]:
                a,b = beat['readable'],beat['read_until']-1
                cards.extend(((self.image(a),f'In {a}'),(self.image(b),f'Through {b}')))
            rows = [cards[i:i+4] for i in range(0,len(cards),4)]
            tile(f'read-native-{1+first//10}',rows)

    def contacts(self):
        moments = load(D/'details.json')
        for first in range(0,len(moments),5):
            cards = []
            for item in moments[first:first+5]:
                f,x,y = item
                row = []
                for k in (-3,-1,0,1,3):
                    label = f'{f+k}' if k else f'{f}   x{x}   y{y}'
                    row.append((self.image(f+k,item),label))
                cards.append(row)
            tile(f'detail-native-{1+first//5}',cards)


if __name__ == '__main__':
    guard.budget(D,10)
    pages = Index()
    pages.reads()
    pages.contacts()
