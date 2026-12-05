# Seituna Moschee – Bildschirm

Die Seite `index.html` zeigt Infos, das heutige Programm mit Gebetszeiten und das Wochenprogramm.
Die Gebetszeiten kommen von der MAWAQIT-Seite der Moschee, ohne dass jemand etwas eintippt.

## So funktioniert es

1. **Alle 10 Minuten** startet GitHub das Skript `fetch_mawaqit.py`. Es liest die öffentliche MAWAQIT-Seite der Moschee
   und speichert den **ganzen Jahreskalender** (Adhan, Iqama, Jumu'a) als `prayer-times.json`.
   Gespeichert wird nur, wenn sich bei MAWAQIT wirklich etwas geändert hat, und einmal am Tag als Lebenszeichen.
   Ist diese Kopie älter als 2 Tage (Abruf kaputt), zeigt der Bildschirm unter dem Countdown
   „⚠ MAWAQIT seit … Tagen nicht erreicht“ – sonst steht dort nur „Gebetszeiten: MAWAQIT“ (Grenze: `STALE_DAYS`).
   Im selben Lauf lesen `fetch_programm.py` und `fetch_infos.py` das Wochenprogramm und die Info-Karten aus den Google-Tabellen (siehe unten).
2. **Der Bildschirm** liest `prayer-times.json` alle 2 Minuten neu und behält eine Kopie im Browser.
   Auch die Freitagspredigten im Programm nehmen ihre Uhrzeit aus MAWAQIT (Jumu'a 1 und 2), nicht aus `index.html`.
3. **Neue Version der Seite** (z. B. ein geändertes Programm): bei jeder Änderung an `index.html` schreibt der
   Workflow „Version der Seite“ einen kurzen Fingerabdruck in `version.json`. Der Bildschirm liest nur diese winzige
   Datei alle 10 Minuten und lädt sich neu, wenn sie sich ändert. Niemand muss am Stick etwas drücken.
4. **Freitag:** Ab jeder Jumu'a-Zeit aus MAWAQIT zeigt der Bildschirm die Khutba-Ansicht: 45 Minuten bei der 1., 35 Minuten
   bei der 2. Khutba, aber immer spätestens 1 Minute vor dem Asr-Adhan zurück zum normalen Bildschirm. Alles steht still,
   Hinweise: kein Handy, keine Anrufe, nicht sprechen, nicht filmen. Dauer in `index.html` bei `KHUTBA_MIN`, Abstand zu Asr bei `KHUTBA_BEFORE_ASR`.
5. **Rund um jeden Adhan** (10 Minuten vor dem Adhan bis zur Iqama – kein fester Timer, bei Fajr also 30 Minuten nach dem Adhan) wird der Countdown groß: Namen oben, Ziffern
   groß darunter. Vorlauf in `index.html` bei `BIG_BEFORE` (`BIG_AFTER` gilt nur, wenn keine Iqama-Zeit da ist).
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
3. **Erster Lauf:** *Actions → „MAWAQIT-Gebetszeiten und Programm holen“ → Run workflow.* Nach ca. 30 Sekunden ein grüner Haken;
   im Repository liegt jetzt `prayer-times.json`.
   Rot mit „Permission denied“ beim Push? Dann *Settings → Actions → General → Workflow permissions →
   Read and write permissions* einstellen und den Lauf wiederholen.
4. **Seite veröffentlichen:** *Settings → Pages → Deploy from a branch → main / (root)*.
   Die Adresse (`https://<name>.github.io/<repo>/`) im Kiosk-Browser der Stele als Startseite eintragen.
5. **Prüfen:** Unter den Gebetszeiten steht „Gebetszeiten: MAWAQIT“ und die Zeiten stimmen mit der
   MAWAQIT-App überein.

## Sofort übernehmen

Nach einer Änderung in der MAWAQIT-App nicht warten: *Actions → „MAWAQIT-Gebetszeiten holen“ → Run workflow.*
Nach etwa 1–2 Minuten zeigt der Bildschirm die neuen Zeiten. Ohne Knopfdruck dauert es meist 10–15 Minuten,
an Tagen, an denen GitHub stark ausgelastet ist, auch länger.

## Wirklich alle 10 Minuten (empfohlen)

GitHub startet zeitgesteuerte Läufe oft stundenlang verspätet. Damit eine Änderung in MAWAQIT trotzdem nach
spätestens etwa 15 Minuten auf dem Bildschirm ist, gibt ein kostenloser Zeitdienst (cron-job.org) alle 10 Minuten
das Start-Signal, wie der Knopf „Run workflow“:

1. GitHub → Profilbild → *Settings → Developer settings → Personal access tokens → Fine-grained tokens →
   Generate new token*. Nur das Repository `seituna-bildschirm` auswählen, Berechtigung **Actions: Read and write**,
   sonst nichts. Längste Laufzeit wählen und das Ablaufdatum im Kalender notieren.
2. Auf cron-job.org ein kostenloses Konto anlegen → *Create cronjob*:
   - URL: `https://api.github.com/repos/mohamedAziz-bousbih/seituna-bildschirm/actions/workflows/mawaqit.yml/dispatches`
   - Zeitplan: alle 10 Minuten
   - Unter *Advanced*: Methode **POST**, Body `{"ref":"main"}`, Header
     `Authorization: Bearer <Token>`, `Accept: application/vnd.github+json`, `Content-Type: application/json`,
     `X-GitHub-Api-Version: 2022-11-28`
3. *Test run*: Antwort **204** = richtig. Im Tab *Actions* erscheint ein neuer Lauf.

Der Token kann nur Läufe in diesem einen Repository starten, sonst nichts.

## Android-Stick

Eine Kiosk-Browser-App (z. B. Fully Kiosk Browser) installieren, als Startseite `https://<name>.github.io/<repo>/`
eintragen, „beim Einschalten starten“ und „Bildschirm anlassen“ aktivieren. Mehr ist nicht nötig: Zeiten und neue
Versionen kommen von selbst.

## Wenn es einmal nicht klappt

- Ist MAWAQIT kurz nicht erreichbar, gibt es nur eine Warnung im Lauf, 10 Minuten später wird es erneut versucht.
- Hat MAWAQIT seine Seite umgebaut, schlägt der Lauf fehl und GitHub schickt eine E-Mail (höchstens eine pro Stunde).
  Das alte `prayer-times.json` bleibt dann unverändert, der Bildschirm läuft mit dem Jahreskalender weiter.
  Nur Änderungen, die der Imam danach in MAWAQIT macht, kommen nicht an.
- „confData nicht gefunden“ heißt: MAWAQIT hat seine Seite umgebaut. Dann muss das Skript angepasst werden.
- Bei öffentlichen Repositories pausiert GitHub zeitgesteuerte Läufe nach 60 Tagen ohne Aktivität (der tägliche Lebenszeichen-Eintrag verhindert das normalerweise). Dann unter
  *Actions* den Workflow wieder aktivieren.

## Programm ändern – über die Google-Tabelle

Das Wochenprogramm (rechte Spalte und „Programm heute“) pflegen die Brüder in einer **Google-Tabelle**,
die dem Google-Konto der Moschee gehört. Eine Zeile = ein Programmpunkt; die Regeln stehen im Blatt „Anleitung“.

So kommt es auf den Bildschirm:
1. Die Tabelle ist unter *Datei → Freigeben → Im Web veröffentlichen* als **CSV** (nur Blatt „Wochenprogramm“) veröffentlicht.
   Dieser Link steht im Workflow `.github/workflows/mawaqit.yml` bei `PROGRAMM_CSV_URL`
   (oder als Variable *Settings → Secrets and variables → Actions → Variables → `PROGRAMM_CSV_URL`*, die hat Vorrang).
2. Alle 10 Minuten liest `fetch_programm.py` die Tabelle, prüft jede Zeile und schreibt `programm.json`.
   **Ist irgendeine Zeile falsch, die Tabelle leer oder nicht erreichbar, wird nichts geschrieben** – die Bildschirme
   zeigen weiter die letzte richtige Version. Was falsch ist, steht im Lauf unter *Actions* (z. B. „Zeile 18: Beginn „17.30“ ist keine Uhrzeit“).
3. Der Bildschirm liest `programm.json` alle 2 Minuten, ohne Neuladen. Gesamtdauer von der Tabelle bis zum Bildschirm: ca. 10–20 Minuten.

Brüder bekommen Zugriff, indem die Tabelle mit ihrer E-Mail-Adresse als **Bearbeiter** geteilt wird
(nicht „Jeder mit dem Link kann bearbeiten“).

Die **Freitagspredigten** stehen nicht in der Tabelle, sondern fest in `index.html` (`jumua:0`/`jumua:1`): ihre Uhrzeit
kommt aus MAWAQIT, die Zahl bei `at:` ist nur ein Notbehelf, solange noch nie Daten geladen wurden.

`const DAYS` in `index.html` ist nur noch der **Notbehelf**, solange es noch kein `programm.json` gibt.
Sobald die Tabelle einmal gelesen wurde, ändert eine Änderung an `DAYS` nichts mehr am Bildschirm.

## Info-Karten ändern – über die zweite Google-Tabelle

Die Karten links (Dienste, Kurse, Telefonnummern, QR-Codes) stehen in einer **eigenen Google-Tabelle**
(„Seituna-Bildschirm-Infos“, Blatt „Infos“). Jede Karte besteht aus mehreren Zeilen mit derselben Kartennummer:
`Karte | Feld | Inhalt`, z. B. `1 | Titel | …`, `1 | Punkt | …`. Die Felder erklärt das Blatt „Anleitung Infos“.

- Veröffentlicht als CSV wie die Programm-Tabelle; der Link steht im Workflow bei `INFOS_CSV_URL`.
- `fetch_infos.py` prüft jede Zeile, **zeichnet die QR-Codes** (Paket `segno`: „WhatsApp“ → `https://wa.me/49…`,
  „Anrufen“ → `tel:+49…`, oder ein eigener `https://`-Link) und schreibt `infos.json`.
  Gleiche Sicherheitsregeln: ein Fehler, eine leere oder nicht erreichbare Tabelle → nichts wird geändert.
- Der Bildschirm liest `infos.json` alle 2 Minuten. `const INFOS` in `index.html` ist nur noch der Notbehelf.

## Hinweis

Das ist **keine offizielle MAWAQIT-Schnittstelle**. Das Skript liest einmal pro Nacht die öffentliche Seite,
wie es auch freiwillige Tools tun. MAWAQIT kann das jederzeit ändern oder sperren.
