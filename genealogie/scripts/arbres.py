"""Générer un arbre pliable et une roue d’ascendance à partir de données locales."""
import argparse
import csv
import json
import math
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import donnees

HERE = Path(__file__).resolve().parent
RANK = {'inconnu': 0, 'prouvé': 3, 'probable': 2, 'possible': 1}
COLOR = {'inconnu': '#536475', 'prouvé': '#0F6E56', 'probable': '#BA7517', 'possible': '#8A8A8A'}
DASH = {'inconnu': '', 'prouvé': '', 'probable': '7 4', 'possible': '2 4'}
FILL = {'inconnu': '#EEF3F8', 'prouvé': '#E9F6F1', 'probable': '#FDF4E3', 'possible': '#F3F3F1'}


MEANING = {'prouvé': 'Lien établi', 'probable': 'Lien probable', 'possible': 'Lien à vérifier',
           'inconnu': 'Niveau non renseigné'}
FAMILY_COLOURS = ('#2563A8', '#C2413B', '#7B4FB0', '#7A5230')
parents = defaultdict(dict)
events = defaultdict(list)
P = {}
shared = set()


def level(value):
    aliases = {'établi': 'prouvé', 'à vérifier': 'possible'}
    return aliases.get(value, value if value in RANK else 'inconnu')


def load_data(path):
    people, links, facts = donnees.load(path)
    P.update(people)
    for link in links:
        parent, child = link['personne_a'], link['personne_b']
        if parent not in P or child not in P:
            raise ValueError(f'Personne absente des données : {parent} ou {child}')
        if link['niveau'] == 'écarté':
            continue
        status = level(link['niveau'])
        previous = parents[child].get(parent, status)
        parents[child][parent] = max(previous, status, key=RANK.get)
    for event in facts:
        events[event['personne'], event['type']].append(event)


def couple(i):
    """Réserver les deux moitiés de la roue aux parents connus, sans déduire leur sexe."""
    pair = list(parents[i])
    sexes = [P[q]['sexe'].upper() for q in pair]
    if len(pair) > 2 or sexes in (['F', 'F'], ['M', 'M']):
        raise ValueError(f'Parents ambigus pour {i}. Sélectionner la filiation à représenter.')
    if len(pair) == 1:
        return (None, pair[0]) if sexes[0] == 'F' else (pair[0], None)
    if len(pair) == 2:
        if sexes[0] == 'F' or sexes[1] == 'M':
            pair.reverse()
        return tuple(pair)
    return None, None


def validate(root):
    active, visited = set(), set()

    def visit(i):
        if i in active:
            raise ValueError(f'Cycle de filiation autour de {i}')
        if i in visited:
            return
        active.add(i)
        for parent in parents[i]:
            visit(parent)
        active.remove(i)
        visited.add(i)

    visit(root)
    return visited


def priorities(reachable):
    """Compter les personnes distinctes accessibles par chaque lien, parent inclus."""
    @lru_cache(maxsize=None)
    def branch(person):
        return {person}.union(*(branch(parent) for parent in parents[person]))

    pending = []
    for child in reachable:
        for parent, status in parents[child].items():
            if status != 'prouvé':
                pending.append((len(branch(parent)), child, parent, status))
    print('Ancêtres concernés | Enfant | Parent | Niveau')
    for count, child, parent, status in sorted(pending, key=lambda row: (-row[0], row[1], row[2])):
        competing = ' · filiations concurrentes' if len(parents[child]) > 2 else ''
        print(f'{count} | {child} {full_name(child)} | {parent} {full_name(parent)} | {MEANING[status]}{competing}')
    if not pending:
        print('Aucun lien à vérifier dans cette ascendance.')


def mask_private(reachable):
    """Masquer les données avant toute sérialisation, y compris les fiches et les infobulles."""
    for number, person in enumerate(sorted(reachable), 1):
        P[person]['id'] = str(number)
        if P[person]['vivant'] != 'non':
            P[person].update(prenoms='Personne privée', nom_naissance='', metier='')
            for kind in ('naissance', 'décès'):
                events.pop((person, kind), None)


def full_name(i):
    return (P[i]['prenoms'] + ' ' + P[i]['nom_naissance']).strip() or 'Nom inconnu'


def first(i):
    return P[i]['prenoms'].split(' ')[0] or P[i]['nom_naissance'] or 'Inconnu'


