# -*- coding: utf-8 -*-
"""Generator: pentose phosphate pathway diagram for CellDesigner 4 (SBML L2V4)."""
import math, html, io, sys

CANVAS_W, CANVAS_H = 2000, 1700
COMP = (25.0, 45.0, 1950.0, 1610.0)
import os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_XML = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'д.xml')
OUT_SVG = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'tools', 'preview.svg')

S = {}
def sp(sid, name, cls, cx, cy, w, h, full):
    S[sid] = dict(id=sid, name=name, cls=cls, cx=cx, cy=cy, w=w, h=h, full=full)

# ---- oxidative phase ---------------------------------------------------------
sp('s_G6P',   'G6P',  'SIMPLE_MOLECULE', 200, 400, 130, 54, 'Глюкозо-6-фосфат')
sp('s_6PGL',  '6PGL', 'SIMPLE_MOLECULE', 700, 400, 130, 54, '6-фосфоглюконо-1,5-лактон')
sp('s_6PG',   '6PG',  'SIMPLE_MOLECULE', 1200, 400, 130, 54, '6-фосфоглюконат')
sp('s_Ru5P',  'Ru5P', 'SIMPLE_MOLECULE', 1700, 400, 130, 54, 'Рибулозо-5-фосфат')
sp('s_NADP',  'NADP+', 'SIMPLE_MOLECULE', 1000, 150, 115, 46, 'Никотинамидадениндинуклеотидфосфат (окисленный)')
sp('s_NADPH', 'NADPH', 'SIMPLE_MOLECULE', 1010, 710, 115, 46, 'Никотинамидадениндинуклеотидфосфат (восстановленный)')
sp('s_H',     'H+',    'SIMPLE_MOLECULE', 350, 600, 80, 42, 'Протон')
sp('s_H2O',   'H2O',   'SIMPLE_MOLECULE', 800, 660, 90, 42, 'Вода')
sp('s_CO2',   'CO2',   'SIMPLE_MOLECULE', 1500, 520, 90, 42, 'Диоксид углерода')
sp('s_G6PD',     'Г6Ф-дегидрогеназа', 'PROTEIN', 330, 200, 190, 48, 'Глюкозо-6-фосфатдегидрогеназа')
sp('s_Lactonase', 'Лактоназа',        'PROTEIN', 800, 200, 170, 48, '6-фосфоглюконолактоназа')
sp('s_6PGD',     '6ФГ-дегидрогеназа', 'PROTEIN', 1600, 200, 190, 48, '6-фосфоглюконатдегидрогеназа')

# ---- non-oxidative phase -----------------------------------------------------
sp('s_R5P',  'R5P',  'SIMPLE_MOLECULE', 1200, 800, 130, 54, 'Рибозо-5-фосфат')
sp('s_Xu5P', 'Xu5P', 'SIMPLE_MOLECULE', 1750, 800, 130, 54, 'Ксилулозо-5-фосфат')
sp('s_S7P',  'S7P',  'SIMPLE_MOLECULE', 1200, 1150, 130, 54, 'Седогептулозо-7-фосфат')
sp('s_E4P',  'E4P',  'SIMPLE_MOLECULE', 1750, 1150, 130, 54, 'Эритрозо-4-фосфат')
sp('s_F6P',  'F6P',  'SIMPLE_MOLECULE', 1150, 1470, 130, 54, 'Фруктозо-6-фосфат')
sp('s_GAP',  'GAP',  'SIMPLE_MOLECULE', 1450, 1470, 130, 54, 'Глицеральдегид-3-фосфат')
sp('s_Isomerase',    'Изомераза',      'PROTEIN', 1400, 620, 170, 48, 'Рибозо-5-фосфат-изомераза')
sp('s_Epimerase',    'Эпимераза',      'PROTEIN', 1660, 680, 170, 48, 'Рибулозо-5-фосфат-эпимераза')
sp('s_Transketolase','Транскетолаза',  'PROTEIN', 1450, 1000, 190, 48, 'Транскетолаза')
sp('s_Transaldolase','Трансальдолаза', 'PROTEIN', 950, 1300, 190, 48, 'Трансальдолаза')

