import sys, math
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.areaPen import AreaPen
from fontTools.misc.transform import Transform
from shapely.geometry import LineString, Polygon, MultiPolygon
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shapely import affinity

src, dst = sys.argv[1], sys.argv[2]
f = TTFont(src)
gs = f.getGlyphSet()
cmap = f.getBestCmap()
W = 88          # stroke width, measured from l / I / period
SB = 52         # side bearing used throughout the font

def catmull(pts, n=12):
    """Smooth a hand-placed polyline through its points."""
    if len(pts) < 3: return pts
    p = [pts[0]] + pts + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i-1], p[i], p[i+1], p[i+2]
        for k in range(n):
            t = k / n
            t2, t3 = t*t, t*t*t
            out.append(tuple(0.5*((2*p1[j]) + (-p0[j]+p2[j])*t + (2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2 + (-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in (0, 1)))
    out.append(pts[-1])
    return out

def stroke(pts, smooth=False, w=W):
    if smooth: pts = catmull(pts)
    return LineString(pts).buffer(w/2, quad_segs=16, cap_style="round", join_style="round")

def arc(cx, cy, r, a0, a1, n=48, ry=None):
    ry = ry or r
    return [(cx + r*math.cos(math.radians(a0 + (a1-a0)*i/n)), cy + ry*math.sin(math.radians(a0 + (a1-a0)*i/n))) for i in range(n+1)]

def gbounds(name, t):
    bp = BoundsPen(gs); gs[name].draw(TransformPen(bp, t)); return bp.bounds

# Outer contours in this font: check winding so new contours match.
ap = AreaPen(gs); gs[cmap[ord('l')]].draw(ap)
outer_cw = ap.value < 0

B, XH, CAP = 110, 525, 655   # visual baseline, x-height and cap height

S = cmap[ord('S')]; Sb = gbounds(S, Transform())
comma = cmap[ord(',')]; cb = gbounds(comma, Transform())
period = cmap[ord('.')]; pb = gbounds(period, Transform())
slash = cmap[ord('/')]; sb = gbounds(slash, Transform())

def comma_up(dx=0):          # right quote: the font's own comma, raised
    return ('g', comma, Transform().translate(dx, 668 - cb[3]), False)
def comma_turned(dx=0):      # left quote: the comma turned 180 degrees
    cx, cy = (cb[0]+cb[2])/2, (cb[1]+cb[3])/2
    h = cb[3] - cb[1]
    t = Transform().translate(cx + dx, 668 - h/2).rotate(math.pi).translate(-cx, -cy)
    return ('g', comma, t, False)

cxS = (Sb[0]+Sb[2])/2
G = {
 'exclam':      (0x21, [stroke([(0, CAP), (-4, 300)]),
                        ('g', period, Transform().translate(-2 - (pb[0]+pb[2])/2, B + 17 - pb[1]), False)]),
 'quotedbl':    (0x22, [stroke([(0, CAP), (3, 505)]), stroke([(125, CAP-4), (127, 508)])]),
 'numbersign':  (0x23, [stroke([(95, 140), (140, 600)]), stroke([(250, 135), (296, 596)]),
                        stroke([(25, 262), (375, 268)]), stroke([(45, 466), (398, 470)])]),
 'dollar':      (0x24, [('g', S, Transform(), False),
                        stroke([(cxS+4, Sb[3]+55), (cxS-4, Sb[1]-55)])]),
 'quotesingle': (0x27, [stroke([(0, CAP), (3, 505)])]),
 'asterisk':    (0x2A, [stroke([(0, 640), (2, 410)]), stroke([(-100, 585), (100, 465)]), stroke([(-100, 467), (100, 583)])]),
 'less':        (0x3C, [stroke([(300, 560), (30, 378), (296, 196)])]),
 'greater':     (0x3E, [stroke([(30, 560), (300, 378), (34, 196)])]),
 'at':          (0x40, [stroke(arc(-35, 385, 105, 0, 360), w=76),
                        stroke(catmull([(95, 492), (95, 335), (118, 284), (168, 268), (228, 288), (268, 330)])
                               + arc(0, 385, 285, 0, 300, ry=272)[1:], w=76)]),
 'bracketleft': (0x5B, [stroke([(205, 662), (82, 660), (80, 48), (205, 46)])]),
 'backslash':   (0x5C, [('g', slash, Transform().translate(sb[0]+sb[2], 0).scale(-1, 1), True)]),
 'bracketright':(0x5D, [stroke([(30, 662), (153, 660), (155, 48), (30, 46)])]),
 'asciicircum': (0x5E, [stroke([(30, 500), (150, 652), (272, 502)])]),
 'underscore':  (0x5F, [stroke([(0, -8), (430, -12)])]),
 'grave':       (0x60, [stroke([(0, 662), (78, 568)])]),
 'braceleft':   (0x7B, [stroke([(215, 664), (150, 640), (132, 540), (128, 420), (60, 360), (128, 300), (132, 180), (150, 70), (215, 46)], smooth=True)]),
 'bar':         (0x7C, [stroke([(0, 700), (3, 15)])]),
 'braceright':  (0x7D, [stroke([(40, 664), (105, 640), (123, 540), (127, 420), (195, 360), (127, 300), (123, 180), (105, 70), (40, 46)], smooth=True)]),
 'asciitilde':  (0x7E, [stroke([(x, 385 + 42*math.sin((x/330)*2*math.pi)) for x in range(0, 331, 15)], smooth=True)]),
 'quoteleft':   (0x2018, [comma_turned()]),
 'quoteright':  (0x2019, [comma_up()]),
 'quotedblleft':(0x201C, [comma_turned(), comma_turned(125)]),
 'quotedblright':(0x201D, [comma_up(), comma_up(125)]),
}

order = list(f.getGlyphOrder())
for name, (cp, parts) in G.items():
    assert cp not in cmap, (name, hex(cp))
    shapes = unary_union([p for p in parts if not isinstance(p, tuple)])
    glyphs = [p for p in parts if isinstance(p, tuple)]
    xs = []
    if not shapes.is_empty: xs += [shapes.bounds[0], shapes.bounds[2]]
    for _, g, t, _ in glyphs:
        b = gbounds(g, t); xs += [b[0], b[2]]
    dx = SB - min(xs)
    pen = TTGlyphPen(gs)
    if not shapes.is_empty:
        polys = shapes.geoms if isinstance(shapes, MultiPolygon) else [shapes]
        for poly in polys:
            poly = orient(affinity.translate(poly, dx, 0).simplify(0.8), sign=-1.0 if outer_cw else 1.0)
            for ring in [poly.exterior, *poly.interiors]:
                pts = [(round(x), round(y)) for x, y in ring.coords[:-1]]
                pen.moveTo(pts[0])
                for p in pts[1:]: pen.lineTo(p)
                pen.closePath()
    for _, g, t, flip in glyphs:
        tp = TransformPen(pen, Transform().translate(dx, 0).transform(t))
        gs[g].draw(ReverseContourPen(tp) if flip else tp)
    glyph = pen.glyph()
    glyph.recalcBounds(f['glyf'])
    adv = round(max(xs) + dx + SB)
    f['glyf'][name] = glyph
    order.append(name)
    f['hmtx'][name] = (adv, glyph.xMin)
    for t in f['cmap'].tables:
        if t.isUnicode() and (cp <= 0xFFFF or t.format in (12, 13)):
            t.cmap[cp] = name
f.setGlyphOrder(list(order))
f["glyf"].glyphOrder = list(order)

# Version bump
f['head'].fontRevision = 1.002
for r in f['name'].names:
    s = r.toUnicode()
    if r.nameID == 5: r.string = "Version 001.002"
    if r.nameID == 3: r.string = s.replace("03-10-2026", "12-06-2026")
f.save(dst)
print("added", len(G), "glyphs; outer_cw", outer_cw)
