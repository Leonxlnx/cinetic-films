"""Cursor • Make It Jump. Visible editorial reads, contacts and actions."""
from common import *
EDITS=[]
def b(f,k,label,motion,carry,photo,line=None,role=None,reading=None,feature=None):
    item=dict(frame=f,kind=k,label=label,motion=motion,carry=carry,sample=photo)
    if line:item.update(line=line,role=role)
    if reading:
        first,last=reading
        item['readable']=first
        item['read_until']=last
    if feature:item['feature']=feature
    EDITS.append(item)
def phrase(f,read,end,line,pose,label,motion,carry,role='promise',k='copy',feature=None):
    b(f,k,label,motion,carry,pose,line,role,(read,end),feature)
phrase(0,10,146,'In Cursor,',33,'A painted pointer pulls the name into view','imprint','the black pointer',role='name')
phrase(40,63,148,'the AI code editor,',101,'The name makes room for the category','open','the exact ink of the first words',role='category')
phrase(141,160,268,'your first line can be',201,'The editor line becomes a sentence','feed','the line of type')
phrase(205,209,303,'plain English.',263,'Monospaced words open into a reading face','swap','the contours of plain English')
phrase(296,330,490,'Make the words jump over the cursor.',371,'A sentence passes intact to the Agent input','request','the complete instruction',role='instruction')
b(387,'product','The Agent composer closes around the prompt','enclose','the exact instruction',445,feature='Agent')
b(479,'action','Send the instruction to Agent','submit','the arrow inside the field',489,feature='Agent')
phrase(495,510,602,'Agent finds the right files',553,'Agent reads the small project','search','the names of the source files',role='context',k='product',feature='Codebase search')
phrase(588,609,712,'and writes the animation.',653,'The motion is written as two calls in a JavaScript function','compile','the jump function',role='consequence',k='result',feature='Agent code changes')
b(667,'effect','The verb leaves the source and takes its place in the running line','place','the word jump',693)
b(716,'result','Words take turns clearing the arrow','vault','each word in the request',825,feature='Running preview')
phrase(903,929,1026,'Want a higher jump?',964,'One word rises into the question','interrupt','the height of the jump',role='revision')
phrase(1012,1031,1137,'Change one value.',1097,'The first height changes in the editor','replace','the two matching heights',role='manual edit',k='action',feature='Editor')
b(1101,'effect','The two function names and heights separate while the user clears the old return value','separate','the signed heights',1128)
phrase(1137,1147,1260,'Tab suggests the next edit.',1154,'The proposed height jumps from rise to fall and turns gray','vault','the proposed return height',role='prediction',k='product',feature='Cursor Tab')
b(1207,'product','The gray digits take their place in the real return call','return','the three gray digits',1223,feature='Inline suggestion')
b(1224,'action','Accept the corresponding number','apply','the end of the rise',1249,feature='Accept Tab suggestion')
b(1260,'result','A taller jump clears the pointer','vault','the new height in the running line',1295,feature='Running preview')
phrase(1310,1326,1440,'You can also edit by eye.',1398,'The last leap rolls the running sentence into a moving focus','find','the pointer at the word',role='alternative')
phrase(1427,1443,1558,'In Design Mode,',1511,'Activate Design in the browser','aim','the tip changes into a targeting cross',role='tool',k='product',feature='Cursor Browser')
phrase(1531,1562,1658,'point to a word.',1600,'Select only the word jump in the running line','select','the cross touches the word',role='precision',k='action',feature='Design Mode')
b(1629,'effect','The selected word carries the agent prompt','attach','the selected span',1651)
phrase(1660,1676,1841,'Add a splash of paint',1726,'A second request begins inside the selection','add','the same element reference',role='instruction')
phrase(1742,1758,1841,'when it lands.',1801,'Complete the request on contact','land','the request under the word',role='condition')
b(1831,'action','Send the element reference and request','submit','the selected word',1841,feature='Visual prompt')
phrase(1846,1861,1946,'Cursor edits the code',1896,'The selected span becomes a conditional edit','insert','the term jump in the new condition',role='mechanism',k='product',feature='Agent code changes')
phrase(1924,1946,2018,'behind that word.',1979,'The condition changes the landing of one word','turn','the revised jump function',role='target')
b(1995,'result','The actual edited word leaps alone','climb','the matched word',2016,feature='Running preview')
b(2034,'effect','Wet paint leaves the feet of the four letters','print','the fall ends on the baseline',2077)
b(2107,'effect','The paint opens a new reserve for the review','cut','the brush left by the word',2126)
phrase(2135,2154,2259,'Review the changes.',2211,'An added line appears as an inline change','inspect','the green line in the editor',role='control',k='product',feature='Inline diffs')
phrase(2243,2274,2389,'Keep the ones you like.',2314,'Keep the change that triggered the paint','confirm','the added source line',role='decision',k='action',feature='Keep')
b(2339,'result','The edit stays in the source','commit','the accepted line',2367,feature='Editor')
phrase(2376,2403,2517,'Then write the next line.',2458,'The next line rises across the screen','return','the phrase and its pointer',role='close')
b(2511,'brand','The final landing uncovers the original horizontal artwork','uncover','the last motion of the pointer',2616,reading=(2592,2700))
if __name__=="__main__":
    save('edit.json',EDITS)
    print(' '.join(d['line'] for d in EDITS if 'line' in d))
    print(len(EDITS),'beats')
