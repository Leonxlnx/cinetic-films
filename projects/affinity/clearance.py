"""Repeat selected still and mathematical checks on the final practical design.

For isolated setup proofs, no movie encoder is used. Even the native patches
and small mobile stills are batched together in the shared resource queue.
"""
import bench as b
import os,json
import headlines,optics
import readout,joins,phone
from film import DRIVERS

FAST=(438,457,504,620,729,860,862,1157,1235,1174,1996,2064,2112,2292)
CHANGES='372,397.56,402,448,496,510,591,681,735,747,750,830,840,845,849,864,870,915,930,952.1,1000,1076,1098,1110,1184,1214,1287,1410,1543,1662,1889,1929,1968,2014,2118,2218,2259,2354,2357,2388,2511,2542,2592'

def controls():
 b.budget()
 checks=headlines.text_audit()
 b.write('tests/editorial-bounds.json',checks)
 assert all((b.P/(name+'.py')).is_file()for name in DRIVERS)
 b.budget()
 readout.examine(set(FAST))
 b.budget()
 checks=joins.inspect(CHANGES,448)
 print('Strongest change at the joints',max(checks,key=lambda r:r['mean']),flush=True)
 b.budget()
 phone.probe(1280)
 b.budget()
 print('Checks done',b.utc(),flush=True)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 controls()