def best(i, kind):
    return max(events[i, kind], key=lambda e: (RANK[level(e['niveau'])], len(e['date'])), default=None)


def years(i):
    def year(kind):
        event = best(i, kind)
        if not event:
            return ''
        value = donnees.year(event['date'])
        approximate = event['precision'] or event['date'].upper().startswith(('ABT', 'EST', 'CAL'))
        return ('vers ' if approximate and value else '') + value

    birth, death = year('naissance'), year('décès')
    return ' – '.join(filter(None, (birth, death))) if birth else ('† ' + death if death else '')


def details(n, i):
    facts = []
    for kind in ('naissance', 'décès'):
        e = best(i, kind)
        if e:
            when = e['date'] if P[i]['vivant'] == 'non' else donnees.year(e['date'])
            place = e['lieu'] if P[i]['vivant'] == 'non' else ''
            fact = ', '.join(filter(None, (when, place)))
            if fact:
                facts.append(f'{kind.capitalize()} · {fact}')
    if P[i]['vivant'] == 'non' and P[i]['metier']:
        facts.append(P[i]['metier'])
    if not parents[i]:
        facts.append('Parents à rechercher')
    told = ''.join(f'<p>{escape(fact)}</p>' for fact in facts)
    return f'<template id="info-{n}"><h4>{escape(full_name(i))}</h4>{told}</template>'


W, COL, GAP, TOP = 252, 296, 12, 30
BOX, OPEN = 44, 4  # height of a box, generations of ancestors shown when the page opens
units, boxes = [], []



def place(i, depth, status):
    n = len(units)
    unit = {'depth': depth, 'boxes': [n], 'parents': [], 'stubs': [status], 'behind': 0}
    units.append(unit)
    boxes.append((i, status))
    for parent in couple(i):
        if parent:
            link = parents[i][parent]
            above = place(parent, depth + 1, link)
            unit['parents'].append([above, link])
            unit['behind'] += 1 + units[above]['behind']
    return n


def text(x, y, s, size, weight=400, fill='#4A4A46', room=W - 20, style=''):
    size = min(size, room / max(1, len(s)) / (0.58 if weight > 500 else 0.51))
    return f'<text x="{x:.0f}" y="{y:.1f}" font-size="{size:.1f}" font-weight="{weight}" fill="{fill}"{style}>{escape(s)}</text>'


def box(n, i, level, root):
    """One short box, drawn at the origin: pliage.js moves it to its place."""
    out = [f'<g class="box" data-h="{BOX}" data-person="{escape(P[i]["id"])}" data-info="info-{n}" tabindex="0" role="button">',
           f'<rect width="{W}" height="{BOX}" rx="6" fill="{"#22221F" if root else FILL[level]}" stroke="{"#22221F" if root else COLOR[level]}" stroke-dasharray="{"" if root else DASH[level]}"/>']
    label = full_name(i) + (' ↺' if i in shared else '')
    out.append(text(10, 19, label, 13, 600, '#FFFFFF' if root else '#22221F'))
    out.append(text(10, 35, years(i), 11.5, fill='#E6E6E0' if root else '#4A4A46'))
    return ''.join(out) + '</g>'


