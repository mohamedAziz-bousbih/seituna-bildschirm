# Seituna Moschee – Bildschirm

Die Seite `index.html` zeigt Infos, das heutige Programm mit Gebetszeiten und das Wochenprogramm.
Die Gebetszeiten kommen von der MAWAQIT-Seite der Moschee, ohne dass jemand etwas eintippt.

> **Stand 1. Januar 2027: der stündliche MAWAQIT-Abruf ist ausgeschaltet.** MAWAQIT verschlüsselt seit diesem Tag
> auch die Mobilseite, das Skript findet keine lesbaren Daten mehr (jede Stunde eine Fehler-E-Mail). Der Workflow
> „MAWAQIT-Gebetszeiten holen“ ist deshalb in GitHub unter *Actions* deaktiviert, der cron-job.org-Auftrag pausiert.
> `prayer-times.json` enthält den ganzen Jahreskalender und bleibt gültig; Änderungen (Iqama, Jumu'a) werden
> jetzt von Hand in dieser Datei eingetragen. Die Warnung „MAWAQIT seit … Tagen nicht erreicht“ ist entfernt.
> Wieder einschalten: *Actions → MAWAQIT-Gebetszeiten holen → Enable workflow* (erst wenn das Skript wieder Daten findet).

## So funktioniert es

1. **Einmal pro Stunde** (Minute 5) startet GitHub das Skript `fetch_mawaqit.py`. Es liest die öffentliche MAWAQIT-Seite der Moschee
   (seit Dezember 2026 die Mobilseite `mawaqit.net/de/m/…`, weil die Hauptseite die Daten nicht mehr lesbar enthält)
   und speichert den **ganzen Jahreskalender** (Adhan, Iqama, Jumu'a) als `prayer-times.json`.
   Gespeichert wird nur, wenn sich bei MAWAQIT wirklich etwas geändert hat, und einmal am Tag als Lebenszeichen.
   Ist diese Kopie älter als 2 Tage (Abruf kaputt), zeigt der Bildschirm unter dem Countdown
   „⚠ MAWAQIT seit … Tagen nicht erreicht“ – sonst steht dort nur „Gebetszeiten: MAWAQIT“ (Grenze: `STALE_DAYS`).
2. **Der Bildschirm** liest `prayer-times.json`, `programm.json` und `infos.json` alle 2 Minuten neu und behält eine Kopie im Browser.
   Auch die Freitagspredigten im Programm nehmen ihre Uhrzeit aus MAWAQIT (Jumu'a 1 und 2), nicht aus `index.html`.
3. **Neue Version der Seite** (z. B. ein geändertes Programm): bei jeder Änderung an `index.html` schreibt der
   Workflow „Version der Seite“ einen kurzen Fingerabdruck in `version.json`. Der Bildschirm liest nur diese winzige
   Datei alle 10 Minuten und lädt sich neu, wenn sie sich ändert. Niemand muss am Stick etwas drücken.
   Außerdem lädt sich die Seite **einmal pro Nacht** frisch – genau in der Mitte zwischen Isha und dem nächsten Fajr
   (im Winter ca. 23:50, im Sommer ca. 01:00), wie ein Neustart der Box von Hand. Nur wenn der Server antwortet, höchstens einmal pro Nacht.
   Damit die günstigen TV-Boxen nicht überlastet werden, zeichnet die Seite 30 Bilder pro Sekunde (statt 60)
   und schreibt Texte nur, wenn sie sich wirklich ändern.
4. **Freitag:** Ab jeder Jumu'a-Zeit aus MAWAQIT zeigt der Bildschirm die Khutba-Ansicht: 45 Minuten bei der 1., 35 Minuten
   bei der 2. Khutba, aber immer spätestens 1 Minute vor dem Asr-Adhan zurück zum normalen Bildschirm. Alles steht still,
   Hinweise: kein Handy, keine Anrufe, nicht sprechen, nicht filmen. Dauer in `index.html` bei `KHUTBA_MIN`, Abstand zu Asr bei `KHUTBA_BEFORE_ASR`.
5. **10 Minuten vor jedem Adhan** bleibt die Ansicht „Heute“ stehen: große Gebetszeiten, großer Countdown, Programm heute
   (Vorlauf in `index.html` bei `BEFORE_ADHAN`). **Ab dem Adhan bis zur Iqama** (kein fester Timer, bei Fajr also 30 Minuten)
   laufen Adhan- und Iqama-Bildschirm; darunter steht der Hauptbildschirm mit großem Countdown (`BIG_AFTER` gilt nur,
   wenn keine Iqama-Zeit da ist).
6. **Mitte – Gebetszeiten und Programm heute:** Erledigte Programmpunkte verschwinden. Der frei werdende Platz geht an
   die Gebetszeiten-Kacheln und den Countdown-Balken: an ruhigen Tagen zwei Reihen à drei große Kacheln (Zeiten 72 px)
   und ein zweizeiliger Balken (Countdown 74 px), mittel 58/62 px, an vollen Tagen wie bisher eine Reihe à sechs.
   Gewählt wird automatisch die größte Stufe, bei der das restliche Programm noch mit Beschreibungen passt.
   Ist nichts mehr übrig: „Heute keine weiteren Termine“.
7. **Adhan:** Zur Adhan-Zeit aus MAWAQIT ertönt ein kurzes „Bip“ (sechs kurze hohe Töne, nach dem Muster des
   MAWAQIT-Bips, von der Seite selbst erzeugt), und 1:45 Minuten lang zeigt der Bildschirm „أذان …“ mit dem
   Iqama-Countdown. Freitags zum Dhuhr nicht (dann läuft die Khutba-Ansicht). Dauer bei `ADHAN_SCREEN`.
   Damit der Ton ohne Antippen spielt, muss in Fully Kiosk die automatische Wiedergabe erlaubt sein
   (Web Content Settings → Autoplay Videos). Test: an die Adresse `?beeptest` anhängen – 3 Sekunden nach dem
   Laden kommt der Ton. Danach die Adresse wieder ohne `?beeptest` eintragen.
   Nach der Adhan-Ansicht folgt – wie bei MAWAQIT („iqamaFullScreenCountdown“) – bis zur Iqama ein
   Vollbild-Countdown: „إقامة صلاة … بعد“, große Restzeit, oben „Handy ausschalten“, unten alle Gebetszeiten
   des Tages (das aktuelle Gebet gold). Freitags zum Dhuhr nicht (Khutba-Ansicht).
8. Wenn etwas ausfällt:
   - Internet weg → die gespeicherte Kopie wird benutzt (enthält das ganze Jahr).
   - Noch nie Daten bekommen → die Zeiten werden berechnet.
   - Unter den Gebetszeiten steht klein, woher die Zeiten kommen – und eine Warnung, wenn sie älter als 2 Tage sind.

## Einrichten (einmalig, ca. 15 Minuten)

1. **Neues GitHub-Repository** anlegen (öffentlich) und alle Dateien dieses Ordners hochladen,
   **auch den Ordner `.github`**. Die Seituna-Moschee ist schon eingetragen
   (`msjd-lzytwn-seituna-moschee-berlin-14059-germany`), und `prayer-times.json` mit den echten Zeiten liegt schon bei.
2. *(Nur für eine andere Moschee:)* *Settings → Secrets and variables → Actions → Variables →*
   `MAWAQIT_SLUG` = letzter Teil des MAWAQIT-Links.
3. **Erster Lauf:** *Actions → „MAWAQIT-Gebetszeiten holen“ → Run workflow.* Nach ca. 30 Sekunden ein grüner Haken;
   im Repository liegt jetzt `prayer-times.json`.
   Rot mit „Permission denied“ beim Push? Dann *Settings → Actions → General → Workflow permissions →
   Read and write permissions* einstellen und den Lauf wiederholen.
4. **Seite veröffentlichen:** *Settings → Pages → Deploy from a branch → main / (root)*.
   Die Adresse (`https://<name>.github.io/<repo>/`) im Kiosk-Browser der Stele als Startseite eintragen.
5. **Prüfen:** Unter den Gebetszeiten steht „Gebetszeiten: MAWAQIT“ und die Zeiten stimmen mit der
   MAWAQIT-App überein.

## Sofort übernehmen

Nach einer Änderung in der MAWAQIT-App nicht warten: *Actions → „MAWAQIT-Gebetszeiten holen“ → Run workflow.*
Nach etwa 1–2 Minuten zeigt der Bildschirm die neuen Zeiten. Ohne Knopfdruck dauert es bis zu einer Stunde,
an Tagen, an denen GitHub stark ausgelastet ist, auch länger.

## Wirklich jede Stunde (empfohlen)

GitHub startet zeitgesteuerte Läufe oft stundenlang verspätet. Damit eine Änderung in MAWAQIT trotzdem nach
spätestens etwa einer Stunde auf dem Bildschirm ist, gibt ein kostenloser Zeitdienst (cron-job.org) jede Stunde
das Start-Signal, wie der Knopf „Run workflow“:

1. GitHub → Profilbild → *Settings → Developer settings → Personal access tokens → Fine-grained tokens →
   Generate new token*. Nur das Repository `seituna-bildschirm` auswählen, Berechtigung **Actions: Read and write**,
   sonst nichts. Längste Laufzeit wählen und das Ablaufdatum im Kalender notieren.
2. Auf cron-job.org ein kostenloses Konto anlegen → *Create cronjob*:
   - URL: `https://api.github.com/repos/mohamedAziz-bousbih/seituna-bildschirm/actions/workflows/mawaqit.yml/dispatches`
   - Zeitplan: jede Stunde, **zu Minute 5** (nicht später als Minute 9 – sonst kommt bei einem Fehler keine E-Mail)
   - Unter *Advanced*: Methode **POST**, Body `{"ref":"main"}`, Header
     `Authorization: Bearer <Token>`, `Accept: application/vnd.github+json`, `Content-Type: application/json`,
     `X-GitHub-Api-Version: 2022-11-28`
3. *Test run*: Antwort **204** = richtig. Im Tab *Actions* erscheint ein neuer Lauf.

Der Token kann nur Läufe in diesem einen Repository starten, sonst nichts.

## Android-Stick

Eine Kiosk-Browser-App (z. B. Fully Kiosk Browser) installieren, als Startseite `https://<name>.github.io/<repo>/`
eintragen, „beim Einschalten starten“ und „Bildschirm anlassen“ aktivieren. Mehr ist nicht nötig: Zeiten und neue
Versionen kommen von selbst.

**Ältere Boxen** (z. B. die MAWAQIT-Box mit *Android System WebView 80*, das sich dort nicht aktualisieren lässt):
die Seite ist darauf eingestellt. Sie verzichtet auf die Kurzschreibweise `inset` und ersetzt den Abstand `gap`
in Flex-Boxen, den solche Browser nicht kennen, durch gleich große Ränder (`fixGaps()` in `index.html`,
nur dort aktiv, wo der Browser `gap` nicht kann). Getestet mit einem echten Chromium 80. Wer neue Teile baut:
kein `inset`, kein `aspect-ratio`, keine `:is()`/`:has()`-Selektoren – die kennt Version 80 nicht.

## Wenn es einmal nicht klappt

- Ist MAWAQIT kurz nicht erreichbar, gibt es nur eine Warnung im Lauf, eine Stunde später wird es erneut versucht.
- Hat MAWAQIT seine Seite umgebaut, schlägt der Lauf fehl und GitHub schickt eine E-Mail (höchstens eine pro Stunde).
  Das alte `prayer-times.json` bleibt dann unverändert, der Bildschirm läuft mit dem Jahreskalender weiter.
  Nur Änderungen, die der Imam danach in MAWAQIT macht, kommen nicht an.
- „confData nicht gefunden“ heißt: MAWAQIT hat seine Seite umgebaut. Dann muss das Skript angepasst werden.
- Bei öffentlichen Repositories pausiert GitHub zeitgesteuerte Läufe nach 60 Tagen ohne Aktivität (der tägliche Lebenszeichen-Eintrag verhindert das normalerweise). Dann unter
  *Actions* den Workflow wieder aktivieren.

## Wechselnde Bildschirme

Der Bildschirm zeigt nacheinander vier Ansichten (eine Runde = 2 Min. 10 Sek., nach der Uhrzeit –
alle Fernseher zeigen also gleichzeitig dasselbe). Oben läuft ein dünner Balken in vier Teilen mit: welche Ansicht gerade
läuft und wie lange noch (ohne Zahlen).

| Ansicht | Dauer | Inhalt |
|---|---|---|
| Hauptbildschirm | 40 s | die drei Spalten wie bisher |
| Heute | 20 s | die dunkelgrüne Spalte über die ganze Breite (Gebetszeiten, Countdown, Programm heute) |
| Infos + Woche | 50 s | links die Info-Karten wie bisher (alle in 50 s, je 10 s), rechts die nächsten 6 Tage fest, unten die Gebetsleiste |
| Spenden | 20 s | großer PayPal-QR-Code (Link von seituna-berlin.de), Sure al-Lail 17–18, unten die Gebetsleiste |

**Feste Ansichten** (kein Wechsel, kein Balken): in den 10 Min. vor jedem Adhan und vor der ersten Freitags-Khutba
die Ansicht **„Heute“**; ab dem Adhan bis kurz nach der Iqama und freitags ab der ersten Khutba bis nach der letzten der
**Hauptbildschirm** (meist unter dem Adhan-, Iqama- oder Khutba-Bildschirm). Diese laufen unverändert.
Einstellungen in `index.html`: `const VIEWS` (Reihenfolge und Sekunden), `holdView()` (wann welche Ansicht stehen bleibt).
Der PayPal-Link steht im QR-Code in `#don` (`index.html`); die Bearbeiten-Seite ändert ihn nicht.

## Programm und Info-Karten ändern – die Bearbeiten-Seite

**Adresse:** `https://mohamedaziz-bousbih.github.io/seituna-bildschirm/bearbeiten.html` (am PC der Moschee als Lesezeichen).

- Zwei Bereiche: **Wochenprogramm** (rechte Spalte und „Programm heute“) und **Info-Karten** (links), dazu der **Verlauf**.
- Rechts eine **Vorschau** des echten Bildschirms mit den ungespeicherten Änderungen (Tag, Uhrzeit und Karte wählbar).
- Fehler (z. B. Uhrzeit fehlt, Link ohne https://) werden rot markiert; solange einer da ist, kann man nicht speichern.
  Uhrzeiten wie `18.00`, `1800` oder `18 Uhr` werden automatisch zu `18:00`.
- **Speichern** schreibt `programm.json` bzw. `infos.json` direkt ins Repository (Nachricht: „… geändert von NAME“).
  Die Bildschirme lesen diese Dateien alle 2 Minuten; nach GitHubs Veröffentlichung (meist 1–5 Minuten) ist es überall zu sehen.
- Hat in der Zwischenzeit jemand anderes gespeichert, wird nichts überschrieben – die Seite bittet, neu zu laden.
- **Verlauf:** jede gespeicherte Fassung lässt sich in das Formular zurückholen und erneut speichern.
- Die QR-Codes zeichnet die Seite selbst (WhatsApp → `https://wa.me/49…`, Anrufen → `tel:+49…`, oder ein `https://`-Link).
- Die **Freitagspredigten** stehen nicht im Programm: ihre Zeiten kommen aus MAWAQIT (`jumua:0`/`jumua:1` in `index.html`).

**Anmelden (einmal pro Computer):** die Seite fragt nach einem **Schlüssel** und einem Namen.
Der Schlüssel ist ein *Fine-grained personal access token*: GitHub → *Settings → Developer settings →
Personal access tokens → Fine-grained tokens → Generate new token*, *Repository access: Only select repositories →
seituna-bildschirm*, *Permissions → Contents: Read and write*. Er bleibt im Browser dieses Computers gespeichert.
Computer verloren oder Schlüssel weitergegeben? Den Token auf GitHub löschen und einen neuen anlegen.

**Direkt im Repository ändern** geht weiterhin: `programm.json` und `infos.json` sind die Quelle.
`const DAYS` und `const INFOS` in `index.html` sind nur der Notbehelf, falls diese Dateien fehlen.
Neue QR-Codes müssen dann im selben Format (`qr: {n, d}`) eingetragen werden – einfacher über die Bearbeiten-Seite.

## Hinweis

Das ist **keine offizielle MAWAQIT-Schnittstelle**. Das Skript liest einmal pro Nacht die öffentliche Seite,
wie es auch freiwillige Tools tun. MAWAQIT kann das jederzeit ändern oder sperren.
