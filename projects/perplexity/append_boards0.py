from pathlib import Path
p=Path("boards.py");s=p.read_text(encoding="utf-8-sig")
s=s.replace('if __name__=="__main__":','''def computer_a(ed):
    page(ed,'computer-a',series('computer',[812,848,879,964,1037,1107,1136,1184]),width=596,native=[4,5])
if __name__=="__main__":''')
p.write_text(s,encoding="utf-8")
