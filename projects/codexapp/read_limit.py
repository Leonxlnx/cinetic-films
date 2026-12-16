from read_audit import *
windows={
 1694: [1768,1806,1845],
 2044: [2046,2075,2102],
 2329: [2368,2413,2457],
}
for fmt in ('final','preview'):
    proof('reads-in-'+fmt,fmt,list(windows),windows=windows)
