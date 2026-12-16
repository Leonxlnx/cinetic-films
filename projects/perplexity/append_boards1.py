from pathlib import Path
p=Path("boards.py");s=p.read_text(encoding="utf-8-sig")
s=s.replace('if __name__=="__main__":','''def study_a(ed):
    page(ed,'study-a',series('study',[1190,1278,1369,1387,1443,1517,1595,1684,1754,1810]),width=607,native=[3,8])
if __name__=="__main__":''')
p.write_text(s,encoding="utf-8")
