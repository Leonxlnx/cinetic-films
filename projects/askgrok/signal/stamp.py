from machine import *
def poster():
    with Engine(1920,1080) as studio:
        shot=studio.pose('plate',1114)
        texture("stamp",shot)
        img(shot).resize((960,540),Image.Resampling.LANCZOS).save(D/'art.jpg',quality=97,subsampling=0)
if __name__=='__main__':poster()
