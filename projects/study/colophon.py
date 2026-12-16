"""Independent feature title. The illustrated tool icon stays with Study."""
from paper import *
import chat
def options(c,n):
    c.clear(color(WHITE))
    if n==0:
        chat.page_icon(c,410.,539.,4.94)
        text(c,'Study mode',641.,342.,183.,BLACK,'Semibold',-.025)
        text(c,'in ChatGPT',642.,582.,141.,BLACK,'Text',-.025)
    if n==1:
        chat.page_icon(c,960.,398.,2.71)
        text(c,'Study mode in ChatGPT',958.,571.,135.,BLACK,'Display',-.025,.5)
    if n==2:
        chat.page_icon(c,338.,417.,3.509)
        text(c,'Study mode',520.,325.,217.,chat.PEN,'Semibold',-.025)
        text(c,'in ChatGPT',965.,594.,167.,BLACK,'Text',-.025,.5)
    if n==3:
        chat.page_icon(c,233.,537.,2.509)
        text(c,'Study mode in ChatGPT',365.,486.,124.,BLACK,'Display',-.025)
    if n==4:
        chat.page_icon(c,960.,268.,2.449)
        text(c,'Study mode',960.,413.,177.,BLACK,'Semibold',-.025,.5)
        text(c,'in ChatGPT',960.,649.,124.,BLACK,'Text',-.025,.5)
    if n==5:
        chat.page_icon(c,499.,395.,2.088)
        text(c,'Study mode in',611.,342.,123.,chat.PEN,'Book',-.022)
        text(c,'ChatGPT',960.,531.,245.,BLACK,'Display',-.025,.5)
