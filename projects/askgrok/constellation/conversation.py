"""Independent, fictional launch-day conversation. The speaker indices match the portrait sheet."""
from dataclasses import dataclass

PEOPLE=('Eli','Maya','Ari','Ben','Dev','Tess','Ava','Leo','Kai','Liv','Finn','Nina','Noel','Jo','Bea','Sam')
BOT='Grok Bot'
TAG='@Grok Bot'

@dataclass(frozen=True)
class Message:
    user:int
    stamp:str
    text:str
    reactions:tuple=()
    @property
    def name(self):return PEOPLE[self.user] if self.user>=0 else BOT

def time(minute):
    return f'{8+minute//60}:{minute%60:02d} AM'

QUESTION=Message(2,time(74),TAG+' When are we launching?')
FIRST=Message(1,time(65),'Thursday?')
DAY=Message(0,time(66),'Friday works better.',(('up',4),))
HOUR=Message(1,time(67),'10 AM ET?',(('check',3),))
YES=Message(0,time(68),'Perfect.')
ANSWER=Message(-1,time(74),'Friday at 10 AM ET.')

# Each group is one plausible mini-thread. The graphics stay meaningful even
# through the peripheral motion. None of these invent another time or day.
RAW=(
 ((3,'The first cut is ready.','clap'),(8,'Could we open on the team?'),(3,'Good call.','up')),
 ((4,'Can you check the form?'),(5,'Works on mobile.','up'),(6,'Desktop too.','check')),
 ((13,'New copy in the doc.','heart'),(9,'I left a note.'),(11,'In the intro?'),(9,'Yes.')),
 ((14,'The portraits are in.','heart'),(15,'I like the new crop.'),(14,'I’ll use that one.')),
 ((6,'Anything left to review?'),(12,'The last paragraph.'),(6,'Done.','check')),
 ((7,'One last color pass.'),(10,'Keep the first blue.','up'),(7,'Updated.')),
 ((9,'Can we shorten the title?'),(5,'Try it without “new.”'),(9,'That fits.','heart')),
 ((12,'I’m on the help page.'),(8,'Want another pair of eyes?'),(12,'Please.','up')),
 ((11,'I added the captions.','check'),(4,'Can I see them?'),(11,'They’re in the folder.')),
 ((8,'I’ll cover support.'),(3,'Thank you.','heart'),(8,'Any time.')),
 ((5,'The copy is final.','clap'),(7,'I’ll update the site.')),
 ((10,'Which version goes live?'),(6,'The one with the new intro.'),(10,'Found it.','up')),
 ((14,'Ready for a sound check?'),(3,'Joining now.'),(13,'Me too.')),
 ((15,'Is the signup link live?'),(11,'It is.','check'),(15,'Thanks!')),
 ((4,'The screen reader test passed.','clap'),(9,'Nice work.'),(6,'Great news!','heart')),
 ((7,'Updated the team page.'),(13,'The photos look good.','heart'),(14,'Thanks.')),
 ((5,'Is the new icon in?'),(12,'Yes, check the header.'),(5,'There it is.')),
 ((10,'Need a hand?'),(15,'Can you check the links?'),(10,'On it.','up')),
 ((9,'A few more notes.','up'),(4,'I’ll pick those up.')),
 ((11,'Last line still wraps.'),(8,'Just fixed it.'),(11,'Much better.','check')),
 ((3,'The final export is up.'),(7,'I’ll share it.','up')),
 ((12,'Can we get a square crop?'),(14,'Sending one now.','heart')),
 ((6,'New translations are ready.'),(5,'I’ll check the layout.'),(6,'Thank you.')),
 ((13,'Release notes look good.','clap'),(10,'We’re all set.')),
 ((8,'Give the title some space.'),(9,'How’s that?'),(8,'Perfect.','heart')),
 ((15,'The signup page is ready.'),(3,'The link works.','check')),
 ((4,'The small layout is in.'),(11,'Fits on my phone.','up')),
 ((10,'I’m reviewing the inbox.'),(13,'I’ll take the docs.')),
 ((14,'Use the close crop.'),(6,'Looks much clearer.','up')),
 ((7,'The post is in drafts.'),(9,'I’ll take a look.')),
)

# Continuous channel order. All 81 supporting posts follow Eli's approval and
# precede Ari's question. Keep an individual mini-thread on the same minute.
MINUTES=(8,)*4+(9,)*5+(10,)*5+(11,)*5+(12,)*5+(13,)*6

def conversation(i):
    group=RAW[i]
    return tuple(Message(row[0],time(60+MINUTES[i]),row[1],
                        ((row[2],1+(i*3+j)%5),) if len(row)>2 else ())
                 for j,row in enumerate(group))
THREADS=tuple(conversation(i) for i in range(len(RAW)))
REPLIES=tuple(msg for thread in THREADS for msg in thread)
CHANNEL_ORDER=(FIRST,DAY,HOUR,YES,*REPLIES,QUESTION,ANSWER)
assert len(REPLIES)==81 and len(MINUTES)==len(THREADS)
assert tuple(m.stamp for m in CHANNEL_ORDER)==tuple(sorted(m.stamp for m in CHANNEL_ORDER))
