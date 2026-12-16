from collect import fetch
from base import *
text=fetch('https://raw.githubusercontent.com/rsms/inter/master/LICENSE.txt','inter-ofl.txt')
print(text.read_text('utf8')[:136])
