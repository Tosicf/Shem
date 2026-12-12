# -*- coding: utf-8 -*-
"""Read a CellDesigner SBML file and render an approximate preview (SVG),
plus report layout / consistency problems."""
import math, sys, html, io
import xml.etree.ElementTree as ET

CD = '{http://www.sbml.org/2001/ns/celldesigner}'
SB = '{http://www.sbml.org/sbml/level2/version4}'

import os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'д.xml')
svg_out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'tools', 'preview.svg')
tree = ET.parse(path)
root = tree.getroot()
model = root.find(SB + 'model')

# ---------------- collect aliases
aliases = {}
for a in root.iter(CD + 'speciesAlias'):
    b = a.find(CD + 'bounds')
    uv = a.find(CD + 'usualView')
    paint = uv.find(CD + 'paint').get('color') if uv is not None and uv.find(CD + 'paint') is not None else 'ffffffff'
    aliases[a.get('id')] = dict(species=a.get('species'), x=float(b.get('x')), y=float(b.get('y')),
                                w=float(b.get('w')), h=float(b.get('h')), paint=paint,
                                comp=a.get('compartmentAlias'))
species_cls = {}
for s in root.iter(SB + 'species'):
    ident = s.get('id')
    ext = s.find('{http://www.sbml.org/sbml/level2/version4}annotation')
    cls = 'SIMPLE_MOLECULE'
    nm = s.get('name') or ident
    name_in_identity = None
    ann = s.find(SB + 'annotation')
    if ann is not None:
        extn = ann.find(CD + 'extension')
        if extn is not None:
            si = extn.find(CD + 'speciesIdentity')
            if si is not None:
                c = si.find(CD + 'class')
                if c is not None:
                    cls = c.text.strip()
                nmn = si.find(CD + 'name')
                if nmn is not None and nmn.text:
                    name_in_identity = nmn.text
    species_cls[ident] = dict(cls=cls, name=name_in_identity or nm)

comps = []
for ca in root.iter(CD + 'compartmentAlias'):
    b = ca.find(CD + 'bounds')
    np_ = ca.find(CD + 'namePoint')
    comps.append(dict(id=ca.get('id'), compartment=ca.get('compartment'),
                      x=float(b.get('x')), y=float(b.get('y')), w=float(b.get('w')), h=float(b.get('h')),
                      nx=float(np_.get('x')) if np_ is not None else None,
                      ny=float(np_.get('y')) if np_ is not None else None))

disp = root.find('.//' + CD + 'modelDisplay')
CW, CH = (int(disp.get('sizeX')), int(disp.get('sizeY'))) if disp is not None else (1200, 900)

def center(a):
    return (a['x'] + a['w']/2.0, a['y'] + a['h']/2.0)

DIRS = ['E','ENE','NNE','N','NNW','WNW','W','WSW','SSW','S','SSE','ESE']
ANG = {'E':0,'ENE':30,'NNE':60,'N':90,'NNW':120,'WNW':150,'W':180,
       'WSW':210,'SSW':240,'S':270,'SSE':300,'ESE':330}

def anchor(a, d):
    cx, cy = center(a)
    u = math.radians(ANG[d]); dx, dy = math.cos(u), -math.sin(u)
    hw, hh = a['w']/2.0, a['h']/2.0
    if species_cls.get(a['species'], {}).get('cls') == 'PROTEIN':
        t = min(hw/abs(dx) if dx else 1e9, hh/abs(dy) if dy else 1e9)
    else:
        t = 1.0/math.sqrt((dx/hw)**2 + (dy/hh)**2)
    return (cx+dx*t, cy+dy*t)

# ---------------- collect reactions
rxns = []
for re_ in root.iter(SB + 'reaction'):
    ann = re_.find(SB + 'annotation')
    ext = ann.find(CD + 'extension') if ann is not None else None
    info = dict(id=re_.get('id'), name=re_.get('name'), rev=re_.get('reversible') == 'true',
                base_r=[], base_p=[], rl=[], pl=[], mods=[])
    if ext is not None:
        for br in ext.iter(CD + 'baseReactant'):
            la = br.find(CD + 'linkAnchor')
            info['base_r'].append((br.get('species'), br.get('alias'), la.get('position') if la is not None else 'E'))
        for bp in ext.iter(CD + 'baseProduct'):
            la = bp.find(CD + 'linkAnchor')
            info['base_p'].append((bp.get('species'), bp.get('alias'), la.get('position') if la is not None else 'E'))
        for rl in ext.iter(CD + 'reactantLink'):
            la = rl.find(CD + 'linkAnchor')
            info['rl'].append((rl.get('reactant'), rl.get('alias'), la.get('position') if la is not None else 'E',
                               rl.get('targetLineIndex')))
        for pl in ext.iter(CD + 'productLink'):
            la = pl.find(CD + 'linkAnchor')
            info['pl'].append((pl.get('product'), pl.get('alias'), la.get('position') if la is not None else 'E',
                               pl.get('targetLineIndex')))
        for m in ext.iter(CD + 'modification'):
            lt = m.find(CD + 'linkTarget')
            la = lt.find(CD + 'linkAnchor') if lt is not None else None
            info['mods'].append((m.get('modifiers'), m.get('aliases'), la.get('position') if la is not None else 'E'))
    info['reactants'] = [s.get('species') for s in re_.findall(SB + 'listOfReactants/' + SB + 'speciesReference')]
    info['products'] = [s.get('species') for s in re_.findall(SB + 'listOfProducts/' + SB + 'speciesReference')]
    rxns.append(info)