ORDER = list(S.keys())

R = []
def rx(rid, name, main, extra_r=(), extra_p=(), mod=None, reversible=True):
    R.append(dict(id=rid, name=name, main=main, er=list(extra_r), ep=list(extra_p),
                  mod=mod, rev=reversible))

rx('r_G6PD', 'Дегидрирование глюкозо-6-фосфата',
   ('s_G6P', 's_6PGL'), extra_r=['s_NADP'], extra_p=['s_NADPH', 's_H'],
   mod='s_G6PD', reversible=False)
rx('r_Lactonase', 'Гидролиз 6-фосфоглюконолактона',
   ('s_6PGL', 's_6PG'), extra_r=['s_H2O'], mod='s_Lactonase', reversible=False)
rx('r_6PGD', 'Окислительное декарбоксилирование 6-фосфоглюконата',
   ('s_6PG', 's_Ru5P'), extra_r=['s_NADP'], extra_p=['s_NADPH', 's_CO2'],
   mod='s_6PGD', reversible=False)
rx('r_Isomerase', 'Изомеризация рибулозо-5-фосфата',
   ('s_Ru5P', 's_R5P'), mod='s_Isomerase', reversible=True)
rx('r_Epimerase', 'Эпимеризация рибулозо-5-фосфата',
   ('s_Ru5P', 's_Xu5P'), mod='s_Epimerase', reversible=True)
rx('r_Transketolase1', 'Транскетолазная реакция 1',
   ('s_R5P', 's_S7P'), extra_r=['s_Xu5P'], extra_p=['s_GAP'],
   mod='s_Transketolase', reversible=True)
rx('r_Transaldolase', 'Трансальдолазная реакция',
   ('s_S7P', 's_F6P'), extra_r=['s_GAP'], extra_p=['s_E4P'],
   mod='s_Transaldolase', reversible=True)
rx('r_Transketolase2', 'Транскетолазная реакция 2',
   ('s_Xu5P', 's_GAP'), extra_r=['s_E4P'], extra_p=['s_F6P'],
   mod='s_Transketolase', reversible=True)

# ---------------------------------------------------------------- geometry ---
DIRS = ['E','ENE','NNE','N','NNW','WNW','W','WSW','SSW','S','SSE','ESE']
ANG  = {'E':0,'ENE':30,'NNE':60,'N':90,'NNW':120,'WNW':150,'W':180,
        'WSW':210,'SSW':240,'S':270,'SSE':300,'ESE':330}

def compass(p, target):
    a = math.degrees(math.atan2(-(target[1]-p['cy']), target[0]-p['cx'])) % 360
    best, bd = 'E', 999
    for d in DIRS:
        diff = abs(((ANG[d]-a+180) % 360) - 180)
        if diff < bd:
            bd, best = diff, d
    return best

def anchor(p, d):
    u = math.radians(ANG[d])
    dx, dy = math.cos(u), -math.sin(u)
    hw, hh = p['w']/2.0, p['h']/2.0
    if p['cls'] == 'PROTEIN':
        t = min(hw/abs(dx) if dx else 1e9, hh/abs(dy) if dy else 1e9)
    else:
        t = 1.0/math.sqrt((dx/hw)**2 + (dy/hh)**2)
    return (p['cx']+dx*t, p['cy']+dy*t)

def project(p, a, b, clamp=(0.28, 0.72)):
    ax, ay = a
    dx, dy = b[0]-ax, b[1]-ay
    L2 = dx*dx+dy*dy
    t = 0.5 if L2 == 0 else ((p[0]-ax)*dx + (p[1]-ay)*dy)/L2
    t = max(clamp[0], min(clamp[1], t))
    return (ax+dx*t, ay+dy*t)

