"""Read the info cards (left column) from the brothers' Google Sheet and write infos.json for the screens.

The sheet "Infos" is published by Google as CSV (File -> Share -> Publish to web -> tab "Infos" -> CSV).
Its link is in INFOS_CSV_URL. One row = one piece of one card:

    Karte | Feld | Inhalt
    1     | Symbol   | Menschen
    1     | Titel    | الخدمات الشرعية والأسرية
    1     | Punkt    | عقود الزواج والطلاق
    ...

Fields: Symbol, Oberzeile, Titel, Untertitel, Frage, Text, Punkt, Schlusssatz,
        Kontakt, Telefon, QR-Code (WhatsApp / Anrufen / https://… / kein), Unter der Nummer.
The QR codes are drawn here (segno), so the page only has to paint them.

Same safety rules as fetch_programm.py: any wrong row, an empty sheet or a download problem
-> nothing is written and the screens keep the last good infos.json.
"""
import csv, io, json, os, re, sys, urllib.request

URL = os.environ.get('INFOS_CSV_URL', '').strip()
OUT = 'infos.json'
MAX_CARDS, MAX_BODY = 10, 10
LIMITS = {'title': 90, 'kicker': 45, 'lab': 60, 'scan': 60, 'body': 320}

ICONS = {'menschen': 'people', 'buch': 'book', 'bücher': 'books', 'buecher': 'books', 'herz': 'heart',
         'اقرأ': 'read', 'ض': 'letter'}
FIELDS = {'symbol': 'icon', 'oberzeile': 'kicker', 'titel': 'title', 'untertitel': 'lead', 'frage': 'q',
          'text': 'text', 'punkt': 'point', 'schlusssatz': 'warm', 'kontakt': 'lab', 'telefon': 'phone',
          'qr-code': 'qr', 'qr': 'qr', 'unter der nummer': 'scan'}
SINGLE = {'icon', 'kicker', 'title', 'lead', 'lab', 'phone', 'qr', 'scan'}
BODY = {'lead', 'q', 'text', 'point', 'warm'}
ARABIC = re.compile('[؀-ۿ]')


def note(kind, msg):
    print(msg)
    if os.environ.get('GITHUB_ACTIONS'):
        print(f'::{kind} title=Info-Tabelle::{msg}')


def intl(phone):
    """'0152 1294 2508' -> '4915212942508' (Germany), '+31 6 …' -> '316…'"""
    p = phone.strip()
    digits = re.sub(r'\D', '', p)
    if p.startswith('+'): return digits
    if digits.startswith('00'): return digits[2:]
    if digits.startswith('0'): return '49' + digits[1:]
    return digits


def qr(data):
    """QR code as {n: size incl. 1-module border, d: SVG path of the dark modules}."""
    import segno
    q = segno.make(data, error='m', boost_error=False, micro=False)
    rows = [list(r) for r in q.matrix_iter(scale=1, border=1)]
    return {'n': len(rows), 'd': ''.join(f'M{x},{y}h1v1h-1z' for y, r in enumerate(rows) for x, v in enumerate(r) if v)}