# ---------------- checks
probs = []
if disp is not None:
    for a in aliases.values():
        if a['x'] < 0 or a['y'] < 0 or a['x']+a['w'] > CW or a['y']+a['h'] > CH:
            probs.append('alias outside canvas: %s' % a['species'])
for c in comps:
    for a in aliases.values():
        if a['comp'] != c['id']:
            continue
        if a['x'] < c['x'] or a['y'] < c['y'] or a['x']+a['w'] > c['x']+c['w'] or a['y']+a['h'] > c['y']+c['h']:
            probs.append('alias outside compartment: %s' % a['species'])

vals = list(aliases.values())
for i, a in enumerate(vals):
    for b in vals[i+1:]:
        if (a['x'] < b['x']+b['w'] and b['x'] < a['x']+a['w'] and
                a['y'] < b['y']+b['h'] and b['y'] < a['y']+a['h']):
            probs.append('overlapping species boxes: %s / %s' % (a['species'], b['species']))

def seg_hits_rect(a, b, r, pad=4.0):
    x0, y0 = r['x']-pad, r['y']-pad
    x1, y1 = r['x']+r['w']+pad, r['y']+r['h']+pad
    dx, dy = b[0]-a[0], b[1]-a[1]
    t0, t1 = 0.0, 1.0
    for num, den in ((x0-a[0], -dx), (a[0]-x1, dx), (y0-a[1], -dy), (a[1]-y1, dy)):
        if den == 0:
            if num > 0:
                return False
        else:
            rr = num/den
            if den < 0:
                if rr > t1: return False
                if rr > t0: t0 = rr
            else:
                if rr < t0: return False
                if rr < t1: t1 = rr
    return t1 > t0 + 1e-9

def project(p, a, b):
    ax, ay = a
    dx, dy = b[0]-ax, b[1]-ay
    L2 = dx*dx+dy*dy
    if L2 == 0:
        return a
    t = ((p[0]-ax)*dx + (p[1]-ay)*dy)/L2
    t = max(0.0, min(1.0, t))
    return (ax+dx*t, ay+dy*t)

for r in rxns:
    if len(r['base_r']) != 1 or len(r['base_p']) != 1:
        probs.append('%s: expected exactly one base reactant and one base product' % r['id'])
        continue
    ar = aliases[r['base_r'][0][1]]
    ap = aliases[r['base_p'][0][1]]
    pa = anchor(ar, r['base_r'][0][2])
    pc = anchor(ap, r['base_p'][0][2])
    used = {r['base_r'][0][1], r['base_p'][0][1]}
    for kind, lst, key in (('reactant', r['rl'], 'reactant'), ('product', r['pl'], 'product')):
        for sp_, al, d, tli in lst:
            if al not in aliases:
                probs.append('%s: alias %s not found' % (r['id'], al))
                continue
            if aliases[al]['species'] != sp_:
                probs.append('%s: alias %s points to %s, not %s' % (r['id'], al, aliases[al]['species'], sp_))
            A = aliases[al]
            p0 = anchor(A, d)
            tgt = project(center(A), pa, pc)
            svd = seg_hits_rect(p0, tgt, ar, 2) or seg_hits_rect(p0, tgt, ap, 2)
            for other in aliases.values():
                if other['species'] in (sp_, ar['species'], ap['species']):
                    continue
                if seg_hits_rect(p0, tgt, other):
                    probs.append('%s: %s link (%s) crosses %s' % (r['id'], kind, sp_, other['species']))
            if svd:
                probs.append('%s: %s link (%s) passes through a main species box' % (r['id'], kind, sp_))
            used.add(al)
    for sp_, al, d in r['mods']:
        A = aliases[al]
        p0 = anchor(A, d)
        tgt = project(center(A), pa, pc)
        for other in aliases.values():
            if other['species'] in (sp_, ar['species'], ap['species']):
                continue
            if seg_hits_rect(p0, tgt, other):
                probs.append('%s: modifier link (%s) crosses %s' % (r['id'], sp_, other['species']))
        if seg_hits_rect(p0, tgt, ar, 2) or seg_hits_rect(p0, tgt, ap, 2):
            probs.append('%s: modifier link (%s) passes through a main species box' % (r['id'], sp_))
        used.add(al)
    for other in aliases.values():
        if other['species'] in (ar['species'], ap['species']):
            continue
        if seg_hits_rect(pa, pc, other):
            probs.append('%s: main line crosses %s' % (r['id'], other['species']))