def seg_hits_rect(a, b, p, pad=8.0):
    x0, y0 = p['cx']-p['w']/2-pad, p['cy']-p['h']/2-pad
    x1, y1 = p['cx']+p['w']/2+pad, p['cy']+p['h']/2+pad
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

problems = []
def build():
    for r in R:
        a_id, c_id = r['main']
        A, C = S[a_id], S[c_id]
        da = compass(A, (C['cx'], C['cy']))
        dc = compass(C, (A['cx'], A['cy']))
        pa, pc = anchor(A, da), anchor(C, dc)
        r.update(pa=pa, pc=pc, da=da, dc=dc)
        r['links'] = []
        idx = 0
        for kind, group in (('reactant', r['er']), ('product', r['ep'])):
            for sid in group:
                P = S[sid]
                tgt = project((P['cx'], P['cy']), pa, pc, clamp=(0.22, 0.78))
                d = compass(P, tgt)
                r['links'].append([kind, sid, d, anchor(P, d), idx])
                idx += 1
        if r['mod']:
            P = S[r['mod']]
            r['modpoint'] = project((P['cx'], P['cy']), pa, pc, clamp=(0.30, 0.70))
            r['moddir'] = compass(P, r['modpoint'])
            r['modpoint'] = anchor(P, r['moddir'])
        for kind, sid, d, tgt, i in r['links']:
            P = S[sid]
            p0 = anchor(P, d)
            for other in S.values():
                if other['id'] in (sid, a_id, c_id):
                    continue
                if seg_hits_rect(p0, tgt, other):
                    problems.append('link %s / %s crosses %s' % (r['id'], sid, other['id']))
        if r['mod']:
            P = S[r['mod']]
            p0 = anchor(P, r['moddir'])
            for other in S.values():
                if other['id'] in (r['mod'], a_id, c_id):
                    continue
                if seg_hits_rect(p0, r['modpoint'], other):
                    problems.append('modifier %s -> %s crosses %s' % (r['id'], r['mod'], other['id']))
        for other in S.values():
            if other['id'] in (a_id, c_id):
                continue
            if seg_hits_rect(pa, pc, other):
                problems.append('main line %s crosses %s' % (r['id'], other['id']))
    vals = list(S.values())
    for i, a in enumerate(vals):
        for b in vals[i+1:]:
            if (abs(a['cx']-b['cx']) < (a['w']+b['w'])/2 and
                    abs(a['cy']-b['cy']) < (a['h']+b['h'])/2):
                problems.append('boxes overlap: %s / %s' % (a['id'], b['id']))

build()

# ---------------------------------------------------------------- writer -----
_counter = [1]
def next_metaid():
    v = _counter[0]
    _counter[0] += 1
    return 'CDMT%05d' % v

def e(t):
    return html.escape(str(t), quote=True)

ALIAS = {sid: 'sa%d' % i for i, sid in enumerate(ORDER)}
o = io.StringIO()
w = o.write

w('<?xml version="1.0" encoding="UTF-8"?>\n')
w('<sbml xmlns="http://www.sbml.org/sbml/level2/version4" xmlns:celldesigner="http://www.sbml.org/2001/ns/celldesigner" level="2" version="4">\n')
w('<model metaid="Pentose_Phosphate_Pathway" id="Pentose_Phosphate_Pathway" name="Пентозофосфатный путь">\n')

