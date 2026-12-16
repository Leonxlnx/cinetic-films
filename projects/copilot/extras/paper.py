"""Two sides. A self-contained, animated SVG poster. No dependencies."""
from math import cos, sin, pi


def fan(count):
    """Three cubic edges for each folded strip, in fractions along the spine."""
    if not isinstance(count, int) or count < 1:
        raise ValueError("Use a positive number of folds.")
    return [tuple((i + f) / count for f in (.108, .695, .892)) for i in range(count)]


def edge(u, side, flutter):
    """Interpolate cubic controls from chevron to open fan."""
    a = pi * (u - .5)
    b = sin(a * 2)
    x, y = 1101 + (u - .5) * 1140, 540 + 58*b
    z = 204 + 182*cos(a)
    h, k = 1100 + (u - .5)*1280 - .82*z, y + side*z
    closed = ((x, y), (.70*x+.30*h, .70*y+.30*k), (.22*x+.78*h, .30*y+.70*k), (h, k))
    x, y = 960 + (u - .5) * 806, 540 + 55*b
    h, k = 960 + 723*sin(a * .855), 540 + side * (61 + 353*cos(a))
    bend = (236 + 34*b) * side
    rise = 209 - 53*sin(a)**2
    opened = ((x,y), (x+bend,y+side*rise), (h-.48*bend-108*sin(a),k-side*76), (h,k))
    return [(u+(v-u)*flutter, a+(b-a)*flutter) for (u,a),(v,b) in zip(closed, opened)]


def path(a, b):
    def pair(point):
        return "%.3f,%.3f" % point

    def curve(points):
        return " C " + " ".join(map(pair, points))

    return "M "+pair(a[0])+curve(a[1:])+" L "+pair(b[3])+curve(b[-2::-1])+" Z"


def gradient(ink, margin):
    dark, body, light, specular = ink
    if margin:
        return [(0,dark), (.27,dark), (.85,body), (1,light)]
    return [(0,body), (.26,dark), (.63,body), (.92,light), (1,specular)]


def animate(attr, initial, target):
    """A real pause on each silhouette is built into these keyframes."""
    return (f'<animate attributeName="{attr}" dur="8s" repeatCount="indefinite" '
            f'values="{initial};{initial};{target};{target};{initial}" '
            'keyTimes="0;.19;.5;.71;1" calcMode="spline" '
            'keySplines="0 0 1 1;.57 0 .22 1;0 0 1 1;.57 0 .22 1"/>')


def print_svg(top, leaf, bottom, iris):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" '
           'viewBox="0 0 1920 1080">', '<title>Two sides</title>',
           '<rect width="100%" height="100%" fill="#080C10"/>']
    for side, shape, ink in ((-1, top, leaf), (1, bottom, iris)):
        for i, triplet in enumerate(shape):
            for margin in range(2):
                start, end = triplet[margin:margin+2]
                tag = "p%d_%d_%d" % (side, i, margin)
                a, b = [edge(v, side, 0) for v in (start, end)]
                c, d = [edge(v, side, 1) for v in (start, end)]
                attrs, changes = "", ""
                for attr, v, w in zip(("x1","y1","x2","y2"), (*a[0], *b[-1]), (*c[0], *d[-1])):
                    attrs += ' %s="%.3f"' % (attr, v)
                    changes += animate(attr, "%.3f" % v, "%.3f" % w)
                svg.append(f'<linearGradient id="{tag}" gradientUnits="userSpaceOnUse"{attrs}>')
                svg.append(changes)
                for pos, color in gradient(ink, margin):
                    svg.append(f'<stop offset="{pos}" stop-color="{color}"/>')
                svg.append('</linearGradient>')
                svg.append(f'<path d="{path(a,b)}" fill="url(#{tag})" stroke="url(#{tag})" stroke-width=".58">')
                svg.append(animate("d", path(a,b), path(c,d)))
                svg.append("</path>")
    return "\n".join(svg + ["</svg>"])
