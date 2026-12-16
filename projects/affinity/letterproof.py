"""The chosen display sans must read over the river and in small print."""
import bench as b
import skia as sk
import lettering as lt
def specimen():
 s=sk.Surface(1480,1090)
 c=s.getCanvas()
 fills=[0xffadf373,0xff121510,0xfff0f2ec,0xff095dff]
 ink=[0xff111510,0xfffbfff4,0xff101311,0xffffffff]
 tests=[('instrumentsans',{'wght':454},-.041),('schibstedgrotesk',{'wght':458},-.046),
        ('bricolagegrotesque',{'opsz':34,'wght':450},-.032),('inter',{'opsz':28,'wght':444},-.033)]
 for j,(f,a,tr)in enumerate(tests):
  c.drawRect(sk.Rect.MakeXYWH(0,272*j,1480,274),sk.Paint(Color=fills[j]))
  for k,(src,x,pos,sz,align)in enumerate([('in one Affinity file.',540,95,115,.5),('Tight',1240,87,74,.5),('More river, please.',308,215,59,.5),('Meander',806,214,92,.5),('Bends   1 / 4',1248,219,43,.5)]):
   shape=lt.shape(b.P/'assets'/(f+'.ttf'),src,axes=a,tracking=tr)
   run=shape.place(sz,x,pos+272*j,align=align,center_ink=True)
   c.drawPath(run.path,sk.Paint(AntiAlias=True,Color=ink[j]))
 s.makeImageSnapshot().save(str(b.P/'proof'/'fonts.png'),sk.kPNG)
if __name__=='__main__':specimen()
