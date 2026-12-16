"""Check transient clarity through the first physical cut before and after the shutter fix."""
from native_qc import *
out=S/sys.argv[1]
numbers=list(range(1344,1356))
rows=details(out/'seam.mp4',numbers,{'seam-crops':[(1348,961,548)]},set(numbers))
with (S/'hard-pass'/'track.csv').open() as fp:
    rd=csv.reader(fp);header=next(rd)
    original=[tuple(map(float,r)) for r in rd if int(r[0]) in numbers]
with (out/'track.csv').open('w',newline='') as fp:
    wr=csv.writer(fp);wr.writerow(header);wr.writerows(rows)
for data in [original,rows]:
    cur=np.asarray(data);index=np.where(cur[:,0]==1350)[0][0]
    change=cur[index,-2:]/(.5*(cur[index-1,-2:]+cur[index+1,-2:]))
    print('film frame 1350 local detail ratios',np.round(change,3).tolist(),flush=True)
sheet=np.full((2*202+5,4*322+15,3),23,'uint8')
sheet[:202]=cv.imread(str(S/'hard-pass'/'tape.png'))[207:409]
sheet[207:]=cv.imread(str(out/'seam-crops.png'))
cv.imwrite(str(out/'compare.png'),sheet)