w('''<notes>
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<title/>
</head>
<body>
<h1>Пентозофосфатный путь (ПФП)</h1>
<p>Файл формата CellDesigner 4.x (SBML Level 2 Version 4).</p>
<p>Окислительная фаза (верхний ряд): глюкозо-6-фосфат (G6P) окисляется до 6-фосфоглюконолактона (6PGL), тот гидролизуется до 6-фосфоглюконата (6PG), который окислительно декарбоксилируется в рибулозо-5-фосфат (Ru5P). На двух дегидрогеназных стадиях NADP+ восстанавливается до NADPH, выделяется CO2.</p>
<p>Неокислительная фаза (нижняя часть): Ru5P изомеризуется в рибозо-5-фосфат (R5P) и эпимеризуется в ксилулозо-5-фосфат (Xu5P). Транскетолаза и трансальдолаза обратимо превращают пентозы в седогептулозо-7-фосфат (S7P), эритрозо-4-фосфат (E4P), фруктозо-6-фосфат (F6P) и глицеральдегид-3-фосфат (GAP), которые возвращаются в гликолиз.</p>
<p>Обозначения: эллипс — простое вещество (simple molecule), прямоугольник со скруглёнными углами — белок-фермент (protein). Толстая сплошная линия — основная реакция, тонкая линия — дополнительный субстрат или продукт, штрихпунктирная линия с точкой — катализ ферментом.</p>
</body>
</html>
</notes>
''')

w('<annotation>\n<celldesigner:extension>\n')
w('<celldesigner:modelVersion>4.0</celldesigner:modelVersion>\n')
w('<celldesigner:modelDisplay sizeX="%d" sizeY="%d"/>\n' % (CANVAS_W, CANVAS_H))
w('<celldesigner:listOfCompartmentAliases>\n')
w('<celldesigner:compartmentAlias id="ca1" compartment="cytoplasm">\n')
w('<celldesigner:class>SQUARE</celldesigner:class>\n')
w('<celldesigner:bounds x="%.1f" y="%.1f" w="%.1f" h="%.1f"/>\n' % COMP)
w('<celldesigner:namePoint x="60.0" y="1690.0"/>\n')
w('<celldesigner:doubleLine thickness="10.0" outerWidth="4.0" innerWidth="2.0"/>\n')
w('<celldesigner:paint color="ffdddddd" scheme="Color"/>\n')
w('<celldesigner:info state="empty" angle="-1.5707963267948966"/>\n')
w('</celldesigner:compartmentAlias>\n')
w('</celldesigner:listOfCompartmentAliases>\n')
w('<celldesigner:listOfComplexSpeciesAliases/>\n')

w('<celldesigner:listOfSpeciesAliases>\n')
for sid in ORDER:
    p = S[sid]
    paint = 'ffccffcc' if p['cls'] == 'PROTEIN' else 'ffffffff'
    w('<celldesigner:speciesAlias id="%s" species="%s" compartmentAlias="ca1">\n' % (ALIAS[sid], sid))
    w('<celldesigner:activity>inactive</celldesigner:activity>\n')
    w('<celldesigner:bounds x="%.1f" y="%.1f" w="%.1f" h="%.1f"/>\n'
      % (p['cx']-p['w']/2.0, p['cy']-p['h']/2.0, p['w'], p['h']))
    w('<celldesigner:font size="12"/>\n')
    w('<celldesigner:view state="usual"/>\n')
    w('<celldesigner:usualView>\n<celldesigner:innerPosition x="0.0" y="0.0"/>\n')
    w('<celldesigner:boxSize width="%.1f" height="%.1f"/>\n<celldesigner:singleLine width="1.5"/>\n' % (p['w'], p['h']))
    w('<celldesigner:paint color="%s" scheme="Color"/>\n</celldesigner:usualView>\n' % paint)
    w('<celldesigner:briefView>\n<celldesigner:innerPosition x="0.0" y="0.0"/>\n')
    w('<celldesigner:boxSize width="80.0" height="60.0"/>\n<celldesigner:singleLine width="0.0"/>\n')
    w('<celldesigner:paint color="3fff0000" scheme="Color"/>\n</celldesigner:briefView>\n')
    w('<celldesigner:info state="empty" angle="-1.5707963267948966"/>\n')
    w('</celldesigner:speciesAlias>\n')
w('</celldesigner:listOfSpeciesAliases>\n')

