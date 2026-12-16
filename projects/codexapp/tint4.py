from tintstudy import *
B=source('tint_b.test')
F=source('tint_f.test')
G=F.replace('.714*(da+db)','.599*(da+db)').replace('.014+.021*h','.016+.017*h+.008*dot(sun(),g)').replace('-.14,-.014,.171','-.143,-.016,.161').replace('.178,.26,.294','.287,.396,.497')
picture_study('tint-d',[B,F,G],[45,101,1046,1257],416,True,(1058,540,1533,982))
save(SEE/'tint-d-version.json',{'b':B,'f':F,'g':G})
