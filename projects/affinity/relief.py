"""Register the two revised passages and check the paper proof independently."""
import bench as b
import os,json
import measure,scorecard,joins,readout,phone,optics,sheet,regroup
from board import contact

def timed():
 regroup.common()
 measure.balance()
 measure.proof()
 b.budget()
 scorecard.chart()
 b.budget()
 contact('cut','selected',[625,633,637,645,650,656,663,667,674,681,692,704],416,3)
 contact('cut','receipt',[1191,1193,1198,1203,1206,1210,1214,1219,1226],512,3)
 b.budget()
 joins.inspect('617,625,636,647,655,685,711,1192,1193,1218,1678,2384,2509,2540,2592',416)
 readout.examine({620,667,729,1204,1678})
 b.budget()
 optics.each()
 optics.trace()
 sheet.verify()
 b.budget()
 phone.probe()
 if __debug__:print('Inspections finished.',b.utc(),flush=True)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 timed()