def parse(text):
    """CSV text -> ([cards], [error messages])."""
    rows = list(csv.reader(io.StringIO(text.lstrip('﻿'))))
    head = next((i for i, r in enumerate(rows) if {'karte', 'feld', 'inhalt'} <= {c.strip().lower() for c in r}), None)
    if head is None:
        return None, ['Kopfzeile nicht gefunden (Spalten „Karte“, „Feld“, „Inhalt“).']
    names = [c.strip().lower() for c in rows[head]]
    ck, cf, ci = names.index('karte'), names.index('feld'), names.index('inhalt')

    cards, errors = {}, []
    for i, r in enumerate(rows[head + 1:], start=head + 2):
        cell = lambda c: r[c].strip() if c < len(r) else ''
        k_raw, f_raw, val = cell(ck), cell(cf), re.sub(r'\s+', ' ', cell(ci))
        if not (k_raw or f_raw or val):
            continue
        if not val:                                     # a cleared text simply does not show
            continue
        z = f'Zeile {i}: '
        if not re.fullmatch(r'\d{1,2}', k_raw) or not 1 <= int(k_raw) <= 20:
            errors.append(z + (f'Karte „{k_raw}“ ist keine Nummer von 1 bis 20' if k_raw else 'Kartennummer fehlt')); continue
        f = FIELDS.get(f_raw.lower())
        if not f:
            errors.append(z + (f'Feld „{f_raw}“ unbekannt' if f_raw else 'Feld fehlt')); continue
        card = cards.setdefault(int(k_raw), {'_rows': {}, 'body': []})
        if f in SINGLE and f in card['_rows']:
            errors.append(z + f'„{f_raw}“ steht in Karte {k_raw} zweimal (zuerst in Zeile {card["_rows"][f]})'); continue
        lim = LIMITS['body'] if f in BODY else LIMITS.get(f)
        if lim and len(val) > lim:
            errors.append(z + f'Text zu lang (höchstens {lim} Zeichen)'); continue
        if f == 'icon':
            if val.lower() not in ICONS:
                errors.append(z + f'Symbol „{val}“ unbekannt (Menschen, Buch, Bücher, Herz, اقرأ, ض)'); continue
            val = ICONS[val.lower()]
        if f == 'phone' and not (re.fullmatch(r'\+?[\d\s/\-()]{6,24}', val) and 6 <= len(re.sub(r'\D', '', val)) <= 16):
            errors.append(z + f'Telefon „{val}“ ist keine Telefonnummer'); continue
        if f == 'qr':
            v = val.lower()
            if v in ('whatsapp', 'anrufen', 'kein', 'keiner', 'nein'): val = v if v in ('whatsapp', 'anrufen') else ''
            elif re.fullmatch(r'https://\S{3,200}', val): pass
            else:
                errors.append(z + 'QR-Code: „WhatsApp“, „Anrufen“, „kein“ oder ein Link mit https://'); continue
        card['_rows'][f] = i
        if f in BODY: card['body'].append({'k': f, 't': val})
        else: card[f] = val

    out = []
    for n in sorted(cards):
        c = cards[n]; rows_ = c.pop('_rows'); z = f'Karte {n}: '
        bad = []
        if 'title' not in c: bad.append('Titel fehlt')
        if 'icon' not in c: bad.append('Symbol fehlt')
        if not c['body']: bad.append('kein Text (Punkt, Text, Frage …)')
        if len(c['body']) > MAX_BODY: bad.append(f'zu viele Zeilen ({len(c["body"])}, höchstens {MAX_BODY})')
        q = c.pop('qr', None)
        if q in ('whatsapp', 'anrufen') and 'phone' not in c: bad.append('QR-Code braucht eine Telefonnummer')
        if bad:
            errors.append(z + '; '.join(bad)); continue
        if q == 'whatsapp': c['qr'] = qr('https://wa.me/' + intl(c['phone']))
        elif q == 'anrufen': c['qr'] = qr('tel:+' + intl(c['phone']))
        elif q: c['qr'] = qr(q)
        c['dir'] = 'rtl' if ARABIC.search(c['title']) else 'ltr'
        out.append(c)
    if len(out) > MAX_CARDS:
        errors.append(f'{len(out)} Karten – höchstens {MAX_CARDS}.')
    if not errors and not out:
        errors.append('Die Tabelle ist leer.')
    return out, errors


def main():
    if not URL:
        print('Noch kein Link zur Info-Tabelle (INFOS_CSV_URL) eingetragen – die Karten bleiben wie sie sind.')
        return
    try:
        req = urllib.request.Request(URL, headers={'User-Agent': 'seituna-bildschirm'})
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode('utf-8')
    except Exception as ex:
        note('warning', f'Info-Tabelle nicht erreichbar ({ex}) – die Karten bleiben wie sie sind.')
        return
    if text.lstrip().lower().startswith(('<!doctype', '<html')):
        note('warning', 'Der Link liefert eine Webseite statt CSV – bitte „Im Web veröffentlichen“ als CSV prüfen.')
        return
    cards, errors = parse(text)
    if errors:
        for m in errors:
            note('error', m)
        note('warning', 'Wegen der Fehler oben wurde nichts übernommen – die Bildschirme zeigen weiter die letzten richtigen Karten.')
        return
    new = json.dumps({'cards': cards}, ensure_ascii=False, indent=1) + '\n'
    old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if new == old:
        print(f'Info-Tabelle gelesen ({len(cards)} Karten) – keine Änderung.')
        return
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(new)
    print(f'Info-Tabelle gelesen ({len(cards)} Karten) – infos.json aktualisiert.')


if __name__ == '__main__':
    if len(sys.argv) > 1:                 # local test: python fetch_infos.py file.csv
        c, errs = parse(open(sys.argv[1], encoding='utf-8').read())
        print(json.dumps({'cards': c, 'errors': errs}, ensure_ascii=False, indent=1))
    else:
        main()
