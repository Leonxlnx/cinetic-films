from pathlib import Path
p=Path("boards.py");s=p.read_text(encoding="utf-8-sig")
s=s.replace('if __name__=="__main__":','''def closing_a(ed):
    page(ed,'return-a',series('return_to_subject',[1865,1922,1995,2075,2102,2150,2235,2317]),width=569,native=[5])
if __name__=="__main__":''')
p.write_text(s,encoding="utf-8")
