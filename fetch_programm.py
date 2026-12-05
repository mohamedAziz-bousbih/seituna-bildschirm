"""Read the weekly programme from the brothers' Google Sheet and write programm.json for the screens.

The sheet is published by Google as CSV (File -> Share -> Publish to web -> tab "Wochenprogramm" -> CSV).
Its link is in PROGRAMM_CSV_URL. One row = one programme item:

    Tag | Beginn | Ende | oder: nach Gebet | Dauer (Min.) | Titel | Beschreibung | monatlich

Safety rules (the screen must never break because of a typo):
  * any invalid row  -> nothing is written, the screens keep the last good programm.json
  * empty sheet      -> nothing is written
  * download failure -> nothing is written
The reasons are printed in the GitHub Actions log ("Programm aus der Tabelle holen").
"""
import csv, io, json, os, re, sys, urllib.request

URL = os.environ.get('PROGRAMM_CSV_URL', '').strip()
OUT = 'programm.json'
MAX_PER_DAY, MAX_TITLE, MAX_DESC = 12, 120, 320

DAYS = {'sonntag': 0, 'montag': 1, 'dienstag': 2, 'mittwoch': 3, 'donnerstag': 4, 'freitag': 5, 'samstag': 6,
        'so': 0, 'mo': 1, 'di': 2, 'mi': 3, 'do': 4, 'fr': 5, 'sa': 6,
        'الأحد': 0, 'الاثنين': 1, 'الإثنين': 1, 'الثلاثاء': 2, 'الأربعاء': 3, 'الخميس': 4, 'الجمعة': 5, 'السبت': 6}
PRAYERS = {'fajr': 'fajr', 'subh': 'fajr', 'الفجر': 'fajr',
           'dhuhr': 'dhuhr', 'duhr': 'dhuhr', 'zuhr': 'dhuhr', 'dhohr': 'dhuhr', 'الظهر': 'dhuhr',
           'asr': 'asr', 'العصر': 'asr',
           'maghrib': 'maghrib', 'magrib': 'maghrib', 'المغرب': 'maghrib',
           'isha': 'isha', 'ischa': 'isha', 'العشاء': 'isha'}
YES = {'ja', 'x', 'yes', 'true', '1', 'نعم'}
ARABIC = re.compile('[؀-ۿ]')


def note(kind, msg):
    """Print for humans, plus a GitHub annotation so it shows on the run's summary page."""
    print(msg)
    if os.environ.get('GITHUB_ACTIONS'):
        print(f'::{kind} title=Programm-Tabelle::{msg}')


def hhmm(s):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})(?::00)?', s.strip())
    if not m or int(m[1]) > 23 or int(m[2]) > 59:
        return None
    return f'{int(m[1]):02d}:{m[2]}'