w('<celldesigner:listOfGroups/>\n<celldesigner:listOfProteins>\n')
prot, n = {}, 0
for sid in ORDER:
    if S[sid]['cls'] == 'PROTEIN':
        n += 1
        prot[sid] = 'pr%d' % n
        w('<celldesigner:protein id="pr%d" name="%s" type="GENERIC"/>\n' % (n, e(S[sid]['name'])))
w('</celldesigner:listOfProteins>\n')
w('<celldesigner:listOfGenes/>\n<celldesigner:listOfRNAs/>\n<celldesigner:listOfAntisenseRNAs/>\n')
w('<celldesigner:listOfLayers/>\n<celldesigner:listOfBlockDiagrams/>\n')
w('</celldesigner:extension>\n</annotation>\n')

units = [('substance', 'mole', ''), ('volume', 'litre', ''), ('area', 'metre', ' exponent="2"'),
         ('length', 'metre', ''), ('time', 'second', '')]
w('<listOfUnitDefinitions>\n')
for i, (uid, kind, ex) in enumerate(units):
    w('<unitDefinition metaid="%s" id="%s" name="%s">\n<listOfUnits>\n' % (uid, uid, uid))
    w('<unit metaid="CDMT2%04d" kind="%s"%s/>\n' % (i, kind, ex))
    w('</listOfUnits>\n</unitDefinition>\n')
w('</listOfUnitDefinitions>\n')

w('<listOfCompartments>\n')
w('<compartment metaid="default" id="default" size="1" units="volume"/>\n')
w('<compartment metaid="cytoplasm" id="cytoplasm" name="Цитоплазма" size="1" units="volume" outside="default">\n')
w('<annotation>\n<celldesigner:extension>\n<celldesigner:name>Цитоплазма</celldesigner:name>\n</celldesigner:extension>\n</annotation>\n')
w('</compartment>\n</listOfCompartments>\n')

catalyzed = {}
for r in R:
    if r['mod']:
        catalyzed.setdefault(r['mod'], []).append(r['id'])

w('<listOfSpecies>\n')
for sid in ORDER:
    p = S[sid]
    w('<species metaid="%s" id="%s" name="%s" compartment="cytoplasm" initialAmount="0">\n'
      % (sid, sid, e(p['name'])))
    w('<notes>\n<html xmlns="http://www.w3.org/1999/xhtml">\n<head>\n<title/>\n</head>\n<body>\n<p>%s</p>\n</body>\n</html>\n</notes>\n'
      % e(p['full']))
    w('<annotation>\n<celldesigner:extension>\n')
    w('<celldesigner:positionToCompartment>inside</celldesigner:positionToCompartment>\n')
    w('<celldesigner:speciesIdentity>\n<celldesigner:class>%s</celldesigner:class>\n' % p['cls'])
    w('<celldesigner:name>%s</celldesigner:name>\n' % e(p['name']))
    if p['cls'] == 'PROTEIN':
        w('<celldesigner:proteinReference>%s</celldesigner:proteinReference>\n' % prot[sid])
    w('</celldesigner:speciesIdentity>\n')
    if sid in catalyzed:
        w('<celldesigner:listOfCatalyzedReactions>\n')
        for rid in catalyzed[sid]:
            w('<celldesigner:catalyzed reaction="%s"/>\n' % rid)
        w('</celldesigner:listOfCatalyzedReactions>\n')
    w('</celldesigner:extension>\n</annotation>\n</species>\n')
w('</listOfSpecies>\n')