STYLE = '''<style>
body{margin:0;padding:28px 24px 40px;background:#FCFBF8;color:#22221F;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
h1{font-size:26px;margin:0 0 4px} h2{font-size:18px;margin:28px 0 6px} p{margin:0 0 10px;max-width:80ch}
.legend{display:flex;flex-wrap:wrap;gap:6px 26px;margin:12px 0 18px;font-size:14px} .legend span{display:flex;align-items:center;gap:8px}
.tree{overflow-x:auto} .tree svg{display:block} .tree text{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
.tree .box,.tree .fold{cursor:pointer} .tree .box:hover rect,.tree .box.chosen rect,.tree .box:focus-visible rect{stroke-width:2.5}
.tree .box.chosen rect{stroke:#7A3E10} .fold rect{fill:#fff;stroke:#6B6B66} .fold text{fill:#22221F} .fold:hover rect,.fold:focus-visible rect{fill:#F0DCC8}
.tools{display:flex;gap:8px;margin:0 0 12px} .tools button,#panel button{font:inherit;font-size:14px;padding:5px 12px;border:1px solid #B9B5A9;border-radius:6px;background:#fff;color:inherit;cursor:pointer}
#panel{position:fixed;right:16px;bottom:16px;width:min(340px,calc(100vw - 32px));max-height:60vh;overflow:auto;box-sizing:border-box;background:#fff;border:1px solid #7A3E10;border-radius:10px;padding:14px 16px;box-shadow:0 8px 28px #0003;font-size:14px}
#panel[hidden]{display:none} #panel h4{font-size:16px;margin:0 0 6px} #panel p{margin:0 0 4px} #panel .story{color:#7A3E10;font-style:italic} #panel .job{font-weight:500}
.tools{flex-wrap:wrap;align-items:center} .tools[hidden]{display:none} .search{position:relative}
.search input{font:inherit;font-size:14px;padding:5px 10px;width:260px;border:1px solid #B9B5A9;border-radius:6px;background:#fff;color:inherit}
#found{position:absolute;z-index:2;left:0;top:100%;width:340px;max-height:320px;overflow:auto;margin:4px 0 0;padding:4px;list-style:none;background:#fff;border:1px solid #B9B5A9;border-radius:8px;box-shadow:0 8px 28px #0003}
#found[hidden]{display:none} #found button{display:block;width:100%;text-align:left;border:0;background:none;padding:5px 8px} #found button:hover,#found button:focus-visible{background:#F0DCC8} #found li.none{padding:5px 8px;font-size:14px;color:#6B6B66}
@media print{.tools,#panel,.fold{display:none}}
</style>'''



def families(who):
    """Noms des quatre branches des grands-parents."""
    quarters = [g for q in couple(who) for g in (couple(q) if q else (None, None))]
    return ['côté ' + (P[g]['nom_naissance'] or first(g)) if g else '' for g in quarters]



def legend(used):
    items = ''.join(
        f'<span><svg width="44" height="10"><path d="M2 5H42" stroke="{COLOR[lv]}" stroke-width="2.4" stroke-dasharray="{DASH[lv]}"/></svg>{MEANING[lv]}</span>'
        for lv in RANK if lv in used)
    if shared:
        items += '<span>↺ Ancêtre présent sur plusieurs branches</span>'
    return items


def page(title, body, script=''):
    export = (HERE / 'png.js').read_text(encoding='utf-8')
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>{STYLE}</head><body>
<h1>{title}</h1>
{body}
<script>{script}</script>
<script>{export}</script>
</body></html>"""


def draw(who):
    title = 'Ascendance de ' + escape(full_name(who))
    place(who, 0, 'inconnu')
    shared.update(i for i, count in Counter(person for person, _ in boxes).items() if count > 1)
    drawn = ''.join(box(n, i, lv, n == 0) for n, (i, lv) in enumerate(boxes))
    told = ''.join(details(n, i) for n, (i, _) in enumerate(boxes))
    data = json.dumps({'units': units, 'w': W, 'col': COL, 'gap': GAP, 'top': TOP, 'open': OPEN,
                       'colour': COLOR, 'dash': DASH}, ensure_ascii=False, separators=(',', ':'))
    script = (HERE / 'pliage.js').read_text(encoding='utf-8')
    used = {lv for i, lv in boxes[1:]}
    body = f"""<p>Chaque colonne remonte d’une génération. Sélectionnez une personne pour lire sa fiche.</p>
