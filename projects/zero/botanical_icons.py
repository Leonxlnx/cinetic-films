"""Original botanical symbols shared by the rendered site and standalone page."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
import guard
guard.gentle()

def drawing(paths, weight=1.55, fill=False):
    mode='fill="currentColor"' if fill else f'fill="none" stroke="currentColor" stroke-width="{weight}" stroke-linecap="round" stroke-linejoin="round"'
    return f'<path {mode} d="{paths}"/>'

def svg(inner, width=32, height=32):
    return f'<svg aria-hidden="true" focusable="false" width="{width}" height="{height}" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg">{inner}</svg>'

def bloom(scale=1):
    return drawing('M16 26 C8 20 9 10 16 4 C23 10 24 20 16 26 Z M10 13 Q7 10 4 10 C3 18 7 24 16 26 C25 24 29 18 28 10 Q25 10 22 13 M5 18 Q2 16 1 17 C2 24 9 28 16 26 C23 28 30 24 31 17 Q30 16 27 18',1.45*scale)

BRAND=''.join(f'<g transform="rotate({a} 16 25)">'+drawing('M16 25 C7.4 18.5 9.2 9.8 16 3.4 C22.8 9.8 24.6 18.5 16 25 Z',fill=True)+'</g>' for a in (-58,-28,0,28,58))
BRAND=drawing('M16 24 C12.3 21.3 9.8 14.2 16 2.8 C22.2 14.2 19.7 21.3 16 24 Z M14.4 25.2 C7 24.3 2.2 17.5 3.9 8.6 C10.4 10.1 9.6 19.5 14.4 25.2 Z M17.6 25.2 C22.4 19.5 21.6 10.1 28.1 8.6 C29.8 17.5 25 24.3 17.6 25.2 Z M13 27.1 C5 29 1 24.1 .7 18 C7.3 19.8 5.3 24.4 13 27.1 Z M19 27.1 C26.7 24.4 24.7 19.8 31.3 18 C31 24.1 27 29 19 27.1 Z',fill=True)
BUD=drawing('M16 27 C6 24 7 12 16 4 C25 12 26 24 16 27 Z M16 27 Q20 17 10 14 M17 21 Q20 17 23 16 M9 26 Q11 29 16 29 Q21 29 23 26',1.62)
EXPAND=drawing('M6 26 L26 6 M8 6 L26 6 L26 24',2.45)
CLOSE=drawing('M7 7 L25 25 M7 25 L25 7',2)
ORBIT=drawing('M6 10 C-2 17 5 24 16 24 C28 24 35 15 24 10 M3 9 L8 9 L8 14',1.8)
PAUSE=drawing('M13.5 10 L13.5 18 M18.5 10 L18.5 18',2.25)
PLAY=drawing('M13 9 L21 14 L13 19 Z',fill=True)
ICONS={
    'BRAND':svg(BRAND),
    'BUD':svg(BUD),
    'OPEN':svg(bloom()),
    'EXPAND':svg(EXPAND),
    'ORBIT':svg(ORBIT+'<g class="pause">'+PAUSE+'</g><g class="play">'+PLAY+'</g>'),
    'PAUSE':svg(ORBIT+PAUSE),
    'START':svg(ORBIT+PLAY),
    'CLOSE':svg(CLOSE)
}