w('<listOfReactions>\n')
for r in R:
    a_id, c_id = r['main']
    w('<reaction metaid="%s" id="%s" name="%s" reversible="%s">\n'
      % (r['id'], r['id'], e(r['name']), 'true' if r['rev'] else 'false'))
    w('<annotation>\n<celldesigner:extension>\n')
    w('<celldesigner:name>%s</celldesigner:name>\n' % e(r['name']))
    w('<celldesigner:reactionType>STATE_TRANSITION</celldesigner:reactionType>\n')
    w('<celldesigner:baseReactants>\n<celldesigner:baseReactant species="%s" alias="%s">\n' % (a_id, ALIAS[a_id]))
    w('<celldesigner:linkAnchor position="%s"/>\n</celldesigner:baseReactant>\n</celldesigner:baseReactants>\n' % r['da'])
    w('<celldesigner:baseProducts>\n<celldesigner:baseProduct species="%s" alias="%s">\n' % (c_id, ALIAS[c_id]))
    w('<celldesigner:linkAnchor position="%s"/>\n</celldesigner:baseProduct>\n</celldesigner:baseProducts>\n' % r['dc'])

    def link_xml(tag, attr, item):
        kind, sid, d, tgt, idx = item
        w('<celldesigner:%s %s="%s" alias="%s" targetLineIndex="-1,%d">\n' % (tag, attr, sid, ALIAS[sid], idx))
        w('<celldesigner:linkAnchor position="%s"/>\n' % d)
        w('<celldesigner:connectScheme connectPolicy="direct">\n<celldesigner:listOfLineDirection>\n')
        w('<celldesigner:lineDirection index="0" value="unknown"/>\n</celldesigner:listOfLineDirection>\n</celldesigner:connectScheme>\n')
        w('<celldesigner:line width="1.0" color="ff000000" type="Straight"/>\n')
        w('</celldesigner:%s>\n' % tag)

    rl = [l for l in r['links'] if l[0] == 'reactant']
    pl = [l for l in r['links'] if l[0] == 'product']
    if rl:
        w('<celldesigner:listOfReactantLinks>\n')
        for l in rl:
            link_xml('reactantLink', 'reactant', l)
        w('</celldesigner:listOfReactantLinks>\n')
    if pl:
        w('<celldesigner:listOfProductLinks>\n')
        for l in pl:
            link_xml('productLink', 'product', l)
        w('</celldesigner:listOfProductLinks>\n')

    w('<celldesigner:connectScheme connectPolicy="direct" rectangleIndex="0">\n<celldesigner:listOfLineDirection>\n')
    w('<celldesigner:lineDirection index="0" value="unknown"/>\n</celldesigner:listOfLineDirection>\n</celldesigner:connectScheme>\n')
    w('<celldesigner:line width="2.0" color="ff000000"/>\n')

    if r['mod']:
        w('<celldesigner:listOfModification>\n')
        w('<celldesigner:modification type="CATALYSIS" modifiers="%s" aliases="%s" targetLineIndex="-1,%d">\n'
          % (r['mod'], ALIAS[r['mod']], 1 + len(r['links'])))
        w('<celldesigner:connectScheme connectPolicy="direct">\n<celldesigner:listOfLineDirection>\n')
        w('<celldesigner:lineDirection index="0" value="unknown"/>\n</celldesigner:listOfLineDirection>\n</celldesigner:connectScheme>\n')
        w('<celldesigner:linkTarget species="%s" alias="%s">\n<celldesigner:linkAnchor position="%s"/>\n</celldesigner:linkTarget>\n'
          % (r['mod'], ALIAS[r['mod']], r['moddir']))
        w('<celldesigner:line width="1.0" color="ff000000"/>\n')
        w('</celldesigner:modification>\n</celldesigner:listOfModification>\n')
    w('</celldesigner:extension>\n</annotation>\n')

    w('<listOfReactants>\n')
    for sid in [a_id] + r['er']:
        w('<speciesReference metaid="%s" species="%s">\n' % (next_metaid(), sid))
        w('<annotation>\n<celldesigner:extension>\n<celldesigner:alias>%s</celldesigner:alias>\n</celldesigner:extension>\n</annotation>\n' % ALIAS[sid])
        w('</speciesReference>\n')
    w('</listOfReactants>\n<listOfProducts>\n')
    for sid in [c_id] + r['ep']:
        w('<speciesReference metaid="%s" species="%s">\n' % (next_metaid(), sid))
        w('<annotation>\n<celldesigner:extension>\n<celldesigner:alias>%s</celldesigner:alias>\n</celldesigner:extension>\n</annotation>\n' % ALIAS[sid])
        w('</speciesReference>\n')
    w('</listOfProducts>\n')
    if r['mod']:
        w('<listOfModifiers>\n<modifierSpeciesReference metaid="%s" species="%s">\n' % (next_metaid(), r['mod']))
        w('<annotation>\n<celldesigner:extension>\n<celldesigner:alias>%s</celldesigner:alias>\n</celldesigner:extension>\n</annotation>\n' % ALIAS[r['mod']])
        w('</modifierSpeciesReference>\n</listOfModifiers>\n')
    w('</reaction>\n')
