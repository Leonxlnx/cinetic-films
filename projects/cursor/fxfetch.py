from fetch import *
def download(i):
    url='https://mixkit.co/free-sound-effects/download/'+str(i)+'/?context=item+grid'
    txt=read(grab(url,f'refs/take-{i}.html'))
    urls=re.findall(r'https://[^"\s<]*?\.wav',txt)
    if urls:
        return grab(urls[0],f'sound/take-{i}.wav')
    print(txt[:420])
if __name__=="__main__":
    for key in sys.argv[1:]:
        try:download(int(key))
        except Exception as e:print(e)
