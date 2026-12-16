from collect import *
jet='https://raw.githubusercontent.com/JetBrains/JetBrainsMono/master/'
fetch(jet+'fonts/ttf/JetBrainsMono-Regular.ttf','mono.ttf')
fetch(jet+'OFL.txt','mono-ofl.txt')
for key in ('app-settings-slider','app-drag','app-mic','arrow-up','navigation-home-filled','navigation-library'):
    ref='https://learn.chatgpt.com/images/codex/icons/'+key+'.svg'
    fetch(ref,key+'.svg')
print((RAW/'mono-ofl.txt').read_text('utf8')[:228])
if __name__=='__main__':
    from tiles import build
    build()