w('</listOfReactions>\n</model>\n</sbml>\n')

open(OUT_XML, 'w', encoding='utf-8').write(o.getvalue())

# ---------------------------------------------------------------- preview ----
def esc(t):
    return html.escape(str(t))

svg = io.StringIO()
v = svg.write
v('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" font-family="DejaVu Sans">' % (CANVAS_W, CANVAS_H))
v('<rect width="100%%" height="100%%" fill="#ffffff"/>')
v('<rect x="%.0f" y="%.0f" width="%.0f" height="%.0f" fill="#eeeeee" stroke="#b0b0b0" stroke-width="4"/>' % COMP)
v('<text x="60" y="1695" font-size="26" fill="#666">Цитоплазма</text>')

def arrow(p, q, color='#000', width=3, dashed=False, head=True, dash='6 5'):
    v('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>'
      % (p[0], p[1], q[0], q[1], color, width, ' stroke-dasharray="%s"' % dash if dashed else ''))
    if head:
        a = math.atan2(q[1]-p[1], q[0]-p[0])
        L, Wd = 16, 7
        p1 = (q[0]-L*math.cos(a)+Wd*math.sin(a), q[1]-L*math.sin(a)-Wd*math.cos(a))
        p2 = (q[0]-L*math.cos(a)-Wd*math.sin(a), q[1]-L*math.sin(a)+Wd*math.cos(a))
        v('<polygon points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="%s"/>' % (q[0], q[1], p1[0], p1[1], p2[0], p2[1], color))

for r in R:
    for kind, sid, d, tgt, i in r['links']:
        P = S[sid]
        arrow(anchor(P, d), tgt, color='#222222', width=1.4, dashed=r['rev'], head=(kind == 'product'))
    if r['mod']:
        P = S[r['mod']]
        arrow(anchor(P, r['moddir']), r['modpoint'], color='#0000bb', width=1.6, dashed=True, head=False, dash='2 4')
        v('<circle cx="%.1f" cy="%.1f" r="5" fill="#0000bb"/>' % r['modpoint'])
for r in R:
    arrow(r['pa'], r['pc'], color='#000', width=3.2)

for sid in ORDER:
    p = S[sid]
    if p['cls'] == 'PROTEIN':
        v('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="16" fill="#ccffcc" stroke="#000" stroke-width="1.6"/>'
          % (p['cx']-p['w']/2.0, p['cy']-p['h']/2.0, p['w'], p['h']))
    else:
        v('<ellipse cx="%.1f" cy="%.1f" rx="%.1f" ry="%.1f" fill="#ffffff" stroke="#000" stroke-width="1.6"/>'
          % (p['cx'], p['cy'], p['w']/2.0, p['h']/2.0))
    v('<text x="%.1f" y="%.1f" font-size="16" text-anchor="middle">%s</text>'
      % (p['cx'], p['cy']+6, esc(p['name'])))
v('</svg>')
open(OUT_SVG, 'w', encoding='utf-8').write(svg.getvalue())

print('problems:', len(problems))
for p in problems:
    print('  ', p)