# SBML semantic checks
for r in rxns:
    if not r['reactants']:
        probs.append('%s: no reactants in listOfReactants' % r['id'])
    if not r['products']:
        probs.append('%s: no products in listOfProducts' % r['id'])
    for sp_ in r['reactants'] + r['products']:
        if sp_ not in species_cls:
            probs.append('%s: unknown species %s in lists' % (r['id'], sp_))

# ---------------- SVG preview
def esc(t):
    return html.escape(str(t))

s = io.StringIO(); v = s.write
v('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="DejaVu Sans">' % (CW, CH))
v('<rect width="100%%" height="100%%" fill="#ffffff"/>')
for c in comps:
    v('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" fill="#eeeeee" stroke="#aaaaaa" stroke-width="4"/>'
      % (c['x'], c['y'], c['w'], c['h']))
    if c['nx'] is not None:
        v('<text x="%.1f" y="%.1f" font-size="24" fill="#777">%s</text>' % (c['nx'], c['ny'], esc(c['compartment'])))

def arrow(p, q, color='#000', width=3, dashed=False, head=True, dash='6 5', head_len=16):
    v('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>'
      % (p[0], p[1], q[0], q[1], color, width, ' stroke-dasharray="%s"' % dash if dashed else ''))
    if head and math.hypot(q[0]-p[0], q[1]-p[1]) > head_len:
        a = math.atan2(q[1]-p[1], q[0]-p[0]); L, Wd = head_len, 7
        p1 = (q[0]-L*math.cos(a)+Wd*math.sin(a), q[1]-L*math.sin(a)-Wd*math.cos(a))
        p2 = (q[0]-L*math.cos(a)-Wd*math.sin(a), q[1]-L*math.sin(a)+Wd*math.cos(a))
        v('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (q[0], q[1], p1[0], p1[1], p2[0], p2[1], color))

for r in rxns:
    ar = aliases[r['base_r'][0][1]]; ap = aliases[r['base_p'][0][1]]
    pa = anchor(ar, r['base_r'][0][2]); pc = anchor(ap, r['base_p'][0][2])
    for sp_, al, d, tli in r['rl'] + r['pl']:
        A = aliases[al]
        tgt = project(center(A), pa, pc)
        arrow(anchor(A, d), tgt, color='#222222', width=1.4, dashed=r['rev'],
              head=(al in [x[1] for x in r['pl']]))
    for sp_, al, d in r['mods']:
        A = aliases[al]
        tgt = project(center(A), pa, pc)
        arrow(anchor(A, d), tgt, color='#0000bb', width=1.8, dashed=True, head=False, dash='2 5')
        v('<circle cx="%.1f" cy="%.1f" r="4.5" fill="#0000bb"/>' % tgt)

for r in rxns:
    ar = aliases[r['base_r'][0][1]]; ap = aliases[r['base_p'][0][1]]
    pa = anchor(ar, r['base_r'][0][2]); pc = anchor(ap, r['base_p'][0][2])
    arrow(pa, pc, color='#000', width=3.2, head=not r['rev'], head_len=18)
    if r['rev']:
        a = math.atan2(pc[1]-pa[1], pc[0]-pa[0])
        L, Wd = 18, 7
        p1 = (pa[0]+L*math.cos(a)+Wd*math.sin(a), pa[1]+L*math.sin(a)-Wd*math.cos(a))
        p2 = (pa[0]+L*math.cos(a)-Wd*math.sin(a), pa[1]+L*math.sin(a)+Wd*math.cos(a))
        v('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="#000"/>' % (pa[0], pa[1], p1[0], p1[1], p2[0], p2[1]))

for a in vals:
    info = species_cls.get(a['species'], {})
    if info.get('cls') == 'PROTEIN':
        v('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="16" fill="#ccffcc" stroke="#000" stroke-width="1.6"/>'
          % (a['x'], a['y'], a['w'], a['h']))
    else:
        v('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#ffffff" stroke="#000" stroke-width="1.6"/>'
          % (a['x']+a['w']/2.0, a['y']+a['h']/2.0, a['w']/2.0, a['h']/2.0))
    v('<text x="%.1f" y="%.1f" font-size="16" text-anchor="middle">%s</text>'
      % (a['x']+a['w']/2.0, a['y']+a['h']/2.0+6, esc(info.get('name', a['species']))))

v('</svg>')
open(svg_out, 'w', encoding='utf-8').write(s.getvalue())

print('aliases: %d, reactions: %d, canvas: %dx%d' % (len(aliases), len(rxns), CW, CH))
print('problems: %d' % len(probs))
for p in sorted(set(probs)):
    print('  ', p)
