from pathlib import Path
import sys, json
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import guard
guard.gentle()
sys.path.insert(0,str(R.parents[1]/'work'/'nine'))
import detail
ranges={
 '2': [ (20,45,5),(92,104,1),(235,259,2),(310,325,3)],
 '6': [ (116,145,3),(351,366,1),(366,384,2)],
 '7': [ (45,67,3),(67,87,1),(344,350,1),(530,550,4),(710,730,4)]}
for num,steps in ranges.items():
 guard.budget(R,10)
 detail.sheet(num,steps,width=204,cols=6,target=R/'review'/f'steps{num}.jpg')
 detail.inspect(num,steps)

