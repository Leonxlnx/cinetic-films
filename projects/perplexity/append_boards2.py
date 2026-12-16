from pathlib import Path
p=Path("boards.py");s=p.read_text(encoding="utf-8-sig")
s=s.replace('if __name__=="__main__":','''def split_c(ed):
    page(ed,'split-c',series('computer',[1088,1105,1120,1133])+series('study',[1597,1777]),width=564)
def end_a(ed):
    page(ed,'end-a',series('finale',[2377,2432,2454,2483,2508,2528,2542,2600]),width=584,native=[1,2,4,5,7])
if __name__=="__main__":''')
p.write_text(s,encoding="utf-8")
