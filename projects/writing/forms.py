"""Audit the actual HarfBuzz/Skia runs. There is deliberately no OS fallback."""
from inputs import *
from receipt import save
from fontTools.ttLib import TTFont
import ink as g
import uharfbuzz as hb

def check():
    import mac,text,signature,opening,turn,cover
    from master import FONT_NAMES
    runs={}
    faces={}
    for key in FONT_NAMES:
        path=g.A/(key+'.ttf')
        with TTFont(path) as tt:
            n=tt['name']
            fields=dict(family=n.getDebugName(16)or n.getDebugName(1),style=n.getDebugName(17)or n.getDebugName(2),
                        full_name=n.getDebugName(4),weight=tt['OS/2'].usWeightClass,sha256=digest(path))
            if 'Inter'not in fields['full_name']:raise ValueError((key,fields))
            faces[key]=fields
        runs[key]=set()
    original_shape=g.shape
    def track(s,key,spacing):
        if key not in runs:raise ValueError(('Unexpected family',key))
        if s:runs[key].add(s)
        return original_shape(s,key,spacing)
    g.shape=track
    # Drawing the real interface captures all of the toolbar, panel and text.
    for draw in (mac.panel,mac.document,mac.reading,mac.result_panel):draw()
    from paragraph import Lines,Entries,Body,Tracking
    for s in Lines:track(s,Body,Tracking)
    for _,left,right,*_ in Entries:
        if left:track(left,Body,Tracking)
        if right:track(right,Body,Tracking)
    for name in text.HEADS:track(name,'Semibold',text.HEAD_LS)
    for name,key,spacing in signature.TYPE.values():track(name,key,spacing)
    for k in ('okay','back','and','forth'):track(*opening.lead_forms[k])
    track(turn.WORD,'Display',-.024)
    track('Right.','Semibold',-.028)
    track(*cover.FORMS['wide'])
    track('Apple Intelligence','Semibold',-.022)
    g.shape=original_shape
    report={}
    for key,labels in runs.items():
        font,sk,em=g.face(key)
        glyphs=set()
        problems=[]
        for s in sorted(labels):
            buf=hb.Buffer()
            buf.add_str(s)
            buf.guess_segment_properties()
            hb.shape(font,buf,{'kern':True,'liga':True})
            ids=[p.codepoint for p in buf.glyph_infos]
            if 0 in ids:problems.append(s)
            glyphs.update(ids)
        if problems:raise ValueError(('Missing glyphs',key,problems))
        report[key]=dict(**faces[key],run_count=len(labels),glyph_ids=sorted(glyphs),missing=problems,strings=sorted(labels))
    dest=V/'forms.json'
    save(dest,report)
    for k,item in report.items():print(k,item['full_name'],item['run_count'],'runs',len(item['glyph_ids']),'glyphs')
    return report
if __name__=='__main__':check()