<div class="legend">{legend(used)}</div>
<div class="tools"><div class="search"><input type="search" id="search" placeholder="Chercher une personne" aria-label="Chercher une personne" autocomplete="off"><ul id="found" hidden></ul></div>
<button type="button" id="unfold">Tout déplier</button><button type="button" id="fold">Tout replier</button>
<button type="button" id="png">Exporter en PNG</button></div>
<p id="focused" class="tools" hidden><button type="button" id="back">← Revenir à l’arbre complet</button><strong></strong></p>
<div class="tree"><svg aria-label="{title}"><g class="links"></g>{drawn}<g class="buttons"></g></svg></div>
<aside id="panel" hidden aria-live="polite"><button type="button" style="float:right">Fermer</button><div></div></aside>
{told}"""
    return page(title, body, f'const TREE={data};\n{script}')


RINGS = (110, 110, 120, 150, 165, 165, 155, 155, 155, 155)
HUB = 96


def arc_cell(c, inner, outer, start, end):
    """Path of one slice of a ring. Angles in degrees, clockwise from the top."""
    at = lambda r, a: f'{c + r * math.sin(math.radians(a)):.1f} {c - r * math.cos(math.radians(a)):.1f}'
    big = int(end - start > 180)
    return (f'M{at(outer, start)}A{outer} {outer} 0 {big} 1 {at(outer, end)}'
            f'L{at(inner, end)}A{inner} {inner} 0 {big} 0 {at(inner, start)}Z')


def cell_text(c, i, gen, inner, outer, start, end):
    """The name and years inside a slice: along the circle near the centre, along the radius further out."""
    name = P[i]['prenoms'].replace(' (père)', '')
    last = P[i]['nom_naissance'].replace('[inconnu]', '(nom inconnu)')
    if i in shared:
        last += ' ↺'
    mid, turn, radius_ = (start + end) / 2 % 360, math.radians(end - start), (inner + outer) / 2
    along = gen <= 4 and radius_ * turn >= 170
    if along:
        room, lines_ = radius_ * turn * 0.9, [name, last, years(i)]
    else:
        room, height = outer - inner - 10, inner * turn
        lines_ = [name, last, years(i)] if height >= 40 else [name, f'{last} {years(i)}'.strip()] if height >= 24 else [f'{name} {last}']
    lines_ = [s for s in lines_ if s]
    base = max(10.5, 16 - gen)
    size = min([base] + [room / (len(s) * 0.57) for s in lines_])
    if not along:
        size = min(size, inner * turn / len(lines_) / 1.12)
    if gen == 1:  # the two halves are wide enough to read without tilting the head
        x, y, angle = c - radius_ if mid > 180 else c + radius_, c, 0
    elif along:
        flip = 90 < mid < 270
        x, y, angle = c, c + radius_ if flip else c - radius_, mid - 180 if flip else mid
    else:
        right = mid < 180
        x, y, angle = c + radius_ if right else c - radius_, c, mid - 90 if right else mid - 270
    out = []
    for k, s in enumerate(lines_):
        dy = (k - (len(lines_) - 1) / 2) * size * 1.15 + size * 0.35
        weight = 600 if s != lines_[-1] or len(lines_) == 1 else 400
        out.append(f'<text x="{x:.1f}" y="{y + dy:.1f}" font-size="{size:.1f}" font-weight="{weight}" text-anchor="middle" fill="#22221F" '
                   f'transform="rotate({angle:.2f} {c} {c})">{escape(s)}</text>')
    return ''.join(out)


def wheel(who):
    """The same ancestors as concentric rings: the person in the middle, one ring per generation."""
    title = 'Roue de ' + escape(full_name(who))
    hub_lines = [s for s in (P[who]['prenoms'], P[who]['nom_naissance']) if s] or ['Nom inconnu']
    names = families(who)
    cells = []

    def walk(i, gen, low, high, level):
        cells.append((gen, low, high, i, level))
        if i and gen < len(RINGS):
            half = (low + high) / 2
            for q, a, b in zip(couple(i), (low, half), (half, high)):
                walk(q, gen + 1, a, b, parents[i].get(q) if q else None)

    walk(who, 0, 0, 1, None)
    deepest = max(gen for gen, _, _, i, _ in cells if i)
    depth = min(deepest, len(RINGS))  # further out the slices are thinner than a line of text
    older = any(i and gen == depth and parents[i] for gen, _, _, i, _ in cells)
    beyond = f' La roue s’arrête à la {depth}e génération. Les générations précédentes figurent dans l’arbre.' if older else ''
    edge = [HUB + sum(RINGS[:g]) for g in range(depth + 1)]
    margin = 70
    c = edge[-1] + margin
    out = []
    for gen, low, high, i, level in cells:
        if not 0 < gen <= depth:
            continue
        inner, outer, start, end = edge[gen - 1], edge[gen], 180 + 360 * low, 180 + 360 * high
        shape = arc_cell(c, inner, outer, start, end)
        if not i:
            out.append(f'<path d="{shape}" fill="#FFFFFF" stroke="#D5D1C5" stroke-dasharray="3 3"/>')
            continue

        tip = ' · '.join(filter(None, (full_name(i), years(i), '' if P[i]['vivant'] != 'non' else P[i]['metier'])))
        out.append(f'<g><title>{escape(tip)}</title><path d="{shape}" fill="{FILL[level]}" stroke="{COLOR[level]}" stroke-width="1.3" stroke-dasharray="{DASH[level]}"/>'
                   f'{cell_text(c, i, gen, inner, outer, start, end)}</g>')
    size = 2 * c
    for k in range(4):
        if not names[k]:
            continue
        start, rim = 180 + 90 * k, edge[-1] + 14
        at = lambda a: f'{c + rim * math.sin(math.radians(a)):.1f} {c - rim * math.cos(math.radians(a)):.1f}'
        out.append(f'<path d="M{at(start + 0.6)}A{rim} {rim} 0 0 1 {at(start + 89.4)}" fill="none" stroke="{FAMILY_COLOURS[k]}" stroke-width="12"/>')
        left, top = k in (0, 1), k in (1, 2)
        out.append(f'<text x="{20 if left else size - 20}" y="{62 if top else size - 30}" font-size="{min(34 if depth > 6 else 26, (c - 30) / max(1, len(names[k])) / 0.6):.1f}" font-weight="600" '
                   f'text-anchor="{"start" if left else "end"}" fill="{FAMILY_COLOURS[k]}">{escape(names[k])}</text>')
    out.append(f'<circle cx="{c}" cy="{c}" r="{HUB - 4}" fill="#22221F"/>')
    for k, s in enumerate(hub_lines):
        dy = (k - (len(hub_lines) - 1) / 2) * 24 + 6
        out.append(f'<text x="{c}" y="{c + dy:.0f}" font-size="{min(19, 155 / max(1, len(s)) / 0.6):.1f}" font-weight="600" text-anchor="middle" fill="#FFFFFF">{escape(s)}</text>')

    known = [len({(low, high) for g, low, high, i, _ in cells if g == gen and i}) for gen in range(1, depth + 1)]
    tally = ', '.join(f'{k} sur {2 ** g}' for g, k in enumerate(known, 1))
    used = {level for gen, _, _, i, level in cells if gen and i}
    body = f"""<style>.tree svg{{max-width:100%;height:auto}} #big:checked~.tree svg{{max-width:none}}</style>