def parse(text):
    """CSV text -> ({'0': [...], ..., '6': [...]}, [error messages])."""
    rows = list(csv.reader(io.StringIO(text.lstrip('﻿'))))
    head = next((i for i, r in enumerate(rows)
                 if {'tag', 'titel'} <= {c.strip().lower() for c in r}), None)
    if head is None:
        return None, ['Kopfzeile nicht gefunden (Spalten „Tag“ und „Titel“ fehlen).']
    names = [c.strip().lower() for c in rows[head]]
    def col(*keys):
        return next((i for i, n in enumerate(names) if any(k in n for k in keys)), None)
    C = dict(tag=col('tag'), beginn=col('beginn'), ende=col('ende'), gebet=col('gebet'),
             dauer=col('dauer'), titel=col('titel'), text=col('beschreibung'), monat=col('monat'))
    missing = [k for k in ('tag', 'beginn', 'gebet', 'titel') if C[k] is None]
    if missing:
        return None, ['Spalte fehlt: ' + ', '.join(missing)]

    days = {str(d): [] for d in range(7)}
    slot_items = {}                       # (day, title) -> item, so a 2nd row adds a 2nd time block
    errors = []
    for i, r in enumerate(rows[head + 1:], start=head + 2):          # i = row number in the sheet
        get = lambda k: (r[C[k]].strip() if C[k] is not None and C[k] < len(r) else '')
        if not any(c.strip() for c in r):
            continue
        z = f'Zeile {i}: '
        day = DAYS.get(get('tag').lower()) if get('tag').lower() in DAYS else DAYS.get(get('tag'))
        title, desc = re.sub(r'\s+', ' ', get('titel')), re.sub(r'\s+', ' ', get('text'))
        b_raw, e_raw, g_raw, d_raw = get('beginn'), get('ende'), get('gebet'), get('dauer')
        b, e = hhmm(b_raw) if b_raw else None, hhmm(e_raw) if e_raw else None
        prayer = PRAYERS.get(g_raw.lower()) if g_raw else None
        bad = []
        if day is None: bad.append(f'Tag „{get("tag")}“ unbekannt' if get('tag') else 'Tag fehlt')
        if not title: bad.append('Titel fehlt')
        if len(title) > MAX_TITLE: bad.append(f'Titel zu lang (höchstens {MAX_TITLE} Zeichen)')
        if len(desc) > MAX_DESC: bad.append(f'Beschreibung zu lang (höchstens {MAX_DESC} Zeichen)')
        if b_raw and not b: bad.append(f'Beginn „{b_raw}“ ist keine Uhrzeit (Format 18:00)')
        if e_raw and not e: bad.append(f'Ende „{e_raw}“ ist keine Uhrzeit (Format 19:30)')
        if g_raw and not prayer: bad.append(f'Gebet „{g_raw}“ unbekannt')
        if b_raw and g_raw: bad.append('entweder Beginn oder „nach Gebet“, nicht beides')
        if not b_raw and not g_raw: bad.append('keine Zeit: Beginn oder „nach Gebet“ eintragen')
        if e_raw and not b_raw: bad.append('Ende ohne Beginn')
        if b and e and e <= b: bad.append('Ende liegt vor dem Beginn')
        dur = None
        if d_raw:
            if re.fullmatch(r'\d{1,3}', d_raw) and 1 <= int(d_raw) <= 600: dur = int(d_raw)
            else: bad.append(f'Dauer „{d_raw}“ ist keine Minutenzahl')
        if bad:
            errors.append(z + '; '.join(bad))
            continue

        rtl = bool(ARABIC.search(title))
        it = {'dir': 'rtl' if rtl else 'ltr', 't': title}
        if desc: it['d' if rtl else 's'] = desc
        if prayer: it['after'] = prayer
        elif e: it['slots'] = [[b, e]]
        else: it['at'] = b
        if dur and 'slots' not in it: it['dur'] = dur
        if get('monat').lower() in YES: it['monthly'] = True

        key = (day, title)
        if 'slots' in it and key in slot_items:                        # same day + same title = 2nd time block
            first = slot_items[key]
            if len(first['slots']) >= 2:
                errors.append(z + 'höchstens zwei Zeitblöcke pro Programmpunkt und Tag'); continue
            first['slots'].append(it['slots'][0]); first['slots'].sort()
            if desc and not any(k in first for k in ('d', 's')): first['d' if rtl else 's'] = desc
            continue
        if 'slots' in it: slot_items[key] = it
        days[str(day)].append(it)

    for d, items in days.items():
        if len(items) > MAX_PER_DAY:
            errors.append(f'{len(items)} Programmpunkte an einem Tag – höchstens {MAX_PER_DAY} passen auf den Bildschirm.')
    if not errors and not any(days.values()):
        errors.append('Die Tabelle ist leer.')
    return days, errors


def main():
    if not URL:
        print('Noch kein Tabellen-Link (PROGRAMM_CSV_URL) eingetragen – das Programm bleibt wie es ist.')
        return
    try:
        req = urllib.request.Request(URL, headers={'User-Agent': 'seituna-bildschirm'})
        with urllib.request.urlopen(req, timeout=30) as r:
            text = r.read().decode('utf-8')
    except Exception as ex:
        note('warning', f'Tabelle nicht erreichbar ({ex}) – das Programm bleibt wie es ist.')
        return
    if text.lstrip().lower().startswith(('<!doctype', '<html')):
        note('warning', 'Der Link liefert eine Webseite statt CSV – bitte „Im Web veröffentlichen“ als CSV prüfen.')
        return
    days, errors = parse(text)
    if errors:
        for m in errors:
            note('error', m)
        note('warning', 'Wegen der Fehler oben wurde nichts übernommen – die Bildschirme zeigen weiter die letzte richtige Version.')
        return
    new = json.dumps({'days': days}, ensure_ascii=False, indent=1) + '\n'
    old = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    n = sum(len(v) for v in days.values())
    if new == old:
        print(f'Tabelle gelesen ({n} Programmpunkte) – keine Änderung.')
        return
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(new)
    print(f'Tabelle gelesen ({n} Programmpunkte) – programm.json aktualisiert.')


if __name__ == '__main__':
    if len(sys.argv) > 1:                 # local test: python fetch_programm.py file.csv
        d, errs = parse(open(sys.argv[1], encoding='utf-8').read())
        print(json.dumps({'days': d, 'errors': errs}, ensure_ascii=False, indent=1))
    else:
        main()
