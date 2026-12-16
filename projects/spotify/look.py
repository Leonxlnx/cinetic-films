"""Early layout and composition checks at delivery geometry."""
from screens import *
SCENES=[search,scene_album,added,playlist,mixer,player]
def board(scenes=SCENES,prefix='a'):
    rows=[]
    for idx,fn in enumerate(scenes):
        c,a=new_canvas(1920,1080)
        fn(c)
        write(f'review/{prefix}-{idx}-{fn.__name__}.jpg',a,97)
        rows.append(cv.resize(a,(768,432),interpolation=cv.INTER_AREA))
    gutter=8
    board=np.full(((len(rows)+1)//2*440,1552,3),41,np.uint8)
    for i,b in enumerate(rows):
        x=i%2*776+4;y=i//2*440+4
        board[y:y+432,x:x+768]=b[:,:,:3]
    write(f'review/board-{prefix}.jpg',board,97)
if __name__=='__main__':board()