<p>Chaque anneau remonte d’une génération. Les cases blanches indiquent les parents inconnus.{beyond}</p>
<p>Ancêtres connus par génération · {tally or 'Aucun parent renseigné'}</p>
<div class="legend">{legend(used)}</div>
<button type="button" id="png">Exporter en PNG</button>
<input type="checkbox" id="big"> <label for="big">Afficher en grand</label>
<div class="tree"><svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" role="img" aria-label="{title}">{''.join(out)}</svg></div>"""
    return page(title, body)


def export_png(folder, pages):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise ValueError('Pour --png, installez Playwright et Chromium ou utilisez le bouton des pages HTML.')
    with sync_playwright() as session:
        browser = session.chromium.launch()
        try:
            tab = browser.new_page(accept_downloads=True)
            for name in pages:
                html = folder / name
                tab.goto(html.resolve().as_uri())
                if name == 'arbre.html':
                    tab.click('#unfold')
                with tab.expect_download() as result:
                    tab.click('#png')
                png = html.with_suffix('.png')
                result.value.save_as(str(png))
                print(png)
        finally:
            browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path, help='Dossier de tableaux CSV ou fichier GEDCOM UTF-8')
    parser.add_argument('--racine', help='Identifiant de la personne de départ')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--liste', action='store_true', help='Afficher les identifiants et les noms')
    modes.add_argument('--priorites', action='store_true', help='Classer les liens à vérifier selon le nombre d’ancêtres concernés')
    modes.add_argument('--public', action='store_true', help='Masquer les personnes vivantes ou de statut inconnu dans les dessins')
    parser.add_argument('--png', action='store_true', help='Exporter aussi les deux PNG avec Playwright et Chromium')
    parser.add_argument('--sortie', type=Path, default=Path('ascendance'), help='Dossier de destination')
    args = parser.parse_args()
    try:
        load_data(args.source)
        if args.liste:
            for i in P:
                print(i, full_name(i), years(i))
            return
        root = (args.racine or '').strip('@')
        if root not in P:
            parser.error('Indiquer une racine valide avec --racine. Utiliser --liste pour trouver son identifiant.')
        reachable = validate(root)
        if args.priorites:
            priorities(reachable)
            return
        if args.public:
            mask_private(reachable)
        pages = {'arbre.html': draw(root), 'roue.html': wheel(root)}
        args.sortie.mkdir(parents=True, exist_ok=True)
        for name, html in pages.items():
            dest = args.sortie / name
            dest.write_text(html, encoding='utf-8')
            print(dest)
        if args.png:
            export_png(args.sortie, pages)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
